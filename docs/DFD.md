# Data Flow Diagram (DFD) - CampusAssist AI

**Project:** CampusAssist AI  
**Version:** 0.1.0  
**Date:** November 26, 2026

---

## Table of Contents

1. [Level 0 - Context Diagram](#1-level-0---context-diagram)
2. [Level 1 - System Decomposition](#2-level-1---system-decomposition)
3. [Level 2 - Component Details](#3-level-2---component-details)
4. [Data Flow Descriptions](#4-data-flow-descriptions)
5. [FAQ Retrieval Path](#5-faq-retrieval-path-active)
6. [AI Generation Path](#6-ai-generation-path-infrastructure-ready)

---

## 1. Level 0 - Context Diagram

### 1.1 System Context

The highest-level view showing CampusAssist AI as a single process with external entities.

```mermaid
graph LR
    Student[🎓 Student<br/>External Entity] -->|Question| System[CampusAssist AI<br/>System]
    System -->|Answer + Source| Student
    Admin[👤 Administrator<br/>External Entity] -.->|Manage FAQs| System
    System -.->|System Status| Admin
    
    style Student fill:#dbeafe,stroke:#3b82f6,stroke-width:3px
    style System fill:#3b82f6,stroke:#1e40af,stroke-width:4px,color:#fff
    style Admin fill:#fef3c7,stroke:#f59e0b,stroke-width:2px,stroke-dasharray: 5 5
```

### 1.2 External Entities

| Entity | Role | Interactions |
|--------|------|--------------|
| **Student** | Primary user | Sends questions, receives answers |
| **Administrator** | System manager (future) | Manages FAQ database, monitors usage |

### 1.3 Data Flows (Level 0)

| Flow | Description | Format |
|------|-------------|--------|
| **Question** | Student's campus query | Text string |
| **Answer + Source** | Response with attribution | JSON object |
| **Manage FAQs** | CRUD operations on FAQs (future) | JSON |
| **System Status** | Health, metrics (future) | JSON |

---

## 2. Level 1 - System Decomposition

### 2.1 Major System Components

This diagram shows the three main subsystems and their data flows.

```mermaid
graph TB
    subgraph External
        Student[🎓 Student]
    end
    
    subgraph "CampusAssist AI System"
        Frontend[1.0<br/>React Frontend<br/>User Interface]
        Backend[2.0<br/>FastAPI Backend<br/>Request Handler]
        DataStore[(3.0<br/>Data Storage<br/>FAQs & Model)]
    end
    
    Student -->|1. Enter Question| Frontend
    Frontend -->|2. HTTP POST /chat| Backend
    Backend -->|3. Query FAQs| DataStore
    DataStore -->|4. Return Data| Backend
    Backend -->|5. JSON Response| Frontend
    Frontend -->|6. Display Answer| Student
    
    style Student fill:#dbeafe,stroke:#3b82f6,stroke-width:3px
    style Frontend fill:#60a5fa,stroke:#3b82f6,stroke-width:3px,color:#fff
    style Backend fill:#10b981,stroke:#059669,stroke-width:3px,color:#fff
    style DataStore fill:#8b5cf6,stroke:#6d28d9,stroke-width:3px,color:#fff
```

### 2.2 Process Descriptions (Level 1)

| Process | Name | Description |
|---------|------|-------------|
| **1.0** | React Frontend | User interface for chat interaction |
| **2.0** | FastAPI Backend | API server, business logic, routing |
| **3.0** | Data Storage | FAQ database and AI model files |

### 2.3 Data Stores (Level 1)

| Store | Name | Contents | Format |
|-------|------|----------|--------|
| **D1** | FAQ Database | 15 campus questions/answers | JSON |
| **D2** | AI Model | DialoGPT-small + LoRA adapters | SafeTensors |
| **D3** | Training Dataset | Cornell Movie Dialogues | JSONL |

---

## 3. Level 2 - Component Details

### 3.1 Frontend Detailed Flow

```mermaid
graph TD
    Student[Student Browser] -->|Type Question| Input[1.1<br/>MessageInput<br/>Component]
    Input -->|Validate & Submit| Chat[1.2<br/>Chat<br/>Component]
    Chat -->|API Call| Service[1.3<br/>API Service<br/>axios]
    Service -->|HTTP POST| Backend[FastAPI Backend]
    Backend -->|JSON Response| Service
    Service -->|Parse Data| Chat
    Chat -->|Add to Messages| State[1.4<br/>React State<br/>useState]
    State -->|Render| Message[1.5<br/>Message<br/>Component]
    Message -->|Display| Student
    
    style Student fill:#dbeafe,stroke:#93c5fd
    style Input fill:#bfdbfe,stroke:#93c5fd
    style Chat fill:#93c5fd,stroke:#60a5fa,color:#fff
    style Service fill:#60a5fa,stroke:#3b82f6,color:#fff
    style Backend fill:#10b981,stroke:#059669,color:#fff
    style State fill:#fef3c7,stroke:#fcd34d
    style Message fill:#bfdbfe,stroke:#93c5fd
```

### 3.2 Backend Detailed Flow

```mermaid
graph TD
    Request[HTTP Request] -->|CORS Check| Middleware[2.1<br/>CORS<br/>Middleware]
    Middleware -->|Validate| Schema[2.2<br/>Pydantic<br/>Validation]
    Schema -->|ChatRequest| Route[2.3<br/>POST /chat<br/>Endpoint]
    Route -->|Call| Chatbot[2.4<br/>Chatbot Logic<br/>find_answer]
    
    Chatbot -->|Normalize| Text[2.4.1<br/>Text<br/>Normalization]
    Text -->|Compare| Matching[2.4.2<br/>Similarity<br/>Matching]
    Matching -->|Load FAQs| FAQ_DB[(D1<br/>FAQ<br/>Database)]
    
    Matching -->|Score >= 0.45?| Decision{Match?}
    Decision -->|Yes| FAQPath[2.4.3<br/>Return FAQ<br/>Answer]
    Decision -->|No| AICheck{AI<br/>Enabled?}
    
    AICheck -->|Yes| AIPath[2.4.4<br/>Generate AI<br/>Response]
    AIPath -->|Load Model| Model[(D2<br/>AI Model)]
    
    AICheck -->|No| FallbackPath[2.4.5<br/>Return<br/>Fallback]
    
    FAQPath --> Response[2.5<br/>Build<br/>ChatResponse]
    AIPath --> Response
    FallbackPath --> Response
    
    Response -->|Serialize| JSON[2.6<br/>JSON<br/>Output]
    JSON -->|Return| Client[HTTP Response]
    
    style Request fill:#dbeafe,stroke:#93c5fd
    style Middleware fill:#fef3c7,stroke:#fcd34d
    style Schema fill:#fef3c7,stroke:#fcd34d
    style Route fill:#a7f3d0,stroke:#6ee7b7
    style Chatbot fill:#6ee7b7,stroke:#34d399,color:#fff
    style Decision fill:#fecaca,stroke:#f87171
    style AICheck fill:#fecaca,stroke:#f87171
    style FAQPath fill:#86efac,stroke:#4ade80,color:#000
    style AIPath fill:#93c5fd,stroke:#60a5fa,color:#fff
    style FallbackPath fill:#fcd34d,stroke:#f59e0b,color:#000
    style FAQ_DB fill:#8b5cf6,stroke:#6d28d9,color:#fff
    style Model fill:#8b5cf6,stroke:#6d28d9,color:#fff
```

---

## 4. Data Flow Descriptions

### 4.1 Frontend Data Flows

| Flow ID | Source | Destination | Data | Description |
|---------|--------|-------------|------|-------------|
| **F1** | Student | MessageInput | Text String | User types question |
| **F2** | MessageInput | Chat | Text String | Validated question |
| **F3** | Chat | API Service | `{question}` | HTTP request payload |
| **F4** | API Service | Backend | JSON POST | Axios HTTP call |
| **F5** | Backend | API Service | ChatResponse | JSON response |
| **F6** | API Service | Chat | Parsed Object | JavaScript object |
| **F7** | Chat | State | Message Object | Add to messages array |
| **F8** | State | Message | Message Object | Render props |
| **F9** | Message | Student | Rendered HTML | Displayed answer |

### 4.2 Backend Data Flows

| Flow ID | Source | Destination | Data | Description |
|---------|--------|-------------|------|-------------|
| **B1** | Frontend | CORS | HTTP Headers | Origin check |
| **B2** | CORS | Pydantic | Request Body | Validation |
| **B3** | Pydantic | Route Handler | ChatRequest | Validated object |
| **B4** | Route | Chatbot | String | User question |
| **B5** | Chatbot | FAQ DB | Query | Load all FAQs |
| **B6** | FAQ DB | Chatbot | List[Dict] | 15 FAQ objects |
| **B7** | Chatbot | Model | String | Generate request |
| **B8** | Model | Chatbot | String | AI response |
| **B9** | Chatbot | Route | 6-Tuple | Answer + metadata |
| **B10** | Route | Frontend | ChatResponse | JSON response |

### 4.3 Data Store Access Patterns

| Store | Access Type | Frequency | Process |
|-------|-------------|-----------|---------|
| **D1 (FAQ DB)** | Read | Every request | Chatbot (2.4) |
| **D2 (AI Model)** | Read (Lazy) | First AI request only | Chatbot (2.4.4) |
| **D3 (Training Data)** | Read | Offline only | Training scripts |

---

## 5. FAQ Retrieval Path (ACTIVE)

### 5.1 FAQ Path Sequence Diagram

This is the **primary active path** in the current implementation.

```mermaid
sequenceDiagram
    participant S as Student
    participant F as Frontend<br/>(React)
    participant A as API Service<br/>(Axios)
    participant B as Backend<br/>(FastAPI)
    participant C as Chatbot<br/>(chatbot.py)
    participant D as FAQ DB<br/>(data.json)
    
    S->>F: 1. Type question:<br/>"What are the library timings?"
    F->>F: 2. Validate input<br/>(non-empty check)
    F->>A: 3. sendMessage(question)
    A->>B: 4. POST /chat<br/>{question: "..."}
    
    B->>B: 5. Pydantic validation<br/>(ChatRequest)
    B->>C: 6. find_answer(question)
    
    C->>C: 7. Normalize:<br/>"what are the library timings"
    C->>D: 8. Load FAQ data
    D-->>C: 9. Return 15 FAQs
    
    loop For each FAQ
        C->>C: 10. Calculate similarity<br/>SequenceMatcher.ratio()
    end
    
    C->>C: 11. Best score: 1.0<br/>Matched FAQ found!
    
    C-->>B: 12. Return tuple:<br/>(answer, matched_faq, 1.0,<br/>"faq", False, None)
    B->>B: 13. Build ChatResponse
    B-->>A: 14. JSON response
    A-->>F: 15. {success: true, data: {...}}
    F->>F: 16. Add to messages
    F->>S: 17. Display answer bubble
    
    Note over S,D: ✅ Total time: 50-100ms
```

### 5.2 FAQ Path Data Transformations

| Step | Input | Transformation | Output |
|------|-------|----------------|--------|
| **1** | "What are the library timings?" | None | Raw question |
| **2** | Raw question | `.strip()` | "What are the library timings?" |
| **3** | Validated question | Axios POST | `{question: "..."}` |
| **4** | JSON body | FastAPI parse | ChatRequest object |
| **5** | ChatRequest | `.question` | "What are the library timings?" |
| **6** | String | `_normalize()` | "what are the library timings" |
| **7** | Normalized | File read | 15 FAQ objects |
| **8** | 15 FAQs | Loop + SequenceMatcher | Best match (score 1.0) |
| **9** | Best FAQ | Extract fields | (answer, question, 1.0, ...) |
| **10** | 6-tuple | ChatResponse() | Pydantic object |
| **11** | Pydantic | `.model_dump()` | JSON dict |
| **12** | JSON | HTTP response | Response body |
| **13** | Response | Axios parse | JavaScript object |
| **14** | Object | Add timestamp | Message object |
| **15** | Message | React render | HTML DOM |

---

## 6. AI Generation Path (INFRASTRUCTURE READY)

### 6.1 AI Path Sequence Diagram

This path is **implemented but disabled** (`AI_FALLBACK_ENABLED = False`).

```mermaid
sequenceDiagram
    participant S as Student
    participant F as Frontend
    participant B as Backend
    participant C as Chatbot
    participant D as FAQ DB
    participant M as AI Model<br/>(DialoGPT + LoRA)
    
    S->>F: 1. Question (out-of-scope)
    F->>B: 2. POST /chat
    B->>C: 3. find_answer(question)
    
    C->>C: 4. Normalize question
    C->>D: 5. Load FAQ data
    D-->>C: 6. Return 15 FAQs
    
    loop For each FAQ
        C->>C: 7. Calculate similarity
    end
    
    C->>C: 8. Best score: 0.35<br/>(Below 0.45 threshold)
    
    alt AI_FALLBACK_ENABLED = True
        C->>C: 9. Check if model loaded
        
        alt Model not loaded
            C->>M: 10. _load_ai_model()
            Note over M: Load base DialoGPT<br/>Load LoRA adapters<br/>Set to eval mode
            M-->>C: 11. Model ready<br/>(2-5 seconds first time)
        end
        
        C->>M: 12. _generate_ai_response()<br/>Tokenize input
        M->>M: 13. Forward pass<br/>Apply LoRA<br/>Generate tokens
        M-->>C: 14. Generated text
        
        C->>C: 15. Post-process:<br/>Remove input prompt<br/>Strip whitespace
        
        C-->>B: 16. Return tuple:<br/>(ai_answer, None, 0.35,<br/>"ai_generated", True,<br/>AI_DISCLAIMER)
    else AI_FALLBACK_ENABLED = False
        C-->>B: 16. Return tuple:<br/>(FALLBACK_ANSWER, None, 0.35,<br/>"faq", False, None)
    end
    
    B->>B: 17. Build ChatResponse
    B-->>F: 18. JSON response
    F->>S: 19. Display with disclaimer
    
    Note over S,M: ⚠️ Currently disabled<br/>Total time: 500-1500ms (if enabled)
```

### 6.2 AI Path Conditional Logic

```mermaid
flowchart TD
    Start[Question Received] --> Normalize[Normalize Text]
    Normalize --> Match[FAQ Matching]
    Match --> Check{Score >= 0.45?}
    
    Check -->|Yes| ReturnFAQ[✅ Return FAQ Answer<br/>source: faq]
    Check -->|No| CheckAI{AI_FALLBACK_ENABLED?}
    
    CheckAI -->|False| ReturnFallback[⚠️ Return Fallback Message<br/>source: faq<br/>Currently Active]
    CheckAI -->|True| LoadModel{Model Loaded?}
    
    LoadModel -->|No| Load[Load DialoGPT + LoRA<br/>2-5 seconds]
    LoadModel -->|Yes| Generate[Generate Response]
    Load --> Generate
    
    Generate --> Success{Success?}
    Success -->|Yes| ReturnAI[🤖 Return AI Answer<br/>source: ai_generated<br/>+ disclaimer<br/>Infrastructure Ready]
    Success -->|No| ReturnFallback
    
    ReturnFAQ --> End[Send to Frontend]
    ReturnFallback --> End
    ReturnAI --> End
    
    style Start fill:#dbeafe,stroke:#93c5fd
    style ReturnFAQ fill:#86efac,stroke:#4ade80,stroke-width:3px
    style ReturnFallback fill:#fcd34d,stroke:#f59e0b,stroke-width:3px
    style ReturnAI fill:#93c5fd,stroke:#3b82f6,stroke-width:2px,stroke-dasharray: 5 5
    style End fill:#dbeafe,stroke:#93c5fd
    style CheckAI fill:#fecaca,stroke:#f87171
    style Success fill:#fecaca,stroke:#f87171
```

### 6.3 AI Path Data Flow (When Enabled)

| Step | Component | Input | Output | Time |
|------|-----------|-------|--------|------|
| **1** | Chatbot | User question | Normalized text | <1ms |
| **2** | Chatbot | Normalized text | FAQ scores | 10ms |
| **3** | Chatbot | Best score (0.35) | Decision: Use AI | <1ms |
| **4** | Model Loader | LORA_CHECKPOINT_PATH | Model in memory | 2-5s (first time) |
| **5** | Tokenizer | Question string | Token IDs | 10ms |
| **6** | Model | Token IDs | Generated IDs | 500-1000ms |
| **7** | Tokenizer | Generated IDs | Response text | 10ms |
| **8** | Chatbot | Response text | Cleaned response | <1ms |
| **9** | Backend | Response + metadata | ChatResponse | <1ms |
| **10** | Frontend | ChatResponse JSON | Displayed message | 50ms |

---

## 7. Data Flow Comparison

### 7.1 Active vs Infrastructure-Ready Paths

| Aspect | FAQ Path (Active) | AI Path (Infrastructure Ready) |
|--------|-------------------|--------------------------------|
| **Status** | ✅ Fully Active | 🔧 Disabled (flag = False) |
| **Trigger** | Score >= 0.45 | Score < 0.45 AND flag enabled |
| **Response Time** | 50-100ms | 500-1500ms |
| **Memory** | <10 MB | 400-600 MB (model loaded) |
| **Accuracy** | 100% (exact FAQ match) | Variable (AI-generated) |
| **Source** | "faq" | "ai_generated" |
| **Disclaimer** | None | ⚠️ Warning message |
| **Fallback** | Generic message | FAQ fallback if error |

### 7.2 Decision Flow Summary

```mermaid
graph TD
    Q[Student Question] --> N[Normalize Text]
    N --> M[Match with 15 FAQs]
    M --> D{Best Score}
    
    D -->|>= 0.45| F1[✅ FAQ Answer<br/>Active Path<br/>~70ms response]
    D -->|< 0.45| A{AI Flag}
    
    A -->|Enabled| A1[🤖 AI Generation<br/>Infrastructure Ready<br/>~800ms response<br/>+ disclaimer]
    A -->|Disabled| F2[⚠️ Fallback Message<br/>Active Default<br/>~50ms response]
    
    F1 --> R[Response to Frontend]
    A1 --> R
    F2 --> R
    
    style Q fill:#dbeafe,stroke:#93c5fd
    style F1 fill:#86efac,stroke:#22c55e,stroke-width:4px,color:#000
    style A1 fill:#93c5fd,stroke:#3b82f6,stroke-width:2px,stroke-dasharray: 5 5
    style F2 fill:#fcd34d,stroke:#f59e0b,stroke-width:4px,color:#000
    style R fill:#dbeafe,stroke:#93c5fd
    style D fill:#fecaca,stroke:#f87171
    style A fill:#fecaca,stroke:#f87171
```

---

## 8. Data Storage Architecture

### 8.1 Storage Components

```mermaid
graph TB
    subgraph "Data Layer"
        subgraph "FAQ System"
            FAQ[data.json<br/>15 FAQs<br/>1-2 KB]
        end
        
        subgraph "AI Model System"
            Base[DialoGPT-small<br/>Base Model<br/>~500 MB<br/>Hugging Face Cache]
            LoRA[LoRA Adapters<br/>V3 Checkpoint<br/>1.6 MB<br/>models/cornell_lora_v3/]
            Tokenizer[Tokenizer Files<br/>vocab.json, merges.txt<br/>~1 MB]
        end
        
        subgraph "Training Data"
            Train[train.jsonl<br/>175K pairs<br/>~40 MB]
            Val[validation.jsonl<br/>22K pairs<br/>~5 MB]
            Test[test.jsonl<br/>22K pairs<br/>~5 MB]
        end
    end
    
    Chatbot[Chatbot Logic] -->|Load on startup| FAQ
    Chatbot -->|Lazy load| LoRA
    Chatbot -->|Lazy load| Base
    Chatbot -->|Lazy load| Tokenizer
    
    Training[Training Scripts] -->|Read during training| Train
    Training -->|Read during training| Val
    Evaluation[Evaluation Scripts] -->|Read for metrics| Test
    
    style FAQ fill:#86efac,stroke:#22c55e,stroke-width:3px
    style Base fill:#93c5fd,stroke:#3b82f6,stroke-width:2px,stroke-dasharray: 5 5
    style LoRA fill:#3b82f6,stroke:#1e40af,stroke-width:3px,color:#fff
    style Tokenizer fill:#60a5fa,stroke:#3b82f6
    style Train fill:#c084fc,stroke:#9333ea
    style Val fill:#c084fc,stroke:#9333ea
    style Test fill:#c084fc,stroke:#9333ea
```

### 8.2 Data Access Patterns

| Data Store | Load Time | Frequency | Cache Strategy |
|------------|-----------|-----------|----------------|
| **data.json** | Startup (once) | Constant | In-memory Python list |
| **LoRA adapters** | On first AI request | Once per session | Global variable |
| **Base model** | On first AI request | Once per session | Hugging Face cache + RAM |
| **Tokenizer** | On first AI request | Once per session | Global variable |
| **Training data** | Offline only | Never at runtime | Not loaded |

---

## 9. Error Data Flow

### 9.1 Error Propagation

```mermaid
sequenceDiagram
    participant F as Frontend
    participant B as Backend
    participant C as Chatbot
    participant M as Model
    
    F->>B: POST /chat
    
    alt Validation Error
        B->>B: Pydantic validation fails
        B-->>F: 422 Unprocessable Entity
        Note over F: Display error message<br/>in red bubble
    end
    
    alt Backend Error
        B->>C: find_answer()
        C->>C: FAQ matching...
        C->>M: AI generation attempt
        M--xC: Model loading fails
        Note over C: Catch exception<br/>Log error
        C-->>B: Return fallback tuple
        B-->>F: 200 OK (fallback answer)
        Note over F: Display fallback message<br/>No error styling
    end
    
    alt Network Error
        F-xB: Connection refused
        Note over F: Catch Axios error<br/>Display error message<br/>Show "Server offline"
    end
```

### 9.2 Error Handling Summary

| Error Type | Detection | Handling | User Experience |
|------------|-----------|----------|-----------------|
| **Empty question** | Pydantic | 422 response | Red error message |
| **Network failure** | Axios | Catch in api.js | "Server offline" indicator |
| **Model load fail** | Try-catch | Fallback message | Generic fallback text |
| **Generation fail** | Try-catch | Fallback message | Generic fallback text |
| **Backend crash** | Uvicorn | 500 response | Generic error message |

---

## Document Information

**Version**: 1.0  
**Last Updated**: November 26, 2026  
**Authors**: CampusAssist AI Development Team  
**Status**: Approved for Implementation

**Legend:**
- ✅ Active and working
- 🔧 Infrastructure ready, currently disabled
- ⚠️ Future enhancement

