# Low-Level Design (LLD) - CampusAssist AI

**Project:** CampusAssist AI  
**Version:** 0.1.0  
**Date:** November 26, 2026

---

## Table of Contents

1. [Frontend Component Details](#1-frontend-component-details)
2. [Backend Module Details](#2-backend-module-details)
3. [API Specification](#3-api-specification)
4. [Data Models](#4-data-models)
5. [Algorithms](#5-algorithms)
6. [Error Handling](#6-error-handling)
7. [Configuration](#7-configuration)

---

## 1. Frontend Component Details

### 1.1 App.jsx (Root Component)

**File**: `frontend/src/App.jsx`  
**Lines**: ~60  
**Purpose**: Application root, layout management, state orchestration

**State Variables:**
```javascript
const [isSidebarOpen, setIsSidebarOpen] = useState(true)   // Sidebar visibility
const [serverStatus, setServerStatus] = useState('checking') // 'checking', 'online', 'offline'
const [chatKey, setChatKey] = useState(0)                   // Force Chat remount on new chat
```

**Lifecycle:**
```javascript
useEffect(() => {
  // On mount:
  // 1. Check backend health (checkHealth API call)
  // 2. Set serverStatus based on result
  // 3. Auto-hide sidebar on mobile (<768px)
  // 4. Add resize listener for responsive sidebar
}, [])
```

**Functions:**
- `handleNewChat()`: Increments chatKey to remount Chat component (clears history)
- `toggleSidebar()`: Toggles isSidebarOpen state

**Render Structure:**
```
<div className="flex h-screen">
  <Sidebar isOpen={isSidebarOpen} onNewChat={handleNewChat} onClose={...} />
  <div className="flex-1 flex flex-col">
    <Header with server status indicator />
    <Chat key={chatKey} serverStatus={serverStatus} />
  </div>
</div>
```

---

### 1.2 Sidebar.jsx

**File**: `frontend/src/components/Sidebar.jsx`  
**Lines**: 112  
**Purpose**: Navigation, branding, sample FAQ display

**Props:**
- `isOpen` (boolean): Sidebar visibility state
- `onNewChat` (function): Callback for new chat button
- `onClose` (function): Callback to close sidebar (mobile)

**State:**
```javascript
const [showFAQs, setShowFAQs] = useState(false)  // Sample questions collapse state
```

**Sample FAQs Array:**
```javascript
const sampleFAQs = [
  'What are the library timings?',
  'How do I apply for a hostel room?',
  'Where is the placement cell?',
  'How can I access the college Wi-Fi?',
  'What is the attendance requirement?',
]
```

**Responsive Behavior:**
- **Desktop** (≥768px): Always visible, `translate-x-0`
- **Mobile** (<768px): Overlay with backdrop, `translate-x-full` when closed
- **Transition**: `transition-transform duration-300 ease-in-out`

**UI Elements:**
1. Logo Header: Gradient "CA" badge + "CampusAssist" text
2. New Chat Button: Blue gradient button with plus icon
3. Sample Questions: Collapsible list of 5 FAQs
4. Footer: Status indicators (FAQ active, AI model name)

---

### 1.3 Chat.jsx

**File**: `frontend/src/components/Chat.jsx`  
**Lines**: 160  
**Purpose**: Main chat interface, message management, API communication

**Props:**
- `serverStatus` (string): 'online', 'offline', or 'checking'

**State Variables:**
```javascript
const [messages, setMessages] = useState([])      // Array of message objects
const [isLoading, setIsLoading] = useState(false) // API request in progress
```

**Refs:**
```javascript
const messagesEndRef = useRef(null)          // Auto-scroll anchor
const messagesContainerRef = useRef(null)    // Scroll container
```

**Message Object Structure:**
```javascript
{
  role: 'user' | 'assistant',
  content: string,
  timestamp: ISO string,
  source?: 'faq' | 'ai_generated' | 'system',
  is_ai_generated?: boolean,
  confidence?: number,
  matched_faq?: string,
  disclaimer?: string,
  error?: boolean
}
```

**Key Functions:**

**`handleSendMessage(content)`**:
```javascript
async function handleSendMessage(content) {
  // 1. Create user message object
  const userMessage = {
    role: 'user',
    content,
    timestamp: new Date().toISOString()
  }
  
  // 2. Add user message to state
  setMessages(prev => [...prev, userMessage])
  setIsLoading(true)
  
  // 3. Call API
  const result = await sendMessage(content)
  
  // 4. Handle response
  if (result.success) {
    const assistantMessage = {
      role: 'assistant',
      content: result.data.answer,
      timestamp: new Date().toISOString(),
      source: result.data.source,
      confidence: result.data.confidence,
      matched_faq: result.data.matched_faq,
      disclaimer: result.data.disclaimer
    }
    setMessages(prev => [...prev, assistantMessage])
  } else {
    // Add error message
    const errorMessage = {
      role: 'assistant',
      content: `Error: ${result.error}`,
      timestamp: new Date().toISOString(),
      error: true
    }
    setMessages(prev => [...prev, errorMessage])
  }
  
  setIsLoading(false)
}
```

**`scrollToBottom()`**:
```javascript
useEffect(() => {
  messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
}, [messages])
```

**Initial Welcome Message:**
```javascript
useEffect(() => {
  setMessages([{
    role: 'assistant',
    content: 'Hello! I\'m CampusAssist AI...',
    timestamp: new Date().toISOString(),
    source: 'system'
  }])
}, [])
```

---

### 1.4 Message.jsx

**File**: `frontend/src/components/Message.jsx`  
**Lines**: 90  
**Purpose**: Render individual message bubble with metadata

**Props:**
- `message` (object): Message object with all fields

**Conditional Styling:**
- **User messages**: Blue background (`bg-blue-600`), right-aligned
- **AI messages**: White background (`bg-white`), left-aligned, border
- **Error messages**: Red background (`bg-red-50`), red text

**Avatar Icons:**
- **User**: Person icon (white on blue)
- **Assistant**: Chat bubble icon (grey on grey)

**Metadata Display (AI messages only):**
```javascript
{!isUser && !message.error && (
  <div className="metadata">
    <span>
      <div className={source === 'faq' ? 'bg-green-500' : 'bg-blue-500'} />
      {source === 'faq' ? 'FAQ Match' : 'AI Generated'}
    </span>
    <span>Confidence: {(confidence * 100).toFixed(0)}%</span>
    <span>Matched: "{matched_faq}"</span>
  </div>
)}
```

**Disclaimer Display:**
```javascript
{message.disclaimer && !message.error && (
  <div className="border-t mt-3 pt-3">
    <WarningIcon />
    <p>{message.disclaimer}</p>
  </div>
)}
```

**Timestamp:**
```javascript
{new Date(message.timestamp).toLocaleTimeString()}
```

---

### 1.5 MessageInput.jsx

**File**: `frontend/src/components/MessageInput.jsx`  
**Lines**: 90  
**Purpose**: Text input with send button, keyboard shortcuts

**Props:**
- `onSendMessage` (function): Callback with message text
- `isLoading` (boolean): Disable during API call
- `disabled` (boolean): Disable when server offline

**State:**
```javascript
const [input, setInput] = useState('')  // Current input text
```

**Ref:**
```javascript
const textareaRef = useRef(null)  // Auto-growing textarea
```

**Auto-Growing Textarea:**
```javascript
useEffect(() => {
  if (textareaRef.current) {
    textareaRef.current.style.height = 'auto'
    textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px'
  }
}, [input])
```

**Keyboard Shortcuts:**
```javascript
const handleKeyDown = (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()      // Prevent newline
    handleSubmit(e)         // Send message
  }
  // Shift+Enter adds newline (default textarea behavior)
}
```

**Submit Handler:**
```javascript
const handleSubmit = (e) => {
  e.preventDefault()
  if (input.trim() && !isLoading && !disabled) {
    onSendMessage(input.trim())
    setInput('')  // Clear input
  }
}
```

**UI Features:**
- Clear button (X icon) when text present
- Character counter below textarea
- Loading spinner in send button during request
- Disabled states with visual feedback

---

### 1.6 API Service (api.js)

**File**: `frontend/src/services/api.js`  
**Lines**: 70  
**Purpose**: Backend communication abstraction

**Axios Instance:**
```javascript
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000  // 30 seconds
})
```

**Function: `sendMessage(question)`**
```javascript
export const sendMessage = async (question) => {
  try {
    const response = await api.post('/chat', { question })
    return { success: true, data: response.data }
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to connect'
    }
  }
}
```

**Function: `getFAQs()`**
```javascript
export const getFAQs = async () => {
  try {
    const response = await api.get('/faqs')
    return { success: true, data: response.data }
  } catch (error) {
    return { success: false, error: error.message }
  }
}
```

**Function: `checkHealth()`**
```javascript
export const checkHealth = async () => {
  try {
    const response = await api.get('/health')
    return { success: true, data: response.data }
  } catch (error) {
    return { success: false, error: error.message }
  }
}
```

**Error Handling Strategy:**
- Never throw exceptions
- Always return `{success, data/error}` object
- Extract error message from various sources:
  1. `error.response?.data?.detail` (FastAPI validation errors)
  2. `error.message` (network errors)
  3. Generic fallback message

---

## 2. Backend Module Details

### 2.1 main.py (FastAPI Application)

**File**: `main.py`  
**Lines**: 75  
**Purpose**: API endpoints, CORS, request routing

**Imports:**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import APP_TITLE, APP_DESCRIPTION, APP_VERSION
from schemas import ChatRequest, ChatResponse, HealthResponse
from chatbot import get_faqs, find_answer
```

**Application Initialization:**
```python
app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION
)
```

**CORS Middleware:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Endpoint: `GET /`**
```python
@app.get("/")
def root():
    return {
        "project": APP_TITLE,
        "description": APP_DESCRIPTION,
        "version": APP_VERSION,
        "docs": "/docs"
    }
```

**Endpoint: `GET /health`**
```python
@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", version=APP_VERSION)
```

**Endpoint: `GET /faqs`**
```python
@app.get("/faqs")
def faqs():
    return get_faqs()  # Returns list of FAQ dicts
```

**Endpoint: `POST /chat`**
```python
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    # Unpack 6-value tuple from find_answer
    answer, matched_faq, confidence, source, is_ai, disclaimer = find_answer(req.question)
    
    return ChatResponse(
        question=req.question,
        answer=answer,
        matched_faq=matched_faq,
        confidence=confidence,
        source=source,
        is_ai_generated=is_ai,
        disclaimer=disclaimer
    )
```

---

### 2.2 config.py (Configuration)

**File**: `config.py`  
**Lines**: 60  
**Purpose**: Application constants, paths, feature flags

**Application Metadata:**
```python
APP_TITLE = "CampusAssist AI"
APP_DESCRIPTION = "AI-powered conversational campus helpdesk prototype"
APP_VERSION = "0.1.0"
```

**File Paths:**
```python
DATA_PATH = os.path.join(os.path.dirname(__file__), "data.json")

LORA_CHECKPOINT_PATH = os.path.join(
    os.path.dirname(__file__), 
    "models", "cornell_lora_v3", "best_checkpoint"
)
```

**FAQ Matching:**
```python
MATCH_THRESHOLD = 0.45  # Minimum similarity score (45%)
```

**Feature Flags:**
```python
AI_FALLBACK_ENABLED = False  # Master switch for AI model
LOG_AI_RESPONSES = True      # Log AI outputs for review
```

**Model Configuration:**
```python
BASE_MODEL_NAME = "microsoft/DialoGPT-small"
```

**Generation Parameters:**
```python
GENERATION_CONFIG = {
    "max_length": 100,
    "temperature": 0.7,
    "repetition_penalty": 1.8,      # Increased from 1.0 to fix loops
    "no_repeat_ngram_size": 3,      # Block 3-gram repetition
    "do_sample": True,
    "top_p": 0.9,
    "pad_token_id": 50256,          # GPT-2 EOS token
}
```

**Disclaimer Text:**
```python
AI_DISCLAIMER = (
    "⚠️ This is an AI-generated response and may not be accurate. "
    "Please verify with campus staff for important information."
)
```

---

### 2.3 schemas.py (Pydantic Models)

**File**: `schemas.py`  
**Lines**: 40  
**Purpose**: Request/response validation, type safety

**ChatRequest Model:**
```python
class ChatRequest(BaseModel):
    question: str
    
    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Question must not be empty or whitespace-only.")
        return v.strip()
```

**ChatResponse Model:**
```python
class ChatResponse(BaseModel):
    question: str
    answer: str
    matched_faq: str | None = None
    confidence: float
    
    # Stage 1: Source Attribution Fields (Backward Compatible)
    source: str = "faq"                    # "faq" or "ai_generated"
    is_ai_generated: bool = False          # Flag for frontend styling
    disclaimer: str | None = None          # Warning text for AI responses
```

**HealthResponse Model:**
```python
class HealthResponse(BaseModel):
    status: str
    version: str
```

**Pydantic Features:**
- Automatic validation on request
- Type coercion (e.g., int to str)
- JSON serialization for response
- OpenAPI schema generation (Swagger docs)

---

### 2.4 chatbot.py (Core Logic)

**File**: `chatbot.py`  
**Lines**: 220  
**Purpose**: FAQ retrieval, AI model management, response generation

**Module-Level Variables:**
```python
_FAQ_DATA: list[dict] = json.load(f)  # Loaded once at startup
_AI_MODEL = None                       # Lazy-loaded model
_AI_TOKENIZER = None                   # Lazy-loaded tokenizer

FALLBACK_ANSWER = "Sorry, I couldn't find a matching answer..."
```

**Function: `_normalize(text: str) -> str`**
```python
def _normalize(text: str) -> str:
    """Lowercase, strip, and collapse whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)   # Remove punctuation
    return re.sub(r"\s+", " ", text)       # Collapse spaces
```

**Function: `get_faqs() -> list[dict]`**
```python
def get_faqs() -> list[dict]:
    """Return all FAQ entries."""
    return _FAQ_DATA
```

**Function: `_load_ai_model()`**
```python
def _load_ai_model():
    """Load V3 LoRA model for AI fallback generation."""
    global _AI_MODEL, _AI_TOKENIZER
    
    if _AI_MODEL is not None:
        return  # Already loaded
    
    try:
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
        _AI_MODEL.eval()
        
        # Load tokenizer
        _AI_TOKENIZER = AutoTokenizer.from_pretrained(LORA_CHECKPOINT_PATH)
        _AI_TOKENIZER.pad_token = _AI_TOKENIZER.eos_token
        
        print(f"✅ AI model loaded successfully")
        
    except ImportError as e:
        print(f"⚠️ AI model loading failed - missing dependencies: {e}")
        raise
    except Exception as e:
        print(f"❌ AI model loading error: {e}")
        raise
```

**Function: `_generate_ai_response(question: str) -> str`**
```python
def _generate_ai_response(question: str) -> str:
    """Generate response using V3 LoRA model."""
    if _AI_MODEL is None or _AI_TOKENIZER is None:
        raise RuntimeError("AI model not loaded")
    
    import torch
    
    # Encode input
    inputs = _AI_TOKENIZER.encode(
        question + _AI_TOKENIZER.eos_token, 
        return_tensors="pt"
    )
    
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
```

**Function: `find_answer(user_question: str)`**
```python
def find_answer(user_question: str) -> tuple[str, str | None, float, str, bool, str | None]:
    """
    Return (answer, matched_faq, confidence, source, is_ai, disclaimer).
    
    Returns 6-tuple for backward compatibility.
    """
    normalized_input = _normalize(user_question)
    best_score = 0.0
    best_faq: dict | None = None

    # ── FAQ matching ──────────────────────────────────────────
    for faq in _FAQ_DATA:
        score = SequenceMatcher(
            None, 
            normalized_input, 
            _normalize(faq["question"])
        ).ratio()
        if score > best_score:
            best_score = score
            best_faq = faq

    # ── FAQ match found ───────────────────────────────────────
    if best_faq and best_score >= MATCH_THRESHOLD:
        return (
            best_faq["answer"], 
            best_faq["question"], 
            round(best_score, 4),
            "faq",      # source
            False,      # is_ai_generated
            None,       # disclaimer
        )

    # ── No FAQ match: check if AI fallback enabled ────────────
    if AI_FALLBACK_ENABLED:
        try:
            if _AI_MODEL is None:
                _load_ai_model()
            
            ai_answer = _generate_ai_response(user_question)
            
            return (
                ai_answer,
                None,                  # matched_faq
                round(best_score, 4),  # confidence (of FAQ attempt)
                "ai_generated",        # source
                True,                  # is_ai_generated
                AI_DISCLAIMER,         # disclaimer
            )
        except Exception as e:
            print(f"⚠️ AI generation failed: {e}")
            # Fall through to default fallback
    
    # ── Default fallback ──────────────────────────────────────
    return (
        FALLBACK_ANSWER, 
        None, 
        round(best_score, 4),
        "faq",      # source (fallback is still FAQ system)
        False,      # is_ai_generated
        None,       # disclaimer
    )
```

---

## 3. API Specification

### 3.1 Endpoint: GET /

**Purpose**: Welcome message and API information

**Request:**
- Method: GET
- URL: `http://localhost:8000/`
- Headers: None required
- Body: None

**Response:**
```json
{
  "project": "CampusAssist AI",
  "description": "AI-powered conversational campus helpdesk prototype",
  "version": "0.1.0",
  "docs": "/docs"
}
```

**Status Codes:**
- 200: Success

---

### 3.2 Endpoint: GET /health

**Purpose**: Server health check

**Request:**
- Method: GET
- URL: `http://localhost:8000/health`
- Headers: None required
- Body: None

**Response:**
```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

**Status Codes:**
- 200: Success

---

### 3.3 Endpoint: GET /faqs

**Purpose**: Retrieve all FAQ entries

**Request:**
- Method: GET
- URL: `http://localhost:8000/faqs`
- Headers: None required
- Body: None

**Response:**
```json
[
  {
    "question": "What are the library timings?",
    "answer": "The campus library is generally open from 8 AM to 8 PM on weekdays. Please verify the exact hours with your institution."
  },
  {
    "question": "How do I apply for a hostel room?",
    "answer": "Hostel applications are typically submitted through the student affairs office..."
  }
  // ... 13 more FAQs
]
```

**Status Codes:**
- 200: Success

---

### 3.4 Endpoint: POST /chat

**Purpose**: Process student question and return answer

**Request:**
- Method: POST
- URL: `http://localhost:8000/chat`
- Headers:
  - `Content-Type: application/json`
- Body:
```json
{
  "question": "What are the library timings?"
}
```

**Validation:**
- `question` must be non-empty string
- Whitespace-only questions rejected with 422 error

**Response (FAQ Match):**
```json
{
  "question": "What are the library timings?",
  "answer": "The campus library is generally open from 8 AM to 8 PM on weekdays...",
  "matched_faq": "What are the library timings?",
  "confidence": 1.0,
  "source": "faq",
  "is_ai_generated": false,
  "disclaimer": null
}
```

**Response (No Match, AI Disabled):**
```json
{
  "question": "What is quantum physics?",
  "answer": "Sorry, I couldn't find a matching answer. Please visit the college help desk...",
  "matched_faq": null,
  "confidence": 0.3245,
  "source": "faq",
  "is_ai_generated": false,
  "disclaimer": null
}
```

**Response (AI Generated):**
```json
{
  "question": "Tell me about the campus",
  "answer": "The campus offers various facilities...",
  "matched_faq": null,
  "confidence": 0.3812,
  "source": "ai_generated",
  "is_ai_generated": true,
  "disclaimer": "⚠️ This is an AI-generated response and may not be accurate..."
}
```

**Status Codes:**
- 200: Success
- 422: Validation error (empty question)
- 500: Internal server error

**Error Response (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "question"],
      "msg": "Question must not be empty or whitespace-only.",
      "type": "value_error"
    }
  ]
}
```

---

## 4. Data Models

### 4.1 FAQ Data Model

**File**: `data.json`  
**Format**: JSON array

**Structure:**
```json
[
  {
    "question": string,  // Student's question
    "answer": string     // Campus staff's answer
  }
]
```

**Example:**
```json
{
  "question": "What are the library timings?",
  "answer": "The campus library is generally open from 8 AM to 8 PM on weekdays. Please verify the exact hours with your institution."
}
```

**Current Count**: 15 FAQs

**Topics Covered:**
1. Library timings
2. Hostel applications
3. Placement cell location
4. Bonafide certificate procedure
5. College Wi-Fi access
6. Department head information
7. Exam schedules
8. Fee payment
9. Gym/sports facilities
10. Student clubs
11. ID card renewal
12. Attendance requirements
13. Campus medical center
14. Transcript requests
15. College bus routes

---

### 4.2 Message Object Model (Frontend)

**Used in**: `Chat.jsx` state

**Structure:**
```javascript
{
  role: 'user' | 'assistant',      // Message sender
  content: string,                  // Message text
  timestamp: string,                // ISO 8601 datetime
  source?: 'faq' | 'ai_generated' | 'system',  // Response source
  is_ai_generated?: boolean,        // AI flag
  confidence?: number,              // 0.0 to 1.0
  matched_faq?: string,             // Original FAQ question
  disclaimer?: string,              // Warning text
  error?: boolean                   // Error flag
}
```

---

### 4.3 Training Data Model

**File**: `datasets/cornell/*.jsonl`  
**Format**: JSON Lines

**Structure:**
```json
{"input": "prompt text", "response": "response text"}
```

**Example:**
```json
{"input": "How are you?", "response": "I'm doing well, thanks for asking!"}
```

**Files:**
- `train.jsonl`: 175,381 lines
- `validation.jsonl`: 22,037 lines
- `test.jsonl`: 22,691 lines

---

## 5. Algorithms

### 5.1 FAQ Matching Algorithm

**Algorithm**: Gestalt Pattern Matching (SequenceMatcher)

**Input:**
- User question (string)
- FAQ database (list of 15 questions)

**Process:**
```
1. Normalize user question:
   - Convert to lowercase
   - Remove punctuation
   - Collapse whitespace

2. For each FAQ question:
   a. Normalize FAQ question
   b. Calculate similarity ratio using SequenceMatcher
   c. Track best score and best FAQ

3. If best_score >= MATCH_THRESHOLD (0.45):
   - Return FAQ answer
   - Include matched question
   - Set confidence = best_score
   - Set source = "faq"

4. Else if AI_FALLBACK_ENABLED:
   - Load model (if not loaded)
   - Generate AI response
   - Set source = "ai_generated"
   - Add disclaimer

5. Else:
   - Return fallback message
   - Set source = "faq"
```

**Complexity:**
- Time: O(n * m) where n = num FAQs, m = avg question length
- Space: O(1) (no additional storage)

**Example:**
```
User: "library hours?"
Normalized: "library hours"

FAQ 1: "What are the library timings?"
Normalized: "what are the library timings"
Similarity: 0.6154

FAQ 2: "How do I apply for a hostel room?"
Normalized: "how do i apply for a hostel room"
Similarity: 0.1538

...

Best Match: FAQ 1 (score 0.6154 > 0.45)
Result: Return FAQ 1 answer
```

---

### 5.2 AI Response Generation Algorithm

**Input:**
- User question (string)
- Loaded model (DialoGPT + LoRA)
- Generation config (temperature, repetition_penalty, etc.)

**Process:**
```
1. Tokenization:
   - Encode question using GPT-2 tokenizer
   - Append EOS token
   - Convert to tensor

2. Model Inference:
   - Forward pass through DialoGPT base model
   - Apply LoRA adapters (rank-4 transformations)
   - Generate tokens autoregressively

3. Decoding:
   - Convert token IDs back to text
   - Skip special tokens (<|endoftext|>)
   - Remove input prompt from output

4. Post-processing:
   - Strip whitespace
   - Truncate at max_length
   - Apply repetition penalty during generation

5. Return:
   - Generated response text
   - Add disclaimer
   - Set source = "ai_generated"
```

**Generation Parameters:**
- `max_length`: 100 tokens
- `temperature`: 0.7 (controls randomness)
- `top_p`: 0.9 (nucleus sampling)
- `repetition_penalty`: 1.8 (penalize repetition)
- `no_repeat_ngram_size`: 3 (block 3-gram repeats)

---

### 5.3 Text Normalization Algorithm

**Function**: `_normalize(text)`

**Input**: Raw text string

**Output**: Normalized text string

**Steps:**
```python
def _normalize(text: str) -> str:
    # Step 1: Convert to lowercase
    text = text.lower()
    
    # Step 2: Strip leading/trailing whitespace
    text = text.strip()
    
    # Step 3: Remove all punctuation (keep only \w and \s)
    text = re.sub(r"[^\w\s]", "", text)
    
    # Step 4: Collapse multiple spaces into single space
    text = re.sub(r"\s+", " ", text)
    
    return text
```

**Examples:**
```
Input:  "What are the library timings?"
Output: "what are the library timings"

Input:  "How   do   I   apply?  "
Output: "how do i apply"

Input:  "Library hours???"
Output: "library hours"
```

---

## 6. Error Handling

### 6.1 Frontend Error Handling

**Network Errors (api.js):**
```javascript
catch (error) {
  return {
    success: false,
    error: error.response?.data?.detail  // FastAPI validation
        || error.message                  // Axios network error
        || 'Failed to connect to server'  // Generic fallback
  }
}
```

**Display Strategy (Chat.jsx):**
- Show error message in red bubble
- Include error icon
- Suggest checking server status
- Allow user to retry

**Server Offline Detection (App.jsx):**
```javascript
const result = await checkHealth()
setServerStatus(result.success ? 'online' : 'offline')
```
- Red dot + "Disconnected" in header
- Input field disabled
- Clear error message

---

### 6.2 Backend Error Handling

**Pydantic Validation Errors:**
```python
# Automatic 422 response with error details
{
  "detail": [
    {
      "loc": ["body", "question"],
      "msg": "Question must not be empty",
      "type": "value_error"
    }
  ]
}
```

**AI Model Loading Errors:**
```python
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    # ... load model
except ImportError as e:
    print(f"⚠️ AI model loading failed - missing dependencies: {e}")
    # Fall through to FAQ fallback
except Exception as e:
    print(f"❌ AI model loading error: {e}")
    # Fall through to FAQ fallback
```

**AI Generation Errors:**
```python
if AI_FALLBACK_ENABLED:
    try:
        ai_answer = _generate_ai_response(user_question)
        return (..., "ai_generated", True, AI_DISCLAIMER)
    except Exception as e:
        print(f"⚠️ AI generation failed: {e}")
        # Fall through to default fallback
```

**Graceful Degradation:**
- AI errors never crash the application
- Always return FAQ fallback as last resort
- Log errors for debugging
- Never expose internal errors to users

---

## 7. Configuration

### 7.1 Frontend Configuration

**Environment Variables:**
- `VITE_API_URL`: Backend base URL (default: `http://localhost:8000`)

**Build Configuration (vite.config.js):**
```javascript
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
```

**Tailwind Configuration (tailwind.config.js):**
```javascript
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          900: '#1e3a8a',
        },
      },
    },
  },
}
```

---

### 7.2 Backend Configuration

**Environment Variables (Future):**
- `DATABASE_URL`: PostgreSQL connection string
- `MODEL_CACHE_DIR`: Hugging Face cache directory
- `LOG_LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)
- `CORS_ORIGINS`: Allowed CORS origins

**Current Configuration (config.py):**
- All settings hardcoded in `config.py`
- Suitable for development
- Production should use environment variables

**Running the Backend:**
```bash
# Development with auto-reload
uvicorn main:app --reload --port 8000

# Production with multiple workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Document Information

**Version**: 1.0  
**Last Updated**: November 26, 2026  
**Authors**: CampusAssist AI Development Team  
**Status**: Approved for Implementation

