# Product Requirements Document (PRD) - CampusAssist AI

**Project:** CampusAssist AI - Intelligent Conversational Campus Helpdesk  
**Version:** 1.0  
**Last Updated:** November 27, 2026

---

## 1. Executive Summary

### 1.1 Product Vision
CampusAssist AI is an intelligent conversational chatbot designed to provide instant, accurate responses to student queries about campus facilities, procedures, and services through a modern web interface.

### 1.2 Problem Statement

Students face significant challenges accessing timely campus information:

- **Long wait times** at help desks during peak hours
- **Limited availability** of staff outside business hours  
- **Repetitive questions** consuming staff time
- **Inconsistent information** from different sources
- **Navigation difficulty** for new students in complex campus systems

### 1.3 Business Impact

- Reduced student satisfaction
- Inefficient administrative staff allocation
- Missed deadlines due to information gaps
- Increased load on physical help desks

---

## 2. Target Users

### 2.1 Primary Users
- **College/University Students** (All years)
  - New students seeking orientation information
  - Current students with procedural questions
  - International students requiring system guidance

### 2.2 Secondary Users
- Campus administrative staff (reduced workload)
- Faculty advisors (fewer repetitive inquiries)

---

## 3. Product Goals and Success Metrics

### 3.1 Goals
1. Provide instant responses to common campus queries
2. Reduce help desk workload by handling routine questions
3. Improve student satisfaction with information access
4. Maintain 24/7 availability for campus information

### 3.2 Success Metrics
- **Response Accuracy**: >85% for FAQ-based retrieval
- **Response Time**: <5 seconds for all queries
- **User Satisfaction**: >4.0/5.0 rating
- **Coverage**: Handle 80% of common campus queries
- **Availability**: 99.9% uptime

---

## 4. Functional Requirements

### 4.1 Core Features (MVP)

#### FR-1: User Authentication
- User registration with email and password
- Secure login with JWT token-based authentication
- Password validation and secure storage
- Session management

#### FR-2: Chat Interface
- Real-time text-based conversation
- Message history display
- Clear visual distinction between user and bot messages
- Typing indicators and loading states
- Mobile-responsive design

#### FR-3: FAQ Retrieval System
- String similarity-based question matching
- 165+ campus FAQs across 33 categories
- Confidence score display
- Source attribution for answers
- Fallback message for unmatched queries

#### FR-4: Conversation Persistence
- Save chat history per user
- Create multiple conversation threads
- Load previous conversations
- Delete conversation history
- MongoDB-based storage

#### FR-5: Multiple Response Modes
- **Retrieval Mode**: FAQ-based responses (PRIMARY)
- **Generative Mode**: Fine-tuned AI model responses (EXPERIMENTAL)
- **Compare Mode**: Side-by-side comparison of both approaches
- **RAG Mode**: Retrieval-Augmented Generation (EXPERIMENTAL)

### 4.2 Non-Functional Requirements

#### NFR-1: Performance
- API response time <100ms for retrieval
- Frontend load time <3 seconds
- Support 100 concurrent users

#### NFR-2: Security
- HTTPS encryption for all communications
- Secure password hashing (bcrypt)
- JWT token expiration (30 minutes)
- Input validation and sanitization
- MongoDB connection encryption

#### NFR-3: Scalability
- Modular architecture for easy expansion
- Stateless API design
- Cloud-ready deployment
- Horizontal scaling capability

#### NFR-4: Usability
- Intuitive chat interface
- Minimal learning curve (<5 minutes)
- Accessibility compliance (WCAG 2.1 AA)
- Clear error messages
- Help documentation

#### NFR-5: Maintainability
- Clean code architecture
- Comprehensive documentation
- Version control (Git)
- Modular component design
- API versioning support

---

## 5. User Stories

### Epic 1: User Management
- **US-1.1**: As a student, I want to create an account so I can save my chat history
- **US-1.2**: As a student, I want to log in securely so my conversations are private
- **US-1.3**: As a student, I want to log out to protect my account on shared devices

### Epic 2: Chat Functionality
- **US-2.1**: As a student, I want to ask questions in natural language so I get relevant answers
- **US-2.2**: As a student, I want to see my previous questions and answers so I can review them
- **US-2.3**: As a student, I want to know the source of information so I can trust the response
- **US-2.4**: As a student, I want fast responses so I don't waste time waiting

### Epic 3: Information Access
- **US-3.1**: As a student, I want answers about registration so I can enroll in courses
- **US-3.2**: As a student, I want information about campus facilities so I know where to go
- **US-3.3**: As a student, I want help with procedures so I can complete requirements
- **US-3.4**: As a student, I want 24/7 access so I can get help anytime

### Epic 4: Conversation Management
- **US-4.1**: As a student, I want to start new conversations so I can organize different topics
- **US-4.2**: As a student, I want to view my conversation history so I can find past answers
- **US-4.3**: As a student, I want to delete conversations so I can manage my privacy

---

## 6. Feature Specifications

### 6.1 FAQ Knowledge Base

**Categories** (33 total):
- Academic (Registration, Courses, Grades, Exams, Transcripts)
- Administrative (Admissions, Financial Aid, Scholarships, Student ID)
- Facilities (Library, Health Center, Housing, Dining, Parking)
- Student Services (Career Services, Counseling, Clubs, Events)
- Technical (WiFi, Email, Learning Management System)
- Campus Life (Athletics, Transportation, Safety)

**Coverage**: 165 FAQs with high-quality answers

**Matching Algorithm**: 
- String similarity using SequenceMatcher
- Confidence threshold: 0.50
- Normalized text comparison (lowercase, whitespace)

### 6.2 AI Model Architecture

**Base Model**: microsoft/DialoGPT-small
- 124.4M parameters
- Conversational language model
- Pre-trained on dialogue data

**Fine-tuning Method**: LoRA (Low-Rank Adaptation)
- Parameter-efficient fine-tuning
- Rank: 16, Alpha: 32, Dropout: 0.1
- Target modules: c_attn (attention layers)
- Trainable parameters: ~0.3M

**Training Dataset**: 
- Cornell Movie Dialogues (baseline)
- Campus FAQ dataset (53 Q&A pairs - Stage 2)
- Independent test set (40 questions)

**Current Performance**:
- Stage 2 checkpoint: 37.5% relevance on independent test
- Primary use: Demonstration and comparison purposes
- NOT recommended for production campus queries

### 6.3 RAG Pipeline

**Purpose**: Combine retrieval accuracy with generative flexibility

**Process**:
1. Retrieve relevant FAQ (threshold 0.50)
2. Format as context prompt for model
3. Generate answer based on retrieved FAQ
4. Validate generation quality
5. Fallback to retrieved answer if generation fails

**Validation Checks**:
- Reject conversational language
- Reject invented information
- Reject first/second-person responses
- Accept only factual, institution-appropriate answers

**Current Performance**: 
- 90% fallback to retrieval (validation rejects most generation)
- Effectively equivalent to retrieval-only mode

---

## 7. Technical Architecture

### 7.1 Technology Stack

**Backend**:
- Python 3.13.1
- FastAPI 0.143.2
- PyTorch 2.14.1
- Transformers 5.20.1
- PEFT 0.21.2
- Motor (MongoDB async driver)
- python-jose (JWT)

**Frontend**:
- React 18.3.1
- Vite 5.4.9
- Tailwind CSS 3.4.14
- Axios 1.7.2

**Database**:
- MongoDB Atlas (cloud)
- Collections: users, conversations

**Deployment**:
- Backend: http://localhost:8001
- Frontend: http://localhost:5173

### 7.2 API Endpoints

**Authentication**:
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user

**Chat**:
- `POST /chat/retrieval` - FAQ-based responses
- `POST /chat/generative` - AI-generated responses
- `POST /chat/compare` - Both approaches side-by-side
- `POST /chat/rag` - Retrieval-augmented generation

**Conversations**:
- `POST /conversations` - Create conversation
- `GET /conversations` - List user conversations
- `GET /conversations/{id}` - Get conversation with messages
- `POST /conversations/{id}/messages` - Add message
- `DELETE /conversations/{id}` - Delete conversation

**System**:
- `GET /health` - Health check
- `GET /models/status` - Model availability status

---

## 8. Data Model

### 8.1 User Schema
```python
{
    "_id": ObjectId,
    "email": str,
    "hashed_password": str,
    "full_name": str (optional),
    "created_at": datetime,
    "is_active": bool
}
```

### 8.2 Conversation Schema
```python
{
    "_id": ObjectId,
    "user_id": str,
    "title": str,
    "mode": str ("retrieval" | "generative" | "compare" | "rag"),
    "messages": [
        {
            "role": str ("user" | "assistant"),
            "content": str (optional, for user messages),
            "data": dict (optional, for assistant responses),
            "mode": str (optional),
            "timestamp": datetime
        }
    ],
    "created_at": datetime,
    "updated_at": datetime
}
```

### 8.3 FAQ Schema
```json
{
    "question": str,
    "answer": str
}
```

---

## 9. Out of Scope (Future Enhancements)

### Phase 2 Features:
- Voice input/output
- Multi-language support
- Advanced analytics dashboard
- Integration with campus systems (SIS, LMS)
- Mobile native applications
- Push notifications
- File upload support
- Rich media responses (images, videos)

### Advanced AI Features:
- Context-aware multi-turn conversations
- Intent classification
- Sentiment analysis
- Personalized recommendations
- Larger fine-tuned models
- RAG with institutional document corpus

---

## 10. Constraints and Assumptions

### 10.1 Constraints
- Limited to text-based interactions
- FAQ coverage limited to 165 questions
- Generative model accuracy: 37.5% (experimental only)
- Single language support (English)
- Requires internet connectivity
- GPU recommended for generative model

### 10.2 Assumptions
- Students have basic computer literacy
- Students have internet access
- Campus WiFi available
- FAQ content maintained by administrators
- Institutional policies remain stable

---

## 11. Acceptance Criteria

### 11.1 MVP Launch Criteria
✅ User authentication functional
✅ Chat interface responsive and intuitive
✅ Retrieval pipeline >85% accuracy
✅ Conversation persistence working
✅ All API endpoints tested
✅ Documentation complete
✅ System deployed and accessible

### 11.2 Quality Gates
- Code review completed
- Security audit passed
- Performance benchmarks met
- User acceptance testing completed
- Documentation reviewed and approved

---

## 12. Project Milestones

✅ **Phase 1**: Backend API (Completed)
- FastAPI server
- FAQ retrieval system
- Model integration

✅ **Phase 2**: Frontend UI (Completed)
- React chat interface
- Responsive design
- Mode selection

✅ **Phase 3**: Authentication (Completed)
- User registration/login
- JWT implementation
- MongoDB integration

✅ **Phase 4**: Persistence (Completed)
- Conversation storage
- Message history
- User isolation

✅ **Phase 5**: Model Training (Completed)
- LoRA fine-tuning
- Multiple stages tested
- Evaluation completed

✅ **Phase 6**: RAG Pipeline (Completed)
- Retrieval + generation
- Validation logic
- Fallback mechanism

---

## 13. Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Low AI accuracy | High | Use retrieval as primary, generative for demo only |
| Database downtime | High | MongoDB Atlas SLA 99.9%, backup connection strings |
| Security vulnerabilities | Critical | Regular security audits, HTTPS, input validation |
| Scalability issues | Medium | Stateless design, horizontal scaling ready |
| Outdated FAQ content | Medium | Regular content review process |
| Model inference latency | Low | Use smaller model, optimize generation params |

---

## 14. Appendices

### A. Glossary
- **FAQ**: Frequently Asked Question
- **LoRA**: Low-Rank Adaptation (parameter-efficient fine-tuning)
- **RAG**: Retrieval-Augmented Generation
- **JWT**: JSON Web Token (authentication)
- **DialoGPT**: Dialogue Generative Pre-trained Transformer

### B. References
- FastAPI Documentation: https://fastapi.tiangolo.com
- React Documentation: https://react.dev
- Hugging Face Transformers: https://huggingface.co/docs/transformers
- MongoDB Documentation: https://docs.mongodb.com

---

**Prepared by:** Development Team  
**Approved by:** [Pending]  
**Date:** November 27, 2026  
**Version:** 1.0
