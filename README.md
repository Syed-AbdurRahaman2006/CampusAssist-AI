# CampusAssist AI - Intelligent Conversational Campus Helpdesk

An AI-powered conversational chatbot designed to assist students with campus-related queries. The system features secure JWT authentication, three intelligent AI modes (Retrieval, Generative, Compare Both), conversation history persistence, and a modern React frontend with YouTube demo integration.

![Project Status](https://img.shields.io/badge/status-active-success.svg)
![Python](https://img.shields.io/badge/python-3.13-blue.svg)
![React](https://img.shields.io/badge/react-18.3-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.143-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green.svg)

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [AI Modes](#ai-modes)
- [Authentication](#authentication)
- [Screenshots](#screenshots)
- [Future Enhancements](#future-enhancements)
- [License](#license)

## ✨ Features

### Core Functionality
- **🔐 Secure Authentication**: JWT-based user registration and login with bcrypt password hashing
- **💬 Three AI Modes**:
  - **Retrieval AI**: Fast FAQ matching with hybrid similarity scoring (100+ entries)
  - **Generative AI**: DialoGPT-small + LoRA fine-tuned on 250 SMU FAQs
  - **Compare Both**: Side-by-side comparison of retrieval and generative responses
- **📚 Conversation History**: MongoDB-persisted chat history per user
- **🎥 Video Demo**: YouTube embed modal for project demonstration
- **🎨 Premium Landing Page**: Professional light-theme design with animations

### Technical Features
- **Real-time API Communication**: FastAPI backend with CORS support
- **Responsive UI**: Mobile-first design with Tailwind CSS
- **Source Attribution**: Clear indication of response source (FAQ vs AI)
- **Error Handling**: Comprehensive validation and user feedback
- **Database Persistence**: MongoDB Atlas integration for users and conversations

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.143+
- **Language**: Python 3.13.1
- **Database**: MongoDB Atlas (Motor async driver)
- **Authentication**: JWT (python-jose), bcrypt (passlib)
- **ML Framework**: PyTorch 2.14.1+
- **Model**: microsoft/DialoGPT-small + LoRA (PEFT 0.21.2)
- **Transformers**: Hugging Face Transformers 5.20.1

### Frontend
- **Framework**: React 18.3.1
- **Build Tool**: Vite 5.4.9
- **Styling**: Tailwind CSS 3.4.14
- **HTTP Client**: Axios 1.7.2
- **Routing**: React Router DOM 6+

### Dataset & Models
- **Training**: Saint Mary's University (SMU) FAQ dataset (250 Q&A pairs)
- **FAQ Database**: 100+ campus-related questions
- **Model Checkpoint**: LoRA adapters at `models/smu_faq_lora/best_checkpoint/`

## 🏗️ Architecture

```
┌──────────────┐      HTTP/REST      ┌──────────────┐
│   React      │ ◄─────────────────► │   FastAPI    │
│   Frontend   │   (Port 5173)       │   Backend    │
│   (Vite)     │                      │  (Port 8001) │
└──────────────┘                      └──────┬───────┘
                                             │
                      ┌──────────────────────┼──────────────────────┐
                      ▼                      ▼                      ▼
              ┌───────────────┐    ┌──────────────┐      ┌──────────────┐
              │  MongoDB      │    │  Retrieval   │      │  Generative  │
              │  Atlas        │    │  Pipeline    │      │  Pipeline    │
              │  (Users +     │    │  (Hybrid     │      │  (DialoGPT   │
              │   Convos)     │    │   Matching)  │      │   + LoRA)    │
              └───────────────┘    └──────────────┘      └──────────────┘
```

## 📦 Installation

### Prerequisites

- Python 3.11+ (tested on 3.13.1)
- Node.js 18+ and npm
- Git
- MongoDB Atlas account (free tier available)
- CUDA-capable GPU (optional, recommended for inference speed)

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Syed-AbdurRahaman2006/CampusAssist-AI.git
   cd CampusAssist-AI
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   
   Update `.env` with your credentials:
   ```env
   # MongoDB Configuration
   MONGODB_URI=mongodb+srv://YOUR_USERNAME:YOUR_PASSWORD@YOUR_CLUSTER.mongodb.net/campusassist_db?retryWrites=true&w=majority
   MONGODB_DATABASE=campusassist_db

   # JWT Configuration
   JWT_SECRET_KEY=your-secret-key-here
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```
   
   **Generate a secure JWT secret:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

5. **Verify installation**
   ```bash
   python -c "import fastapi, motor, transformers, peft; print('✅ Backend dependencies OK')"
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure API endpoint (optional)**
   
   The frontend defaults to `http://localhost:8001`. To change:
   ```bash
   # Create .env file in frontend/
   echo "VITE_API_URL=http://your-backend-url:port" > .env
   ```

## 🚀 Running the Application

### Development Mode

**Terminal 1 - Backend:**
```bash
# From project root
.venv\Scripts\activate  # Windows
# or source .venv/bin/activate  # Linux/Mac

python main.py
# Backend will run on http://127.0.0.1:8001
```

**Terminal 2 - Frontend:**
```bash
# From project root
cd frontend
npm run dev
# Frontend will run on http://localhost:5173
```

**Access the application:**
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/health

### Production Build

**Build frontend:**
```bash
cd frontend
npm run build
# Production files will be in frontend/dist/
```

**Run backend:**
```bash
# From project root
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

## 📁 Project Structure

```
CampusAssistAI/
├── backend (root directory)
│   ├── main.py                      # FastAPI application entry point
│   ├── config.py                    # Configuration and constants
│   ├── schemas.py                   # Pydantic models for API
│   ├── database.py                  # MongoDB connection and utilities
│   ├── auth.py                      # JWT and password utilities
│   ├── chatbot_pipelines.py         # AI pipelines (retrieval/generative/compare)
│   ├── data.json                    # FAQ dataset (100+ entries)
│   ├── requirements.txt             # Python dependencies
│   ├── .env.example                 # Environment template
│   └── .gitignore                   # Git exclusions
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── VideoModal.jsx       # YouTube demo modal
│   │   │   └── [other components]
│   │   ├── pages/
│   │   │   ├── Landing.jsx          # Landing page
│   │   │   ├── Login.jsx            # Login/Register
│   │   │   └── Dashboard.jsx        # Chat dashboard
│   │   ├── services/
│   │   │   └── api.js               # Backend API client
│   │   ├── App.jsx                  # Root component with routing
│   │   ├── main.jsx                 # React entry point
│   │   └── index.css                # Global styles + Tailwind
│   ├── package.json                 # Node dependencies
│   ├── vite.config.js               # Vite configuration
│   └── tailwind.config.js           # Tailwind CSS config
│
├── models/
│   └── smu_faq_lora/
│       └── best_checkpoint/         # LoRA adapter files
│           ├── adapter_model.safetensors
│           ├── adapter_config.json
│           └── [tokenizer files]
│
├── datasets/
│   ├── smu_faq/                     # SMU FAQ dataset
│   │   ├── processed/
│   │   │   ├── train.json           # 200 training pairs
│   │   │   └── val.json             # 50 validation pairs
│   │   └── raw/
│   └── [other datasets]
│
├── README.md                        # This file
└── DEMO_SCRIPT.md                   # Video demo script

```

## 📡 API Documentation

### Authentication Endpoints

#### Register
```http
POST /auth/register
Content-Type: application/json
```
**Request:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```
**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json
```
**Request:**
```json
{
  "email": "john@example.com",
  "password": "securepassword123"
}
```
**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": { ... }
}
```

### Chat Endpoints

All chat endpoints require authentication (Bearer token in Authorization header).

#### Retrieval AI
```http
POST /chat/retrieval
Authorization: Bearer <token>
Content-Type: application/json
```
**Request:**
```json
{
  "question": "What are the library timings?"
}
```
**Response:**
```json
{
  "question": "What are the library timings?",
  "answer": "The library is open Monday-Friday 9 AM - 9 PM...",
  "matched_faq": "What are the library timings?",
  "confidence": 0.95,
  "source": "faq"
}
```

#### Generative AI
```http
POST /chat/generative
Authorization: Bearer <token>
Content-Type: application/json
```
**Request:**
```json
{
  "question": "Tell me about scholarship opportunities"
}
```
**Response:**
```json
{
  "question": "Tell me about scholarship opportunities",
  "answer": "There are several scholarship programs available...",
  "source": "ai_generated",
  "disclaimer": "This is an experimental response from a model fine-tuned..."
}
```

#### Compare Both
```http
POST /chat/compare
Authorization: Bearer <token>
Content-Type: application/json
```
**Response:**
```json
{
  "question": "...",
  "retrieval_response": { ... },
  "generative_response": { ... }
}
```

### Conversation History
```http
GET /conversations
Authorization: Bearer <token>
```
**Response:**
```json
[
  {
    "id": "...",
    "user_id": "...",
    "messages": [...],
    "created_at": "2024-01-01T12:00:00Z",
    "updated_at": "2024-01-01T12:05:00Z"
  }
]
```

## 🤖 AI Modes

### 1. Retrieval AI
- **Method**: Hybrid matching (45% sequence similarity + 55% keyword overlap)
- **Features**: Synonym expansion, keyword normalization
- **Threshold**: 0.40 (40% match required)
- **Use Case**: Precise answers to common, well-defined questions
- **Response Time**: ~50ms

### 2. Generative AI
- **Model**: microsoft/DialoGPT-small (124M parameters)
- **Fine-tuning**: LoRA (rank 4, alpha 8)
- **Training Data**: 250 SMU FAQ pairs (200 train + 50 val)
- **Generation**: max 30 tokens, temperature 0.7, repetition penalty 1.8
- **Use Case**: Natural conversational responses, nuanced queries
- **Response Time**: ~1.5s (GPU), ~3s (CPU)

### 3. Compare Both
- **Runs**: Both pipelines independently
- **Display**: Side-by-side responses
- **Use Case**: User choice between precise FAQ and conversational AI
- **Response Time**: ~1.5-3s (parallel execution)

## 🔐 Authentication

- **Method**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **Token Expiry**: 30 minutes (configurable)
- **Storage**: MongoDB Atlas (users collection)
- **Security**: Passwords never stored in plaintext, tokens signed with secret key

## 🖼️ Screenshots

### Landing Page
![Landing Page](docs/screenshots/landing.png)
*Premium light-theme landing page with hero section and feature showcase*

### Login/Register
![Authentication](docs/screenshots/login.png)
*Secure JWT-based authentication with responsive design*

### Chat Dashboard
![Chat Dashboard](docs/screenshots/dashboard.png)
*Three AI modes: Retrieval, Generative, and Compare Both*

### Conversation History
![History](docs/screenshots/history.png)
*MongoDB-persisted conversation history per user*

### Video Demo Modal
![Video Demo](docs/screenshots/video_modal.png)
*YouTube embed modal for project demonstration*

## 🔮 Future Enhancements

### Phase 1: Advanced AI
- [ ] RAG (Retrieval-Augmented Generation) with vector database
- [ ] Multi-turn conversation context
- [ ] Intent classification
- [ ] Sentiment analysis

### Phase 2: Features
- [ ] Admin dashboard for FAQ management
- [ ] Real-time chat with WebSockets
- [ ] File upload support (PDFs, documents)
- [ ] Multi-language support (i18n)
- [ ] Voice interface integration

### Phase 3: Analytics
- [ ] Usage statistics and dashboards
- [ ] Response quality ratings
- [ ] A/B testing for AI modes
- [ ] User feedback loop

### Phase 4: Deployment
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Cloud deployment (AWS/GCP/Azure)
- [ ] Load balancing and scaling

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Syed AbdurRahaman** - [GitHub](https://github.com/Syed-AbdurRahaman2006)

## 🙏 Acknowledgments

- Saint Mary's University for the FAQ dataset
- Hugging Face for Transformers and PEFT libraries
- Microsoft for DialoGPT-small base model
- FastAPI, React, and MongoDB communities

## 📞 Support

For questions or support:
- Open an issue on [GitHub](https://github.com/Syed-AbdurRahaman2006/CampusAssist-AI/issues)
- Contact: [your.email@example.com]

---

**Built with ❤️ to make campus life easier**

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Model Training](#model-training)
- [Evaluation Results](#evaluation-results)
- [Screenshots](#screenshots)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **FAQ Retrieval System**: Fast, accurate responses using string similarity matching
- **Fine-tuned AI Model**: DialoGPT-small fine-tuned using LoRA on Cornell Movie Dialogues
- **Modern Chat Interface**: Responsive React UI with Tailwind CSS
- **Source Attribution**: Clear indication whether response is from FAQ or AI model
- **Real-time Communication**: Fast API integration with error handling
- **Mobile Responsive**: Works seamlessly on desktop and mobile devices
- **Professional UI/UX**: Clean, intuitive design with loading states and animations

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.143.2
- **Language**: Python 3.13.1
- **ML Framework**: PyTorch 2.14.1
- **Model**: microsoft/DialoGPT-small (124.4M parameters)
- **Fine-tuning**: PEFT (LoRA) 0.21.2
- **Transformers**: Hugging Face Transformers 5.20.1

### Frontend
- **Framework**: React 18.3.1
- **Build Tool**: Vite 5.4.9
- **Styling**: Tailwind CSS 3.4.14
- **HTTP Client**: Axios 1.7.2

### Dataset
- **Training**: Cornell Movie-Dialogues Corpus (175,381 pairs)
- **Validation**: 22,037 pairs
- **Test**: 22,691 pairs

## 🏗️ Architecture

```
┌──────────────┐      HTTP/REST      ┌──────────────┐
│   React      │ ◄─────────────────► │   FastAPI    │
│   Frontend   │      (Port 5173)    │   Backend    │
│              │                      │   (Port 8000)│
└──────────────┘                      └──────┬───────┘
                                             │
                                             ▼
                                    ┌────────────────┐
                                    │  FAQ Retrieval │
                                    │   (15 FAQs)    │
                                    └────────────────┘
                                             │
                                             ▼
                                    ┌────────────────┐
                                    │  AI Model      │
                                    │  (DialoGPT-    │
                                    │   small+LoRA)  │
                                    └────────────────┘
```

## 📦 Installation

### Prerequisites

- Python 3.11+ (tested on 3.13.1)
- Node.js 18+ and npm
- Git
- MongoDB Atlas account (free tier available)
- CUDA-capable GPU (optional, for training/inference)

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CampusAssistAI
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Configure environment variables**
   
   Update `.env` file with your MongoDB credentials:
   ```env
   MONGODB_URI=mongodb+srv://YOUR_USERNAME:YOUR_PASSWORD@YOUR_CLUSTER.mongodb.net/campusassist_db
   JWT_SECRET_KEY=your-secret-key-here
   JWT_ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```
   
   Generate a secure JWT secret:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

4. **Verify installation**
   ```bash
   python -c "import fastapi, torch, transformers; print('Backend dependencies OK')"
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Create environment file (optional)**
   ```bash
   cp .env.example .env
   # Edit .env if backend is not on localhost:8000
   ```

## 🚀 Running the Application

### Method 1: Run Both Servers Separately

**Terminal 1 - Backend:**
```bash
# From project root
.venv\Scripts\activate
python -m uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
# From project root
cd frontend
npm run dev
```

Access the application:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Method 2: Production Build

**Build frontend:**
```bash
cd frontend
npm run build
```

**Serve with backend:**
```bash
# From project root
python -m uvicorn main:app --host 0.0.0.0 --port 8000
# Then serve frontend/dist with any static file server
```

## 📁 Project Structure

```
CampusAssistAI/
├── backend (root directory)
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── schemas.py              # Pydantic models
│   ├── chatbot.py              # FAQ retrieval & AI model logic
│   ├── data.json               # FAQ dataset (15 questions)
│   └── requirements.txt        # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Chat.jsx        # Main chat component
│   │   │   ├── Message.jsx     # Individual message bubble
│   │   │   ├── MessageInput.jsx# Input field with send button
│   │   │   └── Sidebar.jsx     # Sidebar with branding
│   │   ├── services/
│   │   │   └── api.js          # Backend API client
│   │   ├── App.jsx             # Root component
│   │   ├── main.jsx            # React entry point
│   │   └── index.css           # Global styles
│   ├── package.json            # Node dependencies
│   └── vite.config.js          # Vite configuration
│
├── datasets/
│   └── cornell/
│       ├── train.jsonl         # 175K training pairs
│       ├── validation.jsonl    # 22K validation pairs
│       ├── test.jsonl          # 22K test pairs
│       └── dataset_stats.json  # Dataset statistics
│
├── models/
│   └── cornell_lora_v3/
│       ├── best_checkpoint/    # Best model (epoch 5)
│       ├── final_model/        # Final trained model
│       └── metrics/            # Training metrics
│
├── scripts/
│   └── prepare_dataset.py      # Dataset preparation script
│
├── train_lora_v3.py            # LoRA training script (100 examples, 5 epochs)
├── evaluate_lora_v3.py         # Model evaluation script
└── STEP3_FINAL_REPORT.md       # Detailed training report
```

## 📡 API Documentation

### Endpoints

#### 1. Health Check
```http
GET /health
```
**Response:**
```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

#### 2. Get FAQs
```http
GET /faqs
```
**Response:**
```json
[
  {
    "question": "What are the library timings?",
    "answer": "The campus library is generally open from 8 AM to 8 PM on weekdays..."
  },
  ...
]
```

#### 3. Chat
```http
POST /chat
Content-Type: application/json
```
**Request:**
```json
{
  "question": "What are the library timings?"
}
```
**Response:**
```json
{
  "question": "What are the library timings?",
  "answer": "The campus library is generally open from 8 AM to 8 PM...",
  "matched_faq": "What are the library timings?",
  "confidence": 1.0,
  "source": "faq",
  "is_ai_generated": false,
  "disclaimer": null
}
```

### Response Fields

- `question`: User's original question
- `answer`: Generated response
- `matched_faq`: FAQ question matched (if any)
- `confidence`: Matching confidence score (0-1)
- `source`: Response source ("faq" or "ai_generated")
- `is_ai_generated`: Boolean flag for AI responses
- `disclaimer`: Warning message for AI responses (if applicable)

## 🎓 Model Training

### Training Configuration

**LoRA V3 (Best Model):**
- **Training Examples**: 100 conversation pairs
- **Validation Examples**: 50 pairs
- **Epochs**: 5
- **Learning Rate**: 1e-4
- **Batch Size**: 1 (effective 2 with gradient accumulation)
- **LoRA Rank (r)**: 4
- **LoRA Alpha**: 8
- **Target Modules**: c_attn, c_proj

### Training Commands

**Prepare dataset:**
```bash
python scripts/prepare_dataset.py
```

**Train model:**
```bash
python train_lora_v3.py
```

**Evaluate model:**
```bash
python evaluate_lora_v3.py
```

## 📊 Evaluation Results

### Training Metrics (V3)

| Epoch | Train Loss | Val Loss | Status |
|-------|-----------|----------|--------|
| 1 | 7.6385 | 6.1625 | Baseline |
| 2 | 7.0401 | 5.7136 | Improving |
| 3 | 6.3707 | 5.2936 | Improving |
| 4 | 5.8003 | 4.9676 | Improving |
| 5 | 5.0286 | **4.5166** | **Best** ✓ |

### Model Comparison

| Model | Validation Loss | Perplexity | Improvement |
|-------|----------------|------------|-------------|
| Base DialoGPT | 6.09 | 441.6 | - |
| V2 (12 examples) | 6.07 | 432.7 | 0.3% |
| **V3 (100 examples)** | **4.26** | **70.9** | **30.0%** ✓ |

### Key Findings

✅ **Improvements:**
- 30% reduction in validation loss
- 84% reduction in perplexity
- 100% different responses from base model (learned new patterns)
- Consistent training with no overfitting

⚠️ **Known Issues:**
- Repetition loops in 2/20 examples (addressed with generation config)
- Trained on movie dialogues, not campus-specific conversations
- Model currently disabled by default (FAQ retrieval is primary)

## 🖼️ Screenshots

### Chat Interface
![Chat Interface](docs/screenshots/chat_interface.png)
*Modern, responsive chat interface with message bubbles and source attribution*

### FAQ Response
![FAQ Response](docs/screenshots/faq_response.png)
*FAQ retrieval with confidence score and matched question*

### Mobile View
![Mobile View](docs/screenshots/mobile_view.png)
*Responsive design works seamlessly on mobile devices*

## 🔮 Future Enhancements

### Phase 1: Data & Training
- [ ] Collect campus-specific conversation dataset
- [ ] Fine-tune on actual campus FAQs and procedures
- [ ] Implement intent classification
- [ ] Add multi-turn conversation support

### Phase 2: Features
- [ ] User authentication
- [ ] Conversation history persistence
- [ ] Admin dashboard for FAQ management
- [ ] Analytics and usage statistics
- [ ] Multi-language support

### Phase 3: Advanced AI
- [ ] RAG (Retrieval-Augmented Generation) integration
- [ ] Document upload and knowledge base expansion
- [ ] Real-time learning from feedback
- [ ] Sentiment analysis

### Phase 4: Integration
- [ ] Integration with campus management systems
- [ ] Email notification system
- [ ] Mobile app (React Native)
- [ ] Voice interface

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **[Your Name]** - *Initial work* - Semester Project

## 🙏 Acknowledgments

- Cornell University for the Movie-Dialogues Corpus
- Hugging Face for Transformers and PEFT libraries
- Microsoft for DialoGPT-small base model
- FastAPI and React communities

## 📞 Support

For questions or support, please open an issue on GitHub or contact [your.email@example.com]

---

**Built with ❤️ for making campus life easier**
