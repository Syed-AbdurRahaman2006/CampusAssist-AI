"""
Separate chatbot pipelines for CampusAssist AI - Step 2 Implementation.

This module provides three independent chat pipelines:
1. Retrieval-based (FAQ matching)
2. Generative (Fine-tuned DialoGPT-small + LoRA)
3. Comparison (both pipelines executed independently)
"""

import json
import re
import time
from difflib import SequenceMatcher
from typing import Tuple, Optional, Dict, Any

from config import (
    DATA_PATH,
    MATCH_THRESHOLD,
    BASE_MODEL_NAME,
    LORA_CHECKPOINT_PATH,
    GENERATION_CONFIG,
    STOP_WORDS,
    ENABLE_GENERATIVE,
    GENERATIVE_BACKEND,
    INFERENCE_SERVICE_URL,
)
from inference_client import remote_generate, remote_health

# ═══════════════════════════════════════════════════════════════════════════
# FAQ DATA - RETRIEVAL PIPELINE
# ═══════════════════════════════════════════════════════════════════════════

# Load FAQ data once at startup
with open(DATA_PATH, encoding="utf-8") as f:
    _FAQ_DATA: list[dict] = json.load(f)

FALLBACK_ANSWER = (
    "I don't have verified information about this specific topic. "
    "For campus-specific details, please contact your college administration or helpdesk."
)


# ═══════════════════════════════════════════════════════════════════════════
# GENERATIVE MODEL - LAZY LOADING
# ═══════════════════════════════════════════════════════════════════════════

_GENERATIVE_MODEL = None
_GENERATIVE_TOKENIZER = None
_MODEL_LOAD_ERROR = None

_REMOTE_HEALTH_CACHE = {
    "checked_at": -1e9,
    "ready": False,
    "payload": None,
    "error": None,
}
_REMOTE_HEALTH_TTL_SECONDS = 5.0


def _use_remote_generative() -> bool:
    """Return True when generative calls should go to the separate service."""
    return GENERATIVE_BACKEND == "remote" or bool(INFERENCE_SERVICE_URL)


def _normalize_text(text: str) -> str:
    """Normalize text for FAQ matching (lowercase, remove punctuation, collapse whitespace)."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)  # Remove punctuation
    return re.sub(r"\s+", " ", text)  # Collapse whitespace


def _extract_keywords(text: str) -> set:
    """Extract meaningful keywords from text (removes stop words)."""
    normalized = _normalize_text(text)
    return {w for w in normalized.split() if w not in STOP_WORDS and len(w) > 1}


def _keyword_overlap_score(keywords_a: set, keywords_b: set) -> float:
    """
    Compute keyword overlap score between two keyword sets.
    Uses Jaccard similarity: |A ∩ B| / |A ∪ B|.
    Returns 0.0 if both sets are empty.
    """
    if not keywords_a and not keywords_b:
        return 0.0
    intersection = keywords_a & keywords_b
    union = keywords_a | keywords_b
    return len(intersection) / len(union) if union else 0.0


# ── Common synonym/related-word groups for campus domain ─────────
_SYNONYM_GROUPS = [
    {"library", "book", "books", "borrow", "reading"},
    {"hostel", "accommodation", "room", "dorm", "dormitory", "housing"},
    {"fee", "fees", "cost", "tuition", "payment", "pay", "price"},
    {"exam", "exams", "examination", "examinations", "test", "tests"},
    {"grade", "grades", "grading", "marks", "marksheet", "result", "results", "gpa", "cgpa"},
    {"admission", "admissions", "apply", "application", "enroll", "enrollment", "register", "registration"},
    {"scholarship", "scholarships", "financial", "aid", "grant"},
    {"placement", "placements", "job", "jobs", "career", "internship", "internships"},
    {"attendance", "absent", "absence", "present", "required", "needed", "minimum"},
    {"course", "courses", "class", "classes", "subject", "subjects", "branch", "program"},
    {"certificate", "certificates", "transcript", "degree", "bonafide", "migration"},
    {"resume", "cv", "portfolio", "writing"},
    {"timing", "timings", "hours", "time", "schedule", "open", "opening"},
    {"campus", "college", "university", "institution", "school"},
    {"wifi", "internet", "network", "wi"},
    {"gym", "sports", "sport", "fitness", "exercise"},
    {"health", "medical", "doctor", "clinic", "hospital"},
    {"food", "dining", "canteen", "cafeteria", "mess", "eat", "eating"},
]


def _expand_with_synonyms(keywords: set) -> set:
    """Expand a keyword set by adding synonyms from known groups."""
    expanded = set(keywords)
    for group in _SYNONYM_GROUPS:
        if keywords & group:  # If any keyword is in this synonym group
            expanded |= group
    return expanded


def _hybrid_match_score(user_question: str, faq_question: str) -> float:
    """
    Compute a hybrid matching score combining:
      - SequenceMatcher ratio (character-level similarity): 45% weight
      - Keyword overlap with synonym expansion (semantic-level): 55% weight
    
    This prevents false matches where strings are superficially similar
    but semantically unrelated (e.g. "financial aid" vs "jobs abroad"),
    while still catching rephrased questions (e.g. "When is the library open?"
    matches "What are the library timings?" through synonym expansion).
    """
    norm_user = _normalize_text(user_question)
    norm_faq = _normalize_text(faq_question)
    
    # Character-level similarity
    seq_score = SequenceMatcher(None, norm_user, norm_faq).ratio()
    
    # Keyword-level similarity with synonym expansion
    user_kw = _extract_keywords(user_question)
    faq_kw = _extract_keywords(faq_question)
    
    # Expand both sets with synonyms for better recall
    user_expanded = _expand_with_synonyms(user_kw)
    faq_expanded = _expand_with_synonyms(faq_kw)
    
    # Score uses original keywords against expanded counterpart
    # This catches "library open" → "library timings" via synonym group
    if not user_kw and not faq_kw:
        kw_score = 0.0
    else:
        # How many user keywords match (directly or via synonyms) the FAQ?
        forward_matches = len(user_kw & faq_expanded) / len(user_kw) if user_kw else 0
        # How many FAQ keywords match (directly or via synonyms) the user query?
        reverse_matches = len(faq_kw & user_expanded) / len(faq_kw) if faq_kw else 0
        # Average of both directions (like F1 score)
        kw_score = (forward_matches + reverse_matches) / 2
    
    # Weighted combination
    hybrid = 0.45 * seq_score + 0.55 * kw_score
    
    return hybrid


# ── Precompute FAQ keywords for fast matching ──────────────────────
_FAQ_KEYWORDS = [_extract_keywords(faq["question"]) for faq in _FAQ_DATA]


def get_faq_count() -> int:
    """Return the number of FAQs in the database."""
    return len(_FAQ_DATA)


# ═══════════════════════════════════════════════════════════════════════════
# PIPELINE 1: RETRIEVAL-BASED CHATBOT
# ═══════════════════════════════════════════════════════════════════════════

def retrieval_pipeline(question: str) -> Dict[str, Any]:
    """
    Execute retrieval-based FAQ matching pipeline.
    
    Uses hybrid matching (keyword overlap + character similarity) to find
    the best FAQ match. Rejects matches below the confidence threshold.
    
    Args:
        question: User's question
        
    Returns:
        Dictionary with:
        - answer: Response text
        - matched_faq: Original FAQ question if match found
        - confidence: Similarity score (0.0-1.0)
        - source: "faq" or "fallback"
        - response_time_ms: Processing time in milliseconds
    """
    start_time = time.time()
    
    best_score = 0.0
    best_faq: Optional[dict] = None
    
    user_keywords = _extract_keywords(question)
    norm_user = _normalize_text(question)
    
    # Find best matching FAQ using hybrid scoring
    for i, faq in enumerate(_FAQ_DATA):
        # Compute hybrid similarity using keyword expansion and sequence matcher
        score = _hybrid_match_score(question, faq["question"])
        
        if score > best_score:
            best_score = score
            best_faq = faq
    
    # Determine response based on confidence threshold
    if best_faq and best_score >= MATCH_THRESHOLD:
        answer = best_faq["answer"]
        matched_faq = best_faq["question"]
        source = "faq"
    else:
        answer = FALLBACK_ANSWER
        matched_faq = None
        source = "fallback"
    
    response_time_ms = int((time.time() - start_time) * 1000)
    
    return {
        "answer": answer,
        "matched_faq": matched_faq,
        "confidence": round(best_score, 4),
        "source": source,
        "response_time_ms": response_time_ms
    }


# ═══════════════════════════════════════════════════════════════════════════
# PIPELINE 2: GENERATIVE CHATBOT (FINE-TUNED MODEL)
# ═══════════════════════════════════════════════════════════════════════════

def load_generative_model() -> Tuple[bool, Optional[str]]:
    """
    Load the fine-tuned DialoGPT-small + LoRA model (lazy loading).
    
    Returns:
        Tuple of (success: bool, error_message: Optional[str])
    """
    global _GENERATIVE_MODEL, _GENERATIVE_TOKENIZER, _MODEL_LOAD_ERROR

    if _use_remote_generative():
        return False, (
            "Generative backend is remote; the local model is not loaded "
            "on this instance."
        )

    if not ENABLE_GENERATIVE:
        return False, (
            "Generative AI is disabled on this instance "
            "(ENABLE_GENERATIVE=false). Retrieval mode remains available."
        )

    # Return cached load status
    if _GENERATIVE_MODEL is not None:
        return True, None
    if _MODEL_LOAD_ERROR is not None:
        return False, _MODEL_LOAD_ERROR
    
    try:
        print(f"[LOAD] Loading generative model: {BASE_MODEL_NAME}")
        print(f"   Checkpoint: {LORA_CHECKPOINT_PATH}")
        
        # Import dependencies (conditional to avoid requiring torch if not used)
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
        import torch
        
        # Determine device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"   Device: {device}")
        
        # Load base model
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL_NAME,
            device_map="auto" if device == "cuda" else None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            low_cpu_mem_usage=True
        )
        
        # Load LoRA adapter
        _GENERATIVE_MODEL = PeftModel.from_pretrained(
            base_model,
            LORA_CHECKPOINT_PATH,
        )
        _GENERATIVE_MODEL.eval()  # Set to evaluation mode
        
        # Load tokenizer
        _GENERATIVE_TOKENIZER = AutoTokenizer.from_pretrained(LORA_CHECKPOINT_PATH)
        _GENERATIVE_TOKENIZER.pad_token = _GENERATIVE_TOKENIZER.eos_token
        
        print(f"[OK] Generative model loaded successfully")
        return True, None
        
    except ImportError as e:
        error_msg = f"Missing dependencies: {e}. Install torch, transformers, and peft."
        print(f"[FAIL] Model loading failed: {error_msg}")
        _MODEL_LOAD_ERROR = error_msg
        return False, error_msg
        
    except Exception as e:
        error_msg = f"Model loading error: {str(e)}"
        print(f"[FAIL] Model loading failed: {error_msg}")
        _MODEL_LOAD_ERROR = error_msg
        return False, error_msg


def generative_pipeline(question: str) -> Dict[str, Any]:
    """
    Execute generative chatbot pipeline using fine-tuned DialoGPT-small.
    
    Args:
        question: User's question
        
    Returns:
        Dictionary with:
        - answer: Generated response text
        - model_name: Model identifier
        - model_dataset: Training dataset name
        - response_time_ms: Processing time in milliseconds
        - error: Error message if generation failed
    """
    start_time = time.time()

    if _use_remote_generative():
        result = remote_generate(question)
        if result.get("response_time_ms") is None:
            result["response_time_ms"] = int((time.time() - start_time) * 1000)
        return result

    # Ensure local model is loaded
    success, error = load_generative_model()
    if not success:
        response_time_ms = int((time.time() - start_time) * 1000)
        return {
            "answer": None,
            "model_name": BASE_MODEL_NAME + " + LoRA",
            "model_dataset": "SMU University FAQ Dataset (Saint Mary's University, Canada)",
            "response_time_ms": response_time_ms,
            "error": error
        }
    
    try:
        import torch
        
        # Encode input with EOS token
        input_text = question + _GENERATIVE_TOKENIZER.eos_token
        inputs = _GENERATIVE_TOKENIZER.encode(input_text, return_tensors="pt")
        
        # Create attention mask (fixes the warning from Step 1)
        attention_mask = torch.ones_like(inputs)
        
        # Move to device if CUDA available
        device = next(_GENERATIVE_MODEL.parameters()).device
        inputs = inputs.to(device)
        attention_mask = attention_mask.to(device)
        
        # Generate response
        with torch.no_grad():
            outputs = _GENERATIVE_MODEL.generate(
                inputs,
                attention_mask=attention_mask,
                **GENERATION_CONFIG
            )
        
        # Decode output
        full_text = _GENERATIVE_TOKENIZER.decode(outputs[0], skip_special_tokens=True)
        
        # Extract response (remove input prompt)
        answer = full_text[len(question):].strip()
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return {
            "answer": answer,
            "model_name": BASE_MODEL_NAME + " + LoRA",
            "model_dataset": "SMU University FAQ Dataset (Saint Mary's University, Canada)",
            "response_time_ms": response_time_ms,
            "error": None
        }
        
    except Exception as e:
        response_time_ms = int((time.time() - start_time) * 1000)
        error_msg = f"Generation error: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "answer": None,
            "model_name": BASE_MODEL_NAME + " + LoRA",
            "model_dataset": "SMU University FAQ Dataset (Saint Mary's University, Canada)",
            "response_time_ms": response_time_ms,
            "error": error_msg
        }


# ═══════════════════════════════════════════════════════════════════════════
# PIPELINE 3: COMPARISON MODE
# ═══════════════════════════════════════════════════════════════════════════

def comparison_pipeline(question: str) -> Dict[str, Any]:
    """
    Execute both retrieval and generative pipelines independently.
    
    Args:
        question: User's question
        
    Returns:
        Dictionary with:
        - retrieval_result: Result from retrieval pipeline (or None if failed)
        - generative_result: Result from generative pipeline (or None if failed)
        - comparison_status: "both_success", "retrieval_only", "generative_only", or "both_failed"
        - total_response_time_ms: Total processing time
    """
    start_time = time.time()
    
    # Execute retrieval pipeline
    retrieval_result = None
    retrieval_error = None
    try:
        retrieval_result = retrieval_pipeline(question)
    except Exception as e:
        retrieval_error = str(e)
        print(f"❌ Retrieval pipeline failed: {retrieval_error}")
    
    # Execute generative pipeline
    generative_result = None
    generative_error = None
    try:
        generative_result = generative_pipeline(question)
        # Check if generation actually succeeded
        if generative_result.get("error"):
            generative_error = generative_result["error"]
            generative_result = None
    except Exception as e:
        generative_error = str(e)
        print(f"❌ Generative pipeline failed: {generative_error}")
    
    # Determine comparison status
    if retrieval_result and generative_result:
        status = "both_success"
    elif retrieval_result and not generative_result:
        status = "retrieval_only"
    elif not retrieval_result and generative_result:
        status = "generative_only"
    else:
        status = "both_failed"
    
    total_response_time_ms = int((time.time() - start_time) * 1000)
    
    return {
        "retrieval_result": retrieval_result,
        "generative_result": generative_result,
        "comparison_status": status,
        "total_response_time_ms": total_response_time_ms,
        "retrieval_error": retrieval_error,
        "generative_error": generative_error
    }


# ═══════════════════════════════════════════════════════════════════════════
# MODEL STATUS
# ═══════════════════════════════════════════════════════════════════════════

def _get_remote_model_status() -> Dict[str, Any]:
    """Report the separate inference service's health without local ML deps."""
    now = time.monotonic()
    cache = _REMOTE_HEALTH_CACHE

    if now - cache["checked_at"] < _REMOTE_HEALTH_TTL_SECONDS:
        ready = cache["ready"]
        payload = cache["payload"]
        error = cache["error"]
    else:
        ready, payload, error = remote_health(timeout=3.0)
        cache.update(
            {
                "checked_at": now,
                "ready": ready,
                "payload": payload,
                "error": error,
            }
        )

    model_loaded = bool(payload.get("model_loaded")) if payload else False
    generative_available = bool(ready and model_loaded)

    if not generative_available and not error:
        error = "Remote inference service is not ready."

    return {
        "retrieval_available": True,
        "generative_available": generative_available,
        "generative_model_loaded": model_loaded,
        "generative_model_name": (
            payload.get("model_name") if payload and model_loaded else None
        ),
        "generative_checkpoint": (
            payload.get("checkpoint") if payload else LORA_CHECKPOINT_PATH
        ),
        "faq_count": len(_FAQ_DATA),
        "load_error": None if generative_available else error,
    }


def get_model_status() -> Dict[str, Any]:
    """
    Get current model availability status.
    
    Returns:
        Dictionary with model status information
    """
    if _use_remote_generative():
        return _get_remote_model_status()

    # Report local availability without importing torch/transformers/peft.
    try:
        import importlib.util

        ml_dependencies_available = all(
            importlib.util.find_spec(name) is not None
            for name in ("torch", "transformers", "peft", "accelerate")
        )
    except Exception:
        ml_dependencies_available = False

    if not ENABLE_GENERATIVE:
        load_error = (
            "Generative AI is disabled on this instance "
            "(ENABLE_GENERATIVE=false)."
        )
    elif not ml_dependencies_available:
        load_error = "ML dependencies are not installed on this instance."
    else:
        load_error = _MODEL_LOAD_ERROR

    generative_available = (
        ENABLE_GENERATIVE
        and ml_dependencies_available
        and _MODEL_LOAD_ERROR is None
    )

    return {
        "retrieval_available": True,  # Always available (FAQ matching)
        "generative_available": generative_available,
        "generative_model_loaded": _GENERATIVE_MODEL is not None,
        "generative_model_name": BASE_MODEL_NAME + " + LoRA" if _GENERATIVE_MODEL else None,
        "generative_checkpoint": LORA_CHECKPOINT_PATH,
        "faq_count": len(_FAQ_DATA),
        "load_error": load_error,
    }


# ═══════════════════════════════════════════════════════════════════════════
# PIPELINE 4: RAG (RETRIEVAL-AUGMENTED GENERATION)
# ═══════════════════════════════════════════════════════════════════════════

def rag_pipeline(question: str) -> Dict[str, Any]:
    """
    Execute RAG pipeline: retrieve relevant FAQ, then generate response with context.
    
    Strategy:
    1. Find best FAQ match using hybrid scoring
    2. If confidence is high enough, use the retrieved FAQ answer directly
       (DialoGPT-small is a conversational model that cannot follow RAG prompts,
        so generation would produce unreliable output)
    3. Optionally attempt generation and validate — but always fall back to
       the verified retrieved answer when generation quality is poor
    4. If no FAQ matches, return a clear "no information" message
    
    Args:
        question: User's question
        
    Returns:
        Dictionary with:
        - answer: Generated response grounded in retrieved context
        - retrieved_faq_question: Retrieved FAQ question
        - retrieved_faq_answer: Retrieved FAQ answer
        - retrieval_confidence: Similarity score
        - source: "rag" or "fallback"
        - response_time_ms: Processing time
        - error: Error if generation failed
    """
    start_time = time.time()
    
    # Step 1: Retrieve relevant FAQ using hybrid matching
    user_keywords = _extract_keywords(question)
    norm_user = _normalize_text(question)
    best_score = 0.0
    best_faq: Optional[dict] = None
    
    for i, faq in enumerate(_FAQ_DATA):
        norm_faq = _normalize_text(faq["question"])
        seq_score = SequenceMatcher(None, norm_user, norm_faq).ratio()
        kw_score = _keyword_overlap_score(user_keywords, _FAQ_KEYWORDS[i])
        score = 0.40 * seq_score + 0.60 * kw_score
        
        if score > best_score:
            best_score = score
            best_faq = faq
    
    # Step 2: Check if retrieval confidence is sufficient
    if not best_faq or best_score < MATCH_THRESHOLD:
        # Low confidence — no good match found
        response_time_ms = int((time.time() - start_time) * 1000)
        return {
            "answer": FALLBACK_ANSWER,
            "retrieved_faq_question": None,
            "retrieved_faq_answer": None,
            "retrieval_confidence": round(best_score, 4),
            "source": "fallback",
            "response_time_ms": response_time_ms,
            "error": None
        }
    
    # Step 3: We have a good FAQ match. Try generation with context.
    success, error = load_generative_model()
    if not success:
        # Model not available — return the retrieved FAQ answer directly
        response_time_ms = int((time.time() - start_time) * 1000)
        return {
            "answer": best_faq["answer"],
            "retrieved_faq_question": best_faq["question"],
            "retrieved_faq_answer": best_faq["answer"],
            "retrieval_confidence": round(best_score, 4),
            "source": "retrieved",
            "response_time_ms": response_time_ms,
            "error": error
        }
    
    # Step 4: Attempt generation with retrieved context
    try:
        import torch
        
        # Format prompt with context
        context_prompt = (
            f"Based on this information:\n"
            f"Q: {best_faq['question']}\n"
            f"A: {best_faq['answer']}\n\n"
            f"Answer this question: {question}"
        )
        
        # Encode with EOS
        input_text = context_prompt + _GENERATIVE_TOKENIZER.eos_token
        inputs = _GENERATIVE_TOKENIZER.encode(input_text, return_tensors="pt")
        attention_mask = torch.ones_like(inputs)
        
        # Move to device
        device = next(_GENERATIVE_MODEL.parameters()).device
        inputs = inputs.to(device)
        attention_mask = attention_mask.to(device)
        
        # Generate with context
        with torch.no_grad():
            outputs = _GENERATIVE_MODEL.generate(
                inputs,
                attention_mask=attention_mask,
                **GENERATION_CONFIG
            )
        
        # Decode and extract answer
        full_text = _GENERATIVE_TOKENIZER.decode(outputs[0], skip_special_tokens=True)
        answer = full_text[len(context_prompt):].strip()
        
        # ── Validate generated answer quality ──────────────────────
        # DialoGPT-small cannot reliably follow RAG prompts, so we apply
        # strict validation. If ANY red flag is detected, use the verified
        # retrieved FAQ answer instead.
        should_use_retrieval = False
        
        # Check 1: Empty or too short
        if not answer or len(answer.split()) < 5:
            should_use_retrieval = True
        
        # Check 2: Contains conversational/opinion language
        conversational_markers = [
            " i ", " i'm", " my ", " we ", " our ", " you ", " your ",
            "i don't", "i can't", "i think", "i would", "i know", "i have",
            "you're", "you can", "you should", "just ", "really",
            "lol", "haha", ":d", ":p", "xd", "edit", "btw",
            "sorry", "kidding", "jk",
        ]
        answer_lower = " " + answer.lower() + " "
        if any(marker in answer_lower for marker in conversational_markers):
            should_use_retrieval = True
        
        # Check 3: Contains question marks or emoticons (conversational)
        if "?" in answer or ":)" in answer or ":D" in answer or ":P" in answer:
            should_use_retrieval = True
        
        # Check 4: Contains specific names/locations not in the retrieved FAQ
        faq_text_lower = (best_faq["question"] + " " + best_faq["answer"]).lower()
        invented_terms = [
            "minnesota", "uchicago", "oklahoma", "waterloo", "nyc",
            "downtown", "in town", "in store", "bank account", "retirement plan",
            "berkeley", "stanford", "fox theater",
        ]
        if any(term in answer_lower and term not in faq_text_lower for term in invented_terms):
            should_use_retrieval = True
        
        # Check 5: Answer doesn't contain ANY keywords from the FAQ answer
        # (indicates the generation went completely off-topic)
        faq_answer_keywords = _extract_keywords(best_faq["answer"])
        answer_keywords = _extract_keywords(answer)
        if faq_answer_keywords and not (answer_keywords & faq_answer_keywords):
            should_use_retrieval = True
        
        # Use retrieved FAQ if validation fails
        if should_use_retrieval:
            final_answer = best_faq["answer"]
            source = "retrieved"
        else:
            final_answer = answer
            source = "generated"
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        return {
            "answer": final_answer,
            "retrieved_faq_question": best_faq["question"],
            "retrieved_faq_answer": best_faq["answer"],
            "retrieval_confidence": round(best_score, 4),
            "source": source,
            "response_time_ms": response_time_ms,
            "error": None
        }
        
    except Exception as e:
        # Generation failed — return retrieved answer
        response_time_ms = int((time.time() - start_time) * 1000)
        return {
            "answer": best_faq["answer"],
            "retrieved_faq_question": best_faq["question"],
            "retrieved_faq_answer": best_faq["answer"],
            "retrieval_confidence": round(best_score, 4),
            "source": "retrieved",
            "response_time_ms": response_time_ms,
            "error": f"Generation error: {str(e)}"
        }

