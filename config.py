
"""Application configuration for CampusAssist AI."""


import os


APP_TITLE = "CampusAssist AI"


APP_DESCRIPTION = "AI-powered conversational campus helpdesk prototype"


APP_VERSION = "0.1.0"




DATA_PATH = os.path.join(os.path.dirname(__file__), "data.json")




MATCH_THRESHOLD = 0.40  # Lowered: allows natural-language paraphrases to match

# ── Keyword-based semantic matching parameters ──────────────────────
# Stop words removed before keyword comparison
STOP_WORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "must", "need",
    "i", "me", "my", "we", "our", "you", "your", "he", "she", "it",
    "they", "them", "his", "her", "its", "their",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "about",
    "into", "through", "during", "before", "after", "above", "below",
    "and", "or", "but", "not", "so", "if", "then", "than", "that",
    "this", "these", "those", "what", "which", "who", "whom", "how",
    "when", "where", "why", "there", "here",
    "very", "just", "also", "any", "each", "every", "all", "some",
    "no", "more", "most", "other", "such",
})


# ── Stage 1: AI Fallback Feature Flags ──────────────────────────────
AI_FALLBACK_ENABLED = False  # Master switch - keep disabled by default
LOG_AI_RESPONSES = True      # Log AI outputs for review (even when disabled)

# ── Generative AI availability ───────────────────────────────────────
# Keep disabled on memory-constrained instances (e.g. Render free 512 MB).
# Set ENABLE_GENERATIVE=true only where the model can fit in RAM.
ENABLE_GENERATIVE = os.getenv("ENABLE_GENERATIVE", "false").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}

# ── Generative backend routing ───────────────────────────────────────
# "local" loads the model in this process (the standalone inference app).
# "remote" calls INFERENCE_SERVICE_URL (the 512 MB Render backend).
GENERATIVE_BACKEND = os.getenv("GENERATIVE_BACKEND", "local").strip().lower()
INFERENCE_SERVICE_URL = os.getenv("INFERENCE_SERVICE_URL", "").strip().rstrip("/")
INFERENCE_SERVICE_KEY = os.getenv("INFERENCE_SERVICE_KEY", "").strip()
try:
    INFERENCE_TIMEOUT_SECONDS = float(
        os.getenv("INFERENCE_TIMEOUT_SECONDS", "60")
    )
except ValueError:
    INFERENCE_TIMEOUT_SECONDS = 60.0


# ── Stage 1: Model Configuration ────────────────────────────────────
BASE_MODEL_NAME = "microsoft/DialoGPT-small"
LORA_CHECKPOINT_PATH = os.path.join(
    os.path.dirname(__file__),
    "models", "smu_faq_lora", "best_checkpoint"
)
# Cornell checkpoint preserved at: models/campus_lora_stage2/best_checkpoint
# SMU FAQ fine-tuned checkpoint: models/smu_faq_lora/best_checkpoint


# ── Stage 1: Generation Parameters (Verified in Step 1) ─────────────
# Settings tested and verified in MODEL_VERIFICATION_REPORT.md
GENERATION_CONFIG = {
    "max_new_tokens": 30,           # Generate 30 new tokens (~1.4s on MX350)
    "temperature": 0.7,             # Moderate randomness
    "repetition_penalty": 1.8,      # Prevent repetition loops (critical!)
    "no_repeat_ngram_size": 3,      # Block 3-gram repetition
    "do_sample": True,              # Sampling for diversity
    "top_p": 0.9,                   # Nucleus sampling
    "pad_token_id": 50256,          # GPT-2 EOS token
    "eos_token_id": 50256,          # Proper termination
}


# ── Stage 1: AI Response Disclaimer ─────────────────────────────────
AI_DISCLAIMER = (
    "This is an experimental response from a model fine-tuned on "
    "Saint Mary's University (Canada) FAQ data. It is not verified "
    "information about our institution. Verify with campus staff."
)
