"""FAQ retrieval engine with optional AI fallback (Stage 1: infrastructure only)."""

import json
import re
from difflib import SequenceMatcher

from config import (
    DATA_PATH, 
    MATCH_THRESHOLD,
    AI_FALLBACK_ENABLED,
    LORA_CHECKPOINT_PATH,
    BASE_MODEL_NAME,
    GENERATION_CONFIG,
    AI_DISCLAIMER,
    STOP_WORDS,
)

# ── Load FAQ data once at startup ──────────────────────────────────
with open(DATA_PATH, encoding="utf-8") as f:
    _FAQ_DATA: list[dict] = json.load(f)

FALLBACK_ANSWER = (
    "Sorry, I couldn't find a matching answer. "
    "Please visit the college help desk or try rephrasing your question."
)


# ── Stage 1: AI Model Loading (Lazy Initialization) ─────────────────
_AI_MODEL = None
_AI_TOKENIZER = None


def _load_ai_model():
    """Load V3 LoRA model for AI fallback generation.
    
    Only called if AI_FALLBACK_ENABLED=True and fallback is triggered.
    Uses conditional imports to avoid requiring torch in production.
    
    Raises:
        ImportError: If torch/transformers/peft not installed
        Exception: If model loading fails
    """
    global _AI_MODEL, _AI_TOKENIZER
    
    if _AI_MODEL is not None:
        return  # Already loaded
    
    try:
        # Import only when needed (avoids requiring torch in production)
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
        import torch
        
        print(f"🔄 Loading AI model: {BASE_MODEL_NAME}")
        
        # Load base model
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL_NAME,
            device_map="auto",
            torch_dtype=torch.float16,
        )
        
        # Load LoRA adapter
        _AI_MODEL = PeftModel.from_pretrained(
            base_model,
            LORA_CHECKPOINT_PATH,
        )
        _AI_MODEL.eval()  # Inference mode
        
        # Load tokenizer
        _AI_TOKENIZER = AutoTokenizer.from_pretrained(LORA_CHECKPOINT_PATH)
        _AI_TOKENIZER.pad_token = _AI_TOKENIZER.eos_token
        
        print(f"✅ AI model loaded successfully from {LORA_CHECKPOINT_PATH}")
        
    except ImportError as e:
        print(f"⚠️ AI model loading failed - missing dependencies: {e}")
        print("   Install torch, transformers, and peft to enable AI fallback.")
        raise
    except Exception as e:
        print(f"❌ AI model loading error: {e}")
        raise


def _generate_ai_response(question: str) -> str:
    """Generate response using V3 LoRA model.
    
    Args:
        question: User's input question
        
    Returns:
        Generated text (without disclaimer - caller adds it)
        
    Raises:
        RuntimeError: If model not loaded
    """
    if _AI_MODEL is None or _AI_TOKENIZER is None:
        raise RuntimeError("AI model not loaded. Call _load_ai_model() first.")
    
    import torch
    
    # Encode input
    inputs = _AI_TOKENIZER.encode(question + _AI_TOKENIZER.eos_token, return_tensors="pt")
    
    # Generate response
    with torch.no_grad():
        outputs = _AI_MODEL.generate(
            inputs.to(_AI_MODEL.device),
            **GENERATION_CONFIG
        )
    
    # Decode and extract response (skip input prompt)
    full_text = _AI_TOKENIZER.decode(outputs[0], skip_special_tokens=True)
    response = full_text[len(question):].strip()
    
    return response


def _normalize(text: str) -> str:
    """Lowercase, strip, and collapse whitespace for fair comparison."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)   # remove punctuation
    return re.sub(r"\s+", " ", text)       # collapse spaces


def _extract_keywords(text: str) -> set:
    """Extract meaningful keywords from text (removes stop words)."""
    normalized = _normalize(text)
    return {w for w in normalized.split() if w not in STOP_WORDS and len(w) > 1}


def _keyword_overlap_score(keywords_a: set, keywords_b: set) -> float:
    """Jaccard similarity between keyword sets."""
    if not keywords_a and not keywords_b:
        return 0.0
    intersection = keywords_a & keywords_b
    union = keywords_a | keywords_b
    return len(intersection) / len(union) if union else 0.0


# Precompute FAQ keywords
_FAQ_KEYWORDS = [_extract_keywords(faq["question"]) for faq in _FAQ_DATA]


def get_faqs() -> list[dict]:
    """Return all FAQ entries."""
    return _FAQ_DATA


def find_answer(user_question: str) -> tuple[str, str | None, float, str, bool, str | None]:
    """Return (answer, matched_faq, confidence, source, is_ai, disclaimer).
    
    Stage 1: Extended return signature with source attribution.
    Uses `difflib.SequenceMatcher` to find the most similar FAQ.
    Falls back to AI generation (if enabled) or default message.
    
    Returns:
        Tuple of:
        - answer: Response text
        - matched_faq: Original FAQ question if matched, else None
        - confidence: FAQ matching confidence score (0.0-1.0)
        - source: "faq" or "ai_generated"
        - is_ai_generated: Boolean flag for frontend
        - disclaimer: Warning text for AI responses, None otherwise
    """
    best_score = 0.0
    best_faq: dict | None = None

    # ── FAQ matching (hybrid scoring) ──────────────────────────────
    user_keywords = _extract_keywords(user_question)
    normalized_input = _normalize(user_question)
    
    for i, faq in enumerate(_FAQ_DATA):
        seq_score = SequenceMatcher(
            None, normalized_input, _normalize(faq["question"])
        ).ratio()
        kw_score = _keyword_overlap_score(user_keywords, _FAQ_KEYWORDS[i])
        score = 0.40 * seq_score + 0.60 * kw_score
        
        if score > best_score:
            best_score = score
            best_faq = faq

    # ── FAQ match found ─────────────────────────────────────────────
    if best_faq and best_score >= MATCH_THRESHOLD:
        return (
            best_faq["answer"], 
            best_faq["question"], 
            round(best_score, 4),
            "faq",      # source
            False,      # is_ai_generated
            None,       # disclaimer
        )

    # ── No FAQ match: check if AI fallback enabled ──────────────────
    if AI_FALLBACK_ENABLED:
        try:
            # Lazy load model on first use
            if _AI_MODEL is None:
                _load_ai_model()
            
            # Generate AI response
            ai_answer = _generate_ai_response(user_question)
            
            return (
                ai_answer,
                None,                  # matched_faq
                round(best_score, 4),  # confidence (of FAQ match attempt)
                "ai_generated",        # source
                True,                  # is_ai_generated
                AI_DISCLAIMER,         # disclaimer
            )
        except Exception as e:
            print(f"⚠️ AI generation failed: {e}")
            # Fall through to default fallback
    
    # ── Default fallback (unchanged) ────────────────────────────────
    return (
        FALLBACK_ANSWER, 
        None, 
        round(best_score, 4),
        "faq",      # source (fallback is still FAQ system)
        False,      # is_ai_generated
        None,       # disclaimer
    )
