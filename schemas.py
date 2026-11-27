
"""Pydantic request and response models for CampusAssist AI backend."""

from pydantic import BaseModel, field_validator
from typing import Optional


# ═══════════════════════════════════════════════════════════════════════════
# REQUEST MODELS
# ═══════════════════════════════════════════════════════════════════════════

class ChatRequest(BaseModel):
    """Incoming student question for any chat endpoint."""
    
    question: str
    mode: Optional[str] = None  # Optional mode override for conversation messages
    
    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Question must not be empty or whitespace-only.")
        return v.strip()


# ═══════════════════════════════════════════════════════════════════════════
# RESPONSE MODELS - STEP 2: SEPARATE PIPELINES
# ═══════════════════════════════════════════════════════════════════════════

class RetrievalResponse(BaseModel):
    """Response from retrieval-based chatbot (FAQ matching)."""
    
    question: str
    answer: str
    source: str = "retrieval"  # Always "retrieval" for this endpoint
    matched_faq: Optional[str] = None
    confidence: float
    mode: str = "retrieval"
    response_time_ms: int


class GenerativeResponse(BaseModel):
    """Response from fine-tuned generative chatbot."""
    
    question: str
    answer: str
    model_name: str
    model_dataset: str
    mode: str = "generative"
    response_time_ms: int
    disclaimer: str


class ComparisonResponse(BaseModel):
    """Response from comparison mode (both retrieval and generative)."""
    
    question: str
    retrieval_result: Optional[RetrievalResponse] = None
    generative_result: Optional[GenerativeResponse] = None
    comparison_status: str  # "both_success", "retrieval_only", "generative_only", "both_failed"
    total_response_time_ms: int


# ═══════════════════════════════════════════════════════════════════════════
# LEGACY RESPONSE (Keep for backward compatibility with existing /chat endpoint)
# ═══════════════════════════════════════════════════════════════════════════

class ChatResponse(BaseModel):
    """Legacy chatbot reply (backward compatible with existing /chat endpoint)."""
    
    question: str
    answer: str
    matched_faq: Optional[str] = None
    confidence: float
    source: str = "faq"  # "faq" or "ai_generated"
    is_ai_generated: bool = False
    disclaimer: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════════
# HEALTH & STATUS MODELS
# ═══════════════════════════════════════════════════════════════════════════

class HealthResponse(BaseModel):
    """API health check response."""
    
    status: str
    version: str


class ModelStatusResponse(BaseModel):
    """Model availability and status information."""
    
    backend_status: str
    retrieval_available: bool
    generative_available: bool
    generative_model_loaded: bool
    generative_model_name: Optional[str] = None
    generative_checkpoint: Optional[str] = None
    faq_count: int
    

# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: AUTHENTICATION MODELS
# ═══════════════════════════════════════════════════════════════════════════

class UserRegister(BaseModel):
    """User registration request."""
    email: str
    password: str
    full_name: Optional[str] = None
    
    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, v: str) -> str:
        if not v or "@" not in v:
            raise ValueError("Invalid email address")
        return v.strip().lower()
    
    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return v


class UserLogin(BaseModel):
    """User login request."""
    email: str
    password: str


class Token(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User information response."""
    id: str
    email: str
    full_name: Optional[str] = None
    created_at: str


# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: CONVERSATION MODELS
# ═══════════════════════════════════════════════════════════════════════════

class MessageCreate(BaseModel):
    """Create a new message in conversation."""
    role: str
    content: Optional[str] = None
    data: Optional[dict] = None
    mode: Optional[str] = None


class MessageResponse(BaseModel):
    """Message response."""
    role: str
    content: Optional[str] = None
    data: Optional[dict] = None
    mode: Optional[str] = None
    timestamp: str


class ConversationCreate(BaseModel):
    """Create a new conversation."""
    title: str
    mode: str = "retrieval"


class ConversationResponse(BaseModel):
    """Conversation response."""
    id: str
    title: str
    mode: str
    created_at: str
    updated_at: str
    message_count: int


class ConversationDetail(BaseModel):
    """Detailed conversation with messages."""
    id: str
    title: str
    mode: str
    messages: list[MessageResponse]
    created_at: str
    updated_at: str
