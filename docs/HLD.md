# High-Level Design (HLD) - CampusAssist AI

**Project:** CampusAssist AI - Intelligent Conversational Campus Helpdesk  
**Version:** 0.1.0  
**Date:** November 26, 2026

---

## 1. Project Overview

### 1.1 Purpose
CampusAssist AI is an intelligent conversational chatbot designed to assist students with campus-related queries. The system provides instant responses through a combination of FAQ retrieval and fine-tuned AI language models.

### 1.2 Scope
- **Primary Function**: Answer student questions about campus facilities, procedures, and services
- **Target Users**: College/university students seeking campus information
- **Deployment**: Web-based application accessible via browser

### 1.3 Key Features
- Real-time chat interface with professional UI/UX
- FAQ retrieval using string similarity matching
- Fine-tuned DialoGPT-small model (trained on Cornell Movie Dialogues)
- Source attribution (FAQ vs AI-generated responses)
- Responsive design for desktop and mobile devices
- RESTful API for extensibility

---

## 2. System Architecture

### 2.1 Three-Tier Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        A[React Frontend<br/>Port 5173]
    end
    
    subgraph "Application Layer"
        B[FastAPI Backend<br/>Port 8000]
        C[FAQ Retrieval Engine]
        D[AI Model Manager]
    end
    
    subgraph "Data Layer"
        E[(FAQ Database<br/>data.json)]
        F[(DialoGPT Model<br/>LoRA Adapters)]
        G[(Cornell Dataset<br/>220K pairs)]
    end
    
    A -->|HTTP/REST| B
    B --> C
    B --> D
    C --> E
    D --> F
    D --> G
    
    style A fill:#3b82f6,stroke:#1e40af,color:#fff
    style B fill:#10b981,stroke:#059669,color:#fff
    style C fill:#f59e0b,stroke:#d97706,color:#fff
    style D fill:#f59e0b,stroke:#d97706,color:#fff
    style E fill:#6366f1,stroke:#4f46e5,color:#fff
    style F fill:#6366f1,stroke:#4f46e5,color:#fff
    style G fill:#6366f1,stroke:#4f46e5,color:#fff
```

### 2.2 Component Overview

| Layer | Component | Technology | Purpose |
|-------|-----------|------------|---------|
| **Frontend** | React App | React 18.3, Vite 5.4 | User interface |
| **Frontend** | UI Components | Tailwind CSS 3.4 | Styling & layout |
| **Frontend** | API Client | Axios 1.7 | Backend communication |
| **Backend** | REST API | FastAPI 0.143 | HTTP endpoints |
| **Backend** | FAQ Engine | Python 3.13 | String similarity matching |
| **Backend** | AI Manager | PyTorch 2.14, PEFT 0.21 | Model loading & inference |
| **Data** | FAQ Storage | JSON file | 15 campus FAQs |
| **Data** | AI Model | DialoGPT-small + LoRA | Fine-tuned language model |
| **Data** | Training Data | Cornell Corpus | 220K conversation pairs |

---

## 3. Frontend Architecture

### 3.1 React Component Hierarchy

```mermaid
graph TD
    A[App.jsx<br/>Root Component] --> B[Sidebar.jsx<br/>Navigation]
    A --> C[Chat.jsx<br/>Main Interface]
    C --> D[Message.jsx<br/>Message Bubble]
    C --> E[MessageInput.jsx<br/>Text Input]
    A --> F[api.js<br/>API Service]
    
    style A fill:#3b82f6,stroke:#1e40af,color:#fff
    style B fill:#60a5fa,stroke:#3b82f6,color:#fff
    style C fill:#60a5fa,stroke:#3b82f6,color:#fff
    style D fill:#93c5fd,stroke:#60a5fa,color:#000
    style E fill:#93c5fd,stroke:#60a5fa,color:#000
    style F fill:#dbeafe,stroke:#93c5fd,color:#000
```

### 3.2 Frontend Features

**Core Components:**
- **App.jsx**: Application shell, state management, server status monitoring
- **Sidebar.jsx**: Branding, new chat button, sample questions, status indicators
- **Chat.jsx**: Message history, loading states, error handling
- **Message.jsx**: User/AI message bubbles, source attribution display
- **MessageInput.jsx**: Auto-growing textarea, send button, keyboard shortcuts

**Key Features:**
- Real-time chat interface with auto-scroll
- Loading animations (three-dot bounce)
- Error messages with user-friendly formatting
- Source attribution (green for FAQ, blue for AI)
- Responsive layout (desktop sidebar, mobile overlay)
- Clear chat functionality with confirmation

**Technology Stack:**
- **Framework**: React 18.3.1 with Hooks (useState, useEffect, useRef)
- **Build Tool**: Vite 5.4.9 (fast HMR, optimized builds)
- **Styling**: Tailwind CSS 3.4.14 (utility-first, custom theme)
- **HTTP Client**: Axios 1.7.2 (promise-based, interceptors)
- **State Management**: React Context (implicit via props)

---

## 4. Backend Architecture

### 4.1 FastAPI Application Structure

```mermaid
graph LR
    A[main.py<br/>FastAPI App] --> B[config.py<br/>Configuration]
    A --> C[schemas.py<br/>Pydantic Models]
    A --> D[chatbot.py<br/>Business Logic]
    D --> E[data.json<br/>FAQ Data]
    D --> F[models/<br/>LoRA Checkpoints]
    
    style A fill:#10b981,stroke:#059669,color:#fff
    style B fill:#34d399,stroke:#10b981,color:#fff
    style C fill:#34d399,stroke:#10b981,color:#fff
    style D fill:#34d399,stroke:#10b981,color:#fff
    style E fill:#6ee7b7,stroke:#34d399,color:#000
    style F fill:#6ee7b7,stroke:#34d399,color:#000
```

### 4.2 API Endpoints

| Endpoint | Method | Purpose | Request | Response |
|----------|--------|---------|---------|----------|
| `/` | GET | Welcome message | None | Project info JSON |
| `/health` | GET | Health check | None | `{status, version}` |
| `/faqs` | GET | List all FAQs | None | Array of FAQ objects |
| `/chat` | POST | Process question | `{question}` | ChatResponse object |

### 4.3 Backend Modules

**main.py** (Entry Point):
- FastAPI application initialization
- CORS middleware configuration
- Route definitions
- Request/response handling

**config.py** (Configuration):
- Application constants (title, version, description)
- File paths (data.json, model checkpoints)
- Feature flags (AI_FALLBACK_ENABLED)
- Generation parameters (temperature, repetition_penalty)
- Model configuration (LoRA paths, base model name)

**schemas.py** (Data Models):
- `ChatRequest`: Incoming question (Pydantic validation)
- `ChatResponse`: Outgoing answer with metadata
- `HealthResponse`: Server status

**chatbot.py** (Core Logic):
- FAQ loading from JSON file
- Text normalization (`_normalize()`)
- Similarity matching (SequenceMatcher)
- AI model lazy loading (`_load_ai_model()`)
- Response generation (`_generate_ai_response()`)
- Main processing (`find_answer()`)

---

## 5. AI Model Architecture

### 5.1 Model Components

```mermaid
graph TD
    A[Student Question] --> B[Tokenizer<br/>GPT-2 BPE]
    B --> C[Base Model<br/>DialoGPT-small<br/>124.4M params]
    C --> D[LoRA Adapters<br/>405K params<br/>0.32% trainable]
    D --> E[Generation Config<br/>Temperature: 0.7<br/>Repetition: 1.8]
    E --> F[Response Text]
    F --> G[Disclaimer<br/>if AI-generated]
    
    style A fill:#dbeafe,stroke:#93c5fd,color:#000
    style B fill:#bfdbfe,stroke:#93c5fd,color:#000
    style C fill:#3b82f6,stroke:#1e40af,color:#fff
    style D fill:#2563eb,stroke:#1d4ed8,color:#fff
    style E fill:#f59e0b,stroke:#d97706,color:#fff
    style F fill:#dbeafe,stroke:#93c5fd,color:#000
    style G fill:#fef3c7,stroke:#fcd34d,color:#000
```

### 5.2 Model Specifications

**Base Model:**
- **Name**: microsoft/DialoGPT-small
- **Architecture**: GPT-2 based (12 layers, 768 hidden dim, 12 attention heads)
- **Parameters**: 124,439,808 (124.4M)
- **Tokenizer**: GPT-2 BPE (50,257 vocab size)
- **Context Length**: 1024 tokens

**LoRA Fine-Tuning:**
- **Technique**: Low-Rank Adaptation (PEFT library)
- **Rank (r)**: 4
- **Alpha**: 8
- **Dropout**: 0.05
- **Target Modules**: `c_attn`, `c_proj` (attention layers)
- **Trainable Parameters**: 405,504 (0.32% of total)

**Training Configuration:**
- **Dataset**: Cornell Movie-Dialogues Corpus
- **Training Examples**: 100 pairs (seed=42)
- **Validation Examples**: 50 pairs (seed=123)
- **Epochs**: 5
- **Learning Rate**: 1e-4
- **Optimizer**: AdamW
- **Hardware**: NVIDIA MX350 (2GB VRAM)
- **Peak Memory**: 633.9 MB

**Generation Parameters:**
- **Max Length**: 100 tokens
- **Temperature**: 0.7
- **Repetition Penalty**: 1.8 (fixes repetition loops)
- **No Repeat N-gram**: 3
- **Top-p Sampling**: 0.9
- **Do Sample**: True

---

## 6. FAQ Retrieval System

### 6.1 Retrieval Algorithm

```mermaid
flowchart TD
    A[User Question] --> B[Text Normalization<br/>lowercase, strip, remove punctuation]
    B --> C{For each FAQ}
    C --> D[Calculate Similarity<br/>SequenceMatcher.ratio]
    D --> E[Track Best Match]
    E --> F{Score >= 0.45?}
    F -->|Yes| G[Return FAQ Answer<br/>source: faq]
    F -->|No| H{AI Enabled?}
    H -->|Yes| I[Generate AI Response<br/>source: ai_generated]
    H -->|No| J[Return Fallback<br/>source: faq]
    
    style A fill:#dbeafe,stroke:#93c5fd,color:#000
    style B fill:#bfdbfe,stroke:#93c5fd,color:#000
    style G fill:#10b981,stroke:#059669,color:#fff
    style I fill:#3b82f6,stroke:#1e40af,color:#fff
    style J fill:#f59e0b,stroke:#d97706,color:#fff
```

### 6.2 Matching Process

**Algorithm**: Python `difflib.SequenceMatcher`
- **Input**: User question (normalized)
- **Process**: Compare against all 15 FAQ questions
- **Metric**: Gestalt pattern matching ratio (0.0 to 1.0)
- **Threshold**: 0.45 (45% similarity required)
- **Output**: Best match with confidence score

**FAQ Database:**
- **Storage**: `data.json` (JSON file)
- **Format**: Array of `{question, answer}` objects
- **Count**: 15 campus-related FAQs
- **Topics**: Library, hostel, placement, Wi-Fi, attendance, etc.

**Normalization Steps:**
1. Convert to lowercase
2. Strip leading/trailing whitespace
3. Remove punctuation (non-word characters)
4. Collapse multiple spaces to single space

---

## 7. Data Flow Architecture

### 7.1 End-to-End Data Flow

```mermaid
sequenceDiagram
    participant U as Student Browser
    participant F as React Frontend
    participant A as FastAPI Backend
    participant C as Chatbot Engine
    participant Q as FAQ Database
    participant M as AI Model
    
    U->>F: Enter question
    F->>F: Validate input
    F->>A: POST /chat {question}
    A->>C: find_answer(question)
    C->>C: Normalize text
    C->>Q: Load FAQ data
    Q-->>C: Return 15 FAQs
    C->>C: Calculate similarities
    
    alt FAQ match found (score >= 0.45)
        C-->>A: FAQ answer + metadata
    else AI enabled
        C->>M: Load model (lazy)
        M-->>C: Model ready
        C->>M: Generate response
        M-->>C: AI response
        C-->>A: AI answer + disclaimer
    else No match, AI disabled
        C-->>A: Fallback message
    end
    
    A-->>F: ChatResponse JSON
    F->>F: Update message list
    F-->>U: Display response
```

### 7.2 Request/Response Flow

**Request Path:**
1. User types question in MessageInput component
2. Chat component calls `api.sendMessage(question)`
3. Axios sends POST request to `/chat` endpoint
4. FastAPI validates request (Pydantic)
5. Calls `chatbot.find_answer(question)`
6. Returns ChatResponse (Pydantic serialization)

**Response Path:**
1. Frontend receives JSON response
2. Parses all 7 fields (question, answer, matched_faq, confidence, source, is_ai_generated, disclaimer)
3. Creates Message object with timestamp
4. Adds to messages state array
5. Message component renders based on source
6. Auto-scrolls to new message

---

## 8. Dataset and Model Storage

### 8.1 Directory Structure

```
datasets/
└── cornell/
    ├── train.jsonl              (175,381 pairs, 80%)
    ├── validation.jsonl         (22,037 pairs, 10%)
    ├── test.jsonl               (22,691 pairs, 10%)
    ├── dataset_stats.json       (Statistics metadata)
    └── README.md                (Dataset documentation)

models/
├── cornell_lora_v3/
│   ├── best_checkpoint/         (Epoch 5, val_loss 4.5166)
│   │   ├── adapter_model.safetensors
│   │   ├── adapter_config.json
│   │   ├── tokenizer files
│   │   └── metadata.json
│   ├── final_model/             (Last epoch model)
│   └── metrics/                 (Training metrics JSON)
└── evaluation_v3/
    ├── comparisons_v3_*.jsonl   (20 example comparisons)
    └── evaluation_summary_*.json(Loss, perplexity metrics)
```

### 8.2 Storage Details

**Dataset Storage:**
- **Format**: JSON Lines (.jsonl)
- **Encoding**: UTF-8
- **Structure**: `{"input": "...", "response": "..."}`
- **Size**: ~50 MB total (uncompressed)

**Model Storage:**
- **Format**: SafeTensors (secure tensor serialization)
- **Checkpoint Size**: 1.6 MB (LoRA adapters only)
- **Full Model**: Not stored (base model cached by Hugging Face)
- **Tokenizer**: JSON files (vocab, merges, config)

---

## 9. Component Interaction

### 9.1 Frontend-Backend Communication

```mermaid
graph LR
    subgraph Frontend
        A[User Action]
        B[React State]
        C[Axios HTTP]
    end
    
    subgraph Middleware
        D[CORS]
        E[Request Validation]
    end
    
    subgraph Backend
        F[Route Handler]
        G[Business Logic]
        H[Response Builder]
    end
    
    A --> B
    B --> C
    C -->|HTTP POST| D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|JSON| C
    C --> B
    B --> A
    
    style A fill:#dbeafe,stroke:#93c5fd,color:#000
    style B fill:#bfdbfe,stroke:#93c5fd,color:#000
    style C fill:#93c5fd,stroke:#60a5fa,color:#fff
    style D fill:#fef3c7,stroke:#fcd34d,color:#000
    style E fill:#fef3c7,stroke:#fcd34d,color:#000
    style F fill:#d1fae5,stroke:#6ee7b7,color:#000
    style G fill:#a7f3d0,stroke:#6ee7b7,color:#000
    style H fill:#6ee7b7,stroke:#34d399,color:#000
```

### 9.2 Cross-Origin Resource Sharing (CORS)

**Configuration:**
- **Allowed Origins**: `http://localhost:5173`, `http://127.0.0.1:5173`
- **Allowed Methods**: All (`*`)
- **Allowed Headers**: All (`*`)
- **Credentials**: Enabled
- **Implementation**: FastAPI CORSMiddleware

**Purpose**: Enable React frontend (port 5173) to communicate with FastAPI backend (port 8000) without browser security restrictions.

---

## 10. Technology Stack Summary

### 10.1 Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.3.1 | UI framework |
| Vite | 5.4.9 | Build tool & dev server |
| Tailwind CSS | 3.4.14 | Utility-first styling |
| Axios | 1.7.2 | HTTP client |
| PostCSS | 8.4.47 | CSS processing |
| Autoprefixer | 10.4.20 | CSS vendor prefixes |

### 10.2 Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.13.1 | Programming language |
| FastAPI | 0.143.2 | Web framework |
| Uvicorn | 0.54.0 | ASGI server |
| Pydantic | 2.14.1 | Data validation |
| PyTorch | 2.14.1 | Deep learning framework |
| Transformers | 5.20.1 | NLP models |
| PEFT | 0.21.2 | Parameter-efficient fine-tuning |
| ConvoKit | 4.1.2 | Dataset preparation |

### 10.3 Development Tools

- **Version Control**: Git
- **Package Management**: npm (frontend), pip (backend)
- **Code Formatting**: Prettier (frontend), Black (backend)
- **API Testing**: FastAPI interactive docs (Swagger UI)

---

## 11. Deployment Architecture

### 11.1 Development Environment

```
Developer Machine
├── Backend Server (localhost:8000)
│   ├── Python 3.13 + Virtual Environment
│   ├── FastAPI with --reload
│   └── GPU: NVIDIA MX350 (optional)
│
└── Frontend Dev Server (localhost:5173)
    ├── Node.js 18+
    ├── Vite HMR
    └── Auto-refresh on code changes
```

### 11.2 Production Considerations

**Frontend:**
- Build with `npm run build` (generates optimized `dist/` folder)
- Serve static files via nginx, Apache, or CDN
- Enable gzip compression (3.76 KB CSS, 72.55 KB JS)

**Backend:**
- Run with Gunicorn + Uvicorn workers
- Set `--workers` based on CPU cores
- Disable `--reload` in production
- Use environment variables for configuration
- Implement logging and monitoring

**Database:**
- Current: JSON file (suitable for 15 FAQs)
- Future: PostgreSQL or MongoDB for scalability

---

## 12. Security Considerations

### 12.1 Input Validation
- Pydantic schema validation on all requests
- Empty/whitespace-only questions rejected
- Maximum input length enforced

### 12.2 CORS Policy
- Restricted to specific origins (localhost in development)
- Configure for production domain in deployment

### 12.3 Error Handling
- Generic error messages to users
- Detailed logs for debugging (not exposed)
- Graceful degradation on model failures

### 12.4 Future Enhancements
- Rate limiting (prevent abuse)
- Authentication/authorization (user accounts)
- Input sanitization (SQL injection, XSS prevention)
- HTTPS in production

---

## 13. Performance Characteristics

### 13.1 Response Times

| Operation | Typical Duration |
|-----------|-----------------|
| FAQ matching | 10-50 ms |
| AI model loading (first time) | 2-5 seconds |
| AI response generation | 500-1500 ms |
| Frontend render | < 100 ms |
| Total (FAQ path) | 50-100 ms |
| Total (AI path) | 500-1500 ms |

### 13.2 Scalability

**Current Capacity:**
- FAQ matching: 1000+ requests/second
- Concurrent users: 10-50 (single backend instance)
- Model memory: 400-600 MB per loaded model

**Bottlenecks:**
- AI model inference (GPU-bound)
- Single-process FastAPI (CPU-bound for FAQ)

**Scaling Strategy:**
- Horizontal: Multiple backend instances with load balancer
- Vertical: Increase GPU memory for model batching
- Caching: Redis for frequently asked questions

---

## 14. Monitoring and Logging

### 14.1 Application Logs
- Request/response logging (FastAPI)
- Error tracking (exceptions, stack traces)
- Performance metrics (response times)

### 14.2 Health Checks
- `/health` endpoint (uptime monitoring)
- Server status indicator in frontend
- Automatic reconnection on failure

### 14.3 Metrics (Future)
- User engagement (questions per session)
- FAQ coverage (matched vs unmatched)
- Response quality (user feedback)
- System performance (CPU, memory, GPU)

---

## 15. Future Architecture Enhancements

### 15.1 Short-Term (Phase 1)
- Campus-specific FAQ expansion (50+ questions)
- User feedback system (thumbs up/down)
- Conversation history (local storage)
- Multi-turn context support

### 15.2 Medium-Term (Phase 2)
- Database migration (PostgreSQL)
- User authentication (JWT tokens)
- Admin dashboard (FAQ management)
- Analytics and usage reports

### 15.3 Long-Term (Phase 3)
- RAG integration (document retrieval)
- Intent classification (route to specialists)
- Multi-language support
- Voice interface integration
- Mobile app (React Native)

---

## Document Information

**Version**: 1.0  
**Last Updated**: November 26, 2026  
**Authors**: CampusAssist AI Development Team  
**Status**: Approved for Implementation

