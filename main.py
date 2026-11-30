
"""CampusAssist AI — FastAPI application entry point with separate pipelines."""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta, timezone
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from starlette.concurrency import run_in_threadpool


from config import (
    APP_TITLE,
    APP_DESCRIPTION,
    APP_VERSION,
    ENABLE_GENERATIVE,
    GENERATIVE_BACKEND,
    INFERENCE_SERVICE_URL,
)
from schemas import (
    ChatRequest,
    ChatResponse,
    RetrievalResponse,
    GenerativeResponse,
    ComparisonResponse,
    HealthResponse,
    ModelStatusResponse,
    UserRegister,
    UserLogin,
    Token,
    UserResponse,
    ConversationCreate,
    ConversationResponse,
    ConversationDetail,
    MessageResponse,
)
from chatbot import find_answer  # Legacy function for backward compatibility
from chatbot_pipelines import (
    retrieval_pipeline,
    generative_pipeline,
    comparison_pipeline,
    rag_pipeline,
    get_model_status,
    get_faq_count
)
from database import connect_to_mongo, close_mongo_connection, get_database
from auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

app = FastAPI(title=APP_TITLE, description=APP_DESCRIPTION, version=APP_VERSION)

# ── CORS Configuration for Frontend ─────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "https://campus-assist-ai-rho.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
)

GENERATIVE_DISABLED_DETAIL = (
    "Generative AI is temporarily unavailable on this instance. "
    "Retrieval mode remains available."
)


def require_generative():
    """Reject generative modes when this instance is retrieval-only."""
    if not ENABLE_GENERATIVE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=GENERATIVE_DISABLED_DETAIL,
        )
    if GENERATIVE_BACKEND == "remote" and not INFERENCE_SERVICE_URL:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Remote inference service is not configured.",
        )


def utc_now() -> datetime:
    """Return the current time as a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def to_utc_iso(value: datetime) -> str:
    """Serialize a datetime as ISO 8601 in UTC with an explicit offset."""
    if value.tzinfo is None:
        # MongoDB returns naive datetimes that are stored as UTC.
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


# ── Startup and Shutdown Events ─────────────────────────────────────
@app.on_event("startup")
async def startup_db_client():
    """Connect to MongoDB on startup."""
    await connect_to_mongo()


@app.on_event("shutdown")
async def shutdown_db_client():
    """Close MongoDB connection on shutdown."""
    await close_mongo_connection()


# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: AUTHENTICATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/auth/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister):
    """Register a new user and return access token."""
    db = get_database()
    
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user (bcrypt is CPU-bound; keep it off the event loop)
    hashed_password = await run_in_threadpool(get_password_hash, user.password)
    user_doc = {
        "email": user.email,
        "hashed_password": hashed_password,
        "full_name": user.full_name,
        "created_at": utc_now(),
        "is_active": True
    }
    
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    # Create access token (auto-login after registration)
    access_token = create_access_token(
        data={"sub": str(user_doc["_id"]), "email": user_doc["email"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return Token(access_token=access_token, token_type="bearer")


@app.post("/auth/login", response_model=Token)
async def login(user: UserLogin):
    """Login and get access token."""
    db = get_database()
    
    # Find user
    user_doc = await db.users.find_one({"email": user.email})
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password (bcrypt is CPU-bound; keep it off the event loop)
    if not await run_in_threadpool(
        verify_password, user.password, user_doc["hashed_password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(
        data={"sub": str(user_doc["_id"]), "email": user_doc["email"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return Token(access_token=access_token, token_type="bearer")


@app.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user information."""
    db = get_database()
    
    user_doc = await db.users.find_one({"_id": ObjectId(current_user["user_id"])})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=str(user_doc["_id"]),
        email=user_doc["email"],
        full_name=user_doc.get("full_name"),
        created_at=to_utc_iso(user_doc["created_at"])
    )


# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: CONVERSATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conv: ConversationCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new conversation."""
    db = get_database()
    
    conversation_doc = {
        "user_id": current_user["user_id"],
        "title": conv.title,
        "mode": conv.mode,
        "messages": [],
        "created_at": utc_now(),
        "updated_at": utc_now()
    }
    
    result = await db.conversations.insert_one(conversation_doc)
    conversation_doc["_id"] = result.inserted_id
    
    return ConversationResponse(
        id=str(conversation_doc["_id"]),
        title=conversation_doc["title"],
        mode=conversation_doc["mode"],
        created_at=to_utc_iso(conversation_doc["created_at"]),
        updated_at=to_utc_iso(conversation_doc["updated_at"]),
        message_count=0
    )


@app.get("/conversations", response_model=list[ConversationResponse])
async def get_conversations(current_user: dict = Depends(get_current_user)):
    """Get all conversations for current user."""
    db = get_database()
    
    conversations = await db.conversations.find(
        {"user_id": current_user["user_id"]}
    ).sort("updated_at", -1).to_list(100)
    
    return [
        ConversationResponse(
            id=str(conv["_id"]),
            title=conv["title"],
            mode=conv.get("mode", "retrieval"),
            created_at=to_utc_iso(conv["created_at"]),
            updated_at=to_utc_iso(conv["updated_at"]),
            message_count=len(conv.get("messages", []))
        )
        for conv in conversations
    ]


@app.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific conversation with all messages."""
    db = get_database()
    
    try:
        conv = await db.conversations.find_one({
            "_id": ObjectId(conversation_id),
            "user_id": current_user["user_id"]
        })
    except:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = [
        MessageResponse(
            role=msg["role"],
            content=msg.get("content"),
            data=msg.get("data"),
            mode=msg.get("mode"),
            timestamp=to_utc_iso(msg["timestamp"])
        )
        for msg in conv.get("messages", [])
    ]
    
    return ConversationDetail(
        id=str(conv["_id"]),
        title=conv["title"],
        mode=conv.get("mode", "retrieval"),
        messages=messages,
        created_at=to_utc_iso(conv["created_at"]),
        updated_at=to_utc_iso(conv["updated_at"])
    )


@app.post("/conversations/{conversation_id}/messages")
async def add_message_to_conversation(
    conversation_id: str,
    question: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """Add a message and get response in a conversation."""
    db = get_database()
    
    # Get conversation
    try:
        conv = await db.conversations.find_one({
            "_id": ObjectId(conversation_id),
            "user_id": current_user["user_id"]
        })
    except:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Use mode from request if provided, otherwise use conversation's stored mode
    mode = question.mode if question.mode else conv.get("mode", "retrieval")

    if mode in {"generative", "compare", "rag"}:
        require_generative()

    # Add user message
    user_message = {
        "role": "user",
        "content": question.question,
        "timestamp": utc_now()
    }
    
    # Get response based on mode
    if mode == "retrieval":
        result = await run_in_threadpool(retrieval_pipeline, question.question)
        assistant_message = {
            "role": "assistant",
            "data": result,
            "mode": "retrieval",
            "timestamp": utc_now()
        }
    elif mode == "generative":
        result = await run_in_threadpool(generative_pipeline, question.question)
        if result["error"]:
            raise HTTPException(status_code=503, detail=result["error"])
        assistant_message = {
            "role": "assistant",
            "data": result,
            "mode": "generative",
            "timestamp": utc_now()
        }
    elif mode == "compare":
        result = await run_in_threadpool(comparison_pipeline, question.question)
        if result.get("comparison_status") != "both_success":
            detail = (
                "Compare mode requires both retrieval and generative "
                "responses."
            )
            if result.get("generative_error"):
                detail += f" Generative error: {result['generative_error']}"
            raise HTTPException(status_code=503, detail=detail)
        assistant_message = {
            "role": "assistant",
            "data": result,
            "mode": "compare",
            "timestamp": utc_now()
        }
    elif mode == "rag":
        result = await run_in_threadpool(rag_pipeline, question.question)
        assistant_message = {
            "role": "assistant",
            "data": result,
            "mode": "rag",
            "timestamp": utc_now()
        }
    else:
        raise HTTPException(status_code=400, detail="Invalid conversation mode")
    
    # Update conversation
    await db.conversations.update_one(
        {"_id": ObjectId(conversation_id)},
        {
            "$push": {"messages": {"$each": [user_message, assistant_message]}},
            "$set": {"updated_at": utc_now()}
        }
    )
    
    return {
        "user_message": MessageResponse(
            role=user_message["role"],
            content=user_message["content"],
            timestamp=to_utc_iso(user_message["timestamp"])
        ),
        "assistant_message": MessageResponse(
            role=assistant_message["role"],
            data=assistant_message["data"],
            mode=assistant_message["mode"],
            timestamp=to_utc_iso(assistant_message["timestamp"])
        )
    }


@app.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a conversation."""
    db = get_database()
    
    try:
        result = await db.conversations.delete_one({
            "_id": ObjectId(conversation_id),
            "user_id": current_user["user_id"]
        })
    except:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return None


# ═══════════════════════════════════════════════════════════════════════════
# LEGACY ENDPOINTS (Backward Compatibility)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/")
def root():
    """Welcome message and basic project info."""
    return {
        "project": APP_TITLE,
        "description": APP_DESCRIPTION,
        "version": APP_VERSION,
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse)
def health():
    """API health check."""
    return HealthResponse(status="ok", version=APP_VERSION)


@app.get("/faqs")
def faqs():
    """Return all available FAQ entries."""
    # Import here to avoid circular dependency
    from chatbot import get_faqs
    return get_faqs()


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """
    Legacy chat endpoint (backward compatible with existing frontend).
    Uses FAQ retrieval with AI fallback if enabled.
    """
    answer, matched_faq, confidence, source, is_ai, disclaimer = find_answer(req.question)
    
    return ChatResponse(
        question=req.question,
        answer=answer,
        matched_faq=matched_faq,
        confidence=confidence,
        source=source,
        is_ai_generated=is_ai,
        disclaimer=disclaimer,
    )


# ═══════════════════════════════════════════════════════════════════════════
# STEP 2: SEPARATE PIPELINE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/chat/retrieval", response_model=RetrievalResponse)
def chat_retrieval(req: ChatRequest):
    """
    Retrieval-based chatbot endpoint (FAQ matching only).
    
    Uses string similarity to match user questions with campus FAQs.
    Does NOT call the generative model.
    
    Returns:
    - Matched FAQ answer if confidence >= threshold
    - Fallback message if no good match found
    - Confidence score and source attribution
    """
    result = retrieval_pipeline(req.question)
    
    return RetrievalResponse(
        question=req.question,
        answer=result["answer"],
        source=result["source"],
        matched_faq=result["matched_faq"],
        confidence=result["confidence"],
        mode="retrieval",
        response_time_ms=result["response_time_ms"]
    )


@app.post("/chat/generative", response_model=GenerativeResponse)
def chat_generative(req: ChatRequest):
    """
    Generative chatbot endpoint (Fine-tuned DialoGPT-small + LoRA).
    
    Uses the fine-tuned model to generate conversational responses.
    Does NOT use FAQ retrieval.
    
    IMPORTANT:
    - Model trained on Cornell Movie-Dialogues Corpus (NOT campus data)
    - Responses are conversational, not factual campus information
    - For demonstration purposes only
    
    Returns:
    - Generated text response
    - Model information and disclaimer
    """
    require_generative()
    result = generative_pipeline(req.question)
    
    # Check if generation failed
    if result["error"]:
        raise HTTPException(
            status_code=503,
            detail=f"Generative model unavailable: {result['error']}"
        )
    
    disclaimer = (
        "This is an experimental response from a model fine-tuned on "
        "Saint Mary's University (Canada) FAQ data. It is not verified "
        "information about our institution."
    )
    
    return GenerativeResponse(
        question=req.question,
        answer=result["answer"],
        model_name=result["model_name"],
        model_dataset=result["model_dataset"],
        mode="generative",
        response_time_ms=result["response_time_ms"],
        disclaimer=disclaimer
    )


@app.post("/chat/compare", response_model=ComparisonResponse)
def chat_compare(req: ChatRequest):
    """
    Comparison mode endpoint (both retrieval and generative).
    
    Executes BOTH pipelines independently with the same question:
    1. Retrieval-based FAQ matching
    2. Fine-tuned generative model
    
    Returns both results side-by-side for comparison.
    If one pipeline fails, still returns the successful result.
    
    Does NOT substitute one model's answer for the other.
    """
    require_generative()
    result = comparison_pipeline(req.question)

    if result.get("comparison_status") != "both_success":
        detail = "Compare mode requires both retrieval and generative responses."
        if result.get("generative_error"):
            detail += f" Generative error: {result['generative_error']}"
        raise HTTPException(status_code=503, detail=detail)
    
    # Build retrieval response (if successful)
    retrieval_response = None
    if result["retrieval_result"]:
        r = result["retrieval_result"]
        retrieval_response = RetrievalResponse(
            question=req.question,
            answer=r["answer"],
            source="retrieval",
            matched_faq=r["matched_faq"],
            confidence=r["confidence"],
            mode="retrieval",
            response_time_ms=r["response_time_ms"]
        )
    
    # Build generative response (if successful)
    generative_response = None
    if result["generative_result"]:
        g = result["generative_result"]
        disclaimer = (
            "This is an experimental response from a model fine-tuned on "
            "Saint Mary's University (Canada) FAQ data. It is not verified "
            "information about our institution."
        )
        generative_response = GenerativeResponse(
            question=req.question,
            answer=g["answer"],
            model_name=g["model_name"],
            model_dataset=g["model_dataset"],
            mode="generative",
            response_time_ms=g["response_time_ms"],
            disclaimer=disclaimer
        )
    
    return ComparisonResponse(
        question=req.question,
        retrieval_result=retrieval_response,
        generative_result=generative_response,
        comparison_status=result["comparison_status"],
        total_response_time_ms=result["total_response_time_ms"]
    )


@app.post("/chat/rag")
def chat_rag(req: ChatRequest):
    """
    RAG (Retrieval-Augmented Generation) endpoint.
    
    Combines retrieval and generation:
    1. Retrieves relevant FAQ from knowledge base
    2. Passes retrieved context to fine-tuned DialoGPT model
    3. Generates grounded answer based on FAQ context
    
    Fallback to retrieved answer if generation fails.
    """
    require_generative()
    result = rag_pipeline(req.question)
    
    # Note: errors are handled internally, result["error"] is informational
    
    return {
        "question": req.question,
        "answer": result["answer"],
        "source": result["source"],
        "retrieved_faq_question": result.get("retrieved_faq_question"),
        "retrieved_faq_answer": result.get("retrieved_faq_answer"),
        "retrieval_confidence": result["retrieval_confidence"],
        "mode": "rag",
        "response_time_ms": result["response_time_ms"],
        "error": result.get("error")
    }


# ═══════════════════════════════════════════════════════════════════════════
# MODEL STATUS ENDPOINT
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/models/status", response_model=ModelStatusResponse)
def model_status():
    """
    Get model availability and status information.
    
    Returns:
    - Backend health status
    - Retrieval availability (always true)
    - Generative model loading status
    - Model details if loaded
    - FAQ count
    """
    status = get_model_status()
    
    return ModelStatusResponse(
        backend_status="ok",
        retrieval_available=status["retrieval_available"],
        generative_available=status["generative_available"],
        generative_model_loaded=status["generative_model_loaded"],
        generative_model_name=status["generative_model_name"],
        generative_checkpoint=status["generative_checkpoint"],
        faq_count=status["faq_count"]
    )
