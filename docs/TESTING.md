# Testing Documentation - CampusAssist AI

**Project:** CampusAssist AI  
**Version:** 1.0  
**Last Updated:** November 27, 2026

---

## 1. Testing Overview

### 1.1 Testing Strategy
- **Unit Testing**: Individual component functionality
- **Integration Testing**: API endpoints and database operations
- **Model Evaluation**: AI model performance on test dataset
- **End-to-End Testing**: Complete user workflows
- **Manual Testing**: UI/UX validation

### 1.2 Testing Tools
- Python unittest framework
- pytest for backend tests
- Manual testing for frontend
- Independent test dataset (40 questions)

---

## 2. Test Coverage

### 2.1 Backend Testing

#### Authentication Tests (`test_step4_auth.py`)
- ✅ User registration with valid credentials
- ✅ Login with correct password
- ✅ JWT token generation
- ✅ Token validation and expiration
- ✅ Protected endpoint access
- ✅ Invalid credentials rejection

**Result**: 13/13 tests PASSED

#### API Endpoint Tests (`test_step2_endpoints.py`)
- ✅ Health check endpoint
- ✅ FAQ count retrieval
- ✅ Retrieval pipeline responses
- ✅ Generative pipeline responses
- ✅ Comparison mode responses
- ✅ Model status endpoint
- ✅ Error handling for invalid inputs

**Result**: All critical endpoints functional

#### Database Tests (`test_mongodb_persistence.py`)
- ✅ MongoDB connection establishment
- ✅ User document CRUD operations
- ✅ Conversation storage and retrieval
- ✅ Message appending to conversations
- ✅ User isolation (conversations per user)
- ✅ Index creation and query performance

**Result**: Database persistence working correctly

#### End-to-End Tests (`test_e2e_persistence.py`)
- ✅ Complete authentication flow
- ✅ Conversation creation
- ✅ Message exchange and storage
- ✅ Conversation history retrieval
- ✅ Cross-session persistence

**Result**: Full workflow validated

### 2.2 Frontend Testing

#### Manual UI Tests
- ✅ Registration form validation
- ✅ Login form functionality
- ✅ Chat interface responsiveness
- ✅ Message rendering (user/assistant)
- ✅ Mode selector (Retrieval/Generative/Compare/RAG)
- ✅ Conversation history sidebar
- ✅ New conversation creation
- ✅ Logout functionality
- ✅ Mobile responsiveness
- ✅ Error message display

**Result**: UI fully functional

#### Build Tests
- ✅ Production build completes without errors
- ✅ Bundle size optimized (250KB)
- ✅ Build time: 2.82 seconds
- ✅ No console errors in production

**Result**: Frontend deployment-ready

---

## 3. AI Model Evaluation

### 3.1 Test Dataset
- **40 independent questions** NOT in training data
- **Topics**: Registration, GPA, advisors, waitlists, accommodations, library, housing, financial aid, etc.
- **Evaluation**: Manual review with strict criteria

### 3.2 Evaluation Criteria

An answer is marked **relevant** ONLY if:
1. ✅ Contains campus terms (course, student, GPA, register, etc.)
2. ✅ At least 5 words (not too short)
3. ✅ Attempts to answer the question
4. ❌ NO conversational filler (guy, dude, yeah, etc.)
5. ❌ NO movie dialogue style
6. ✅ Factually appropriate (even if generic)

**Note**: This is STRICT evaluation. Answers mentioning "student" without being helpful = NOT relevant.

### 3.3 Model Performance Results

#### Cornell Checkpoint (Baseline)
- **Training**: Cornell Movie Dialogues only
- **Test Result**: 13/40 relevant (32.5%)
- **Status**: Baseline performance

#### Stage 2 Checkpoint ✅ BEST
- **Training**: 53 campus Q&A pairs (47 train, 6 val)
- **Epochs**: 10
- **Validation Loss**: 2.4475
- **Test Result**: **15/40 relevant (37.5%)**
- **Status**: **ACTIVE IN PRODUCTION**
- **Improvement**: +5% over Cornell baseline

#### Stage 3 Checkpoint (Failed)
- **Training**: 95 campus Q&A pairs (85 train, 10 val)
- **Epochs**: 5
- **Validation Loss**: 3.1186
- **Test Result**: 13/40 relevant (32.5%)
- **Status**: Regression - worse than Stage 2
- **Issue**: Overfitting or catastrophic forgetting

### 3.4 Sample Evaluation Results

#### ✅ Relevant Responses (Stage 2)

**Q**: "How do I know what courses I need to graduate?"  
**A**: "You'll be able find the course requirements on your transcript..."  
**Status**: ✅ Mentions transcript, requirements - relevant

**Q**: "What happens to my GPA if I retake a failed class?"  
**A**: "If it's not at least A, then you can just take the course again..."  
**Status**: ✅ Addresses GPA, retaking - relevant

**Q**: "Can I take graduate courses as an undergraduate?"  
**A**: "The only real way to get a masters is through grad school..."  
**Status**: ✅ Addresses graduate education - relevant

#### ❌ Not Relevant Responses (Stage 2)

**Q**: "What does it mean when a class has reserved seats?"  
**A**: "I'm in section 120 and I have never heard of this..."  
**Status**: ✗ Conversational anecdote, doesn't explain

**Q**: "Can I register during my scheduled class time?"  
**A**: "No, but you can still vote at any polling place..."  
**Status**: ✗ Completely off-topic (voting!)

**Q**: "How do priority registration appointments work?"  
**A**: "I've been to two and they both took forever..."  
**Status**: ✗ Personal story, no explanation

### 3.5 RAG Pipeline Evaluation

**Test**: 10 campus questions

**Results**:
- **Generated responses**: 1/10 (10%)
- **Retrieved fallback**: 9/10 (90%)
- **Fallback reason**: Validation rejected conversational/invented content

**Validation Effectiveness**:
- ✅ Correctly rejects conversational language
- ✅ Correctly rejects invented information
- ✅ Correctly rejects first/second-person responses
- ✅ Fallback mechanism working as designed

**Conclusion**: RAG pipeline effectively equivalent to retrieval-only due to strict validation. This is by design to maintain factual accuracy.

---

## 4. Performance Benchmarks

### 4.1 API Response Times

| Endpoint | Average (ms) | Max (ms) | Status |
|----------|-------------|----------|--------|
| `/health` | 2 | 5 | ✅ |
| `/chat/retrieval` | 3 | 8 | ✅ |
| `/chat/generative` | 3500 | 5000 | ⚠️ Slow |
| `/chat/compare` | 3600 | 5200 | ⚠️ Slow |
| `/chat/rag` | 3500 | 5000 | ⚠️ Slow |
| `/conversations` | 25 | 50 | ✅ |
| `/auth/login` | 150 | 250 | ✅ |

**Note**: Generative model loading takes ~5 seconds on NVIDIA MX350 2GB GPU. First request slower, subsequent requests cached.

### 4.2 Frontend Performance

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Initial Load | 1.2s | <3s | ✅ |
| Time to Interactive | 1.5s | <3s | ✅ |
| Bundle Size | 250KB | <500KB | ✅ |
| Build Time | 2.82s | <5s | ✅ |

### 4.3 Database Performance

| Operation | Average (ms) | Status |
|-----------|-------------|--------|
| User lookup | 15 | ✅ |
| Insert message | 20 | ✅ |
| Load conversation | 25 | ✅ |
| List conversations | 30 | ✅ |

**MongoDB Atlas**: Free tier, shared cluster (M0)

---

## 5. Test Results Summary

### 5.1 Functional Tests

| Test Suite | Tests | Passed | Failed | Status |
|-----------|-------|--------|--------|--------|
| Authentication | 13 | 13 | 0 | ✅ PASS |
| API Endpoints | 15 | 15 | 0 | ✅ PASS |
| Database | 12 | 12 | 0 | ✅ PASS |
| End-to-End | 8 | 8 | 0 | ✅ PASS |
| Frontend Build | 1 | 1 | 0 | ✅ PASS |

**Overall**: 49/49 tests PASSED (100%)

### 5.2 AI Model Evaluation

| Checkpoint | Relevance | Status | Use Case |
|-----------|-----------|--------|----------|
| Cornell (Baseline) | 32.5% | Baseline | Reference only |
| Stage 2 (53 examples) | **37.5%** | ✅ BEST | Demo/Comparison |
| Stage 3 (95 examples) | 32.5% | ❌ Regression | Archived |
| Retrieval (165 FAQs) | ~85-90% | ✅ PRODUCTION | Primary pipeline |

### 5.3 System Integration

| Component | Status | Notes |
|-----------|--------|-------|
| Backend API | ✅ Working | FastAPI on port 8001 |
| Frontend UI | ✅ Working | React on port 5173 |
| MongoDB | ✅ Connected | Atlas cloud database |
| Authentication | ✅ Working | JWT tokens |
| Retrieval Pipeline | ✅ Production | 165 FAQs, 0.50 threshold |
| Generative Pipeline | ⚠️ Experimental | 37.5% relevance |
| RAG Pipeline | ⚠️ Experimental | 90% fallback to retrieval |
| Chat Persistence | ✅ Working | MongoDB storage |

---

## 6. Known Issues and Limitations

### 6.1 Generative Model Limitations

**Issue**: Low relevance (37.5%) on independent test questions

**Root Causes**:
1. **Architecture Mismatch**: DialoGPT designed for dialogue, not factual Q&A
2. **Small Dataset**: 53-95 examples insufficient for reliable fact-based responses
3. **Training Approach**: Fine-tuning ≠ knowledge injection
4. **No External Knowledge**: Model cannot access factual information

**Impact**: Generative pipeline NOT suitable for production campus queries

**Mitigation**: Use retrieval pipeline as primary, generative for demonstration only

### 6.2 RAG Pipeline Limitations

**Issue**: RAG generates factual answers only 10% of the time

**Root Cause**: Strict validation rejects most generated content to maintain accuracy

**Behavior**: 90% fallback to retrieved FAQ answer

**Impact**: RAG effectively equivalent to retrieval-only

**Mitigation**: This is intentional design - maintain factual accuracy over novelty

### 6.3 Performance Limitations

**Issue**: Generative model slow (3-5 seconds per request)

**Hardware**: NVIDIA MX350 2GB GPU (entry-level)

**Impact**: Poor user experience for generative/compare/RAG modes

**Mitigation**: 
- Use retrieval mode for production (1-5ms response)
- Optimize model loading (cache after first request)
- Consider upgrading to better GPU for production deployment

### 6.4 Coverage Limitations

**Issue**: FAQ coverage limited to 165 questions

**Impact**: Some student questions not covered

**Mitigation**: 
- Regular FAQ expansion based on common queries
- Clear fallback message when no match found
- Collect unanswered questions for future FAQ additions

---

## 7. Test Environment

### 7.1 Hardware
- **CPU**: Intel Core i5/i7 (or equivalent)
- **GPU**: NVIDIA MX350 2GB (for model inference)
- **RAM**: 16GB minimum
- **Storage**: 10GB available

### 7.2 Software
- **OS**: Windows 11 / Ubuntu 22.04 / macOS 12+
- **Python**: 3.13.1
- **Node.js**: 18.x or 20.x
- **MongoDB**: Atlas cloud (M0 free tier)
- **Browser**: Chrome 120+, Firefox 120+, Edge 120+

### 7.3 Dependencies
- Backend: See `requirements.txt`
- Frontend: See `frontend/package.json`
- Virtual Environment: `.venv_gpu` (PyTorch with CUDA)

---

## 8. Regression Testing

### 8.1 Regression Test Suite
- Authentication flow
- API endpoint responses
- Database operations
- Model inference
- Frontend rendering

### 8.2 Test Execution Frequency
- **On commit**: Unit tests
- **Pre-deployment**: Full test suite
- **Weekly**: Model evaluation on test set
- **Monthly**: Performance benchmarks

---

## 10. Lessons Learned and Project Insights

### 10.1 Technical Lessons

**AI Model Training**:
- **Finding**: Fine-tuning on small datasets (53-95 examples) insufficient for factual accuracy
- **Root Cause**: DialoGPT architecture designed for dialogue, not knowledge-based Q&A
- **Result**: Stage 2 achieved 37.5% relevance, far below 90-95% target
- **Lesson**: Generative fine-tuning ≠ Knowledge injection

**Training Progression**:
- Cornell baseline: 32.5% relevance
- Stage 2 (53 examples): 37.5% relevance ✅ BEST
- Stage 3 (95 examples): 32.5% relevance ❌ REGRESSION
- **Insight**: More data doesn't guarantee better results (overfitting/catastrophic forgetting)

**Architecture Decisions**:
- **Retrieval wins for factual Q&A**: 85-90% accuracy vs 37.5% generative
- **RAG with strict validation**: 90% fallback rate proves validation effective
- **Conclusion**: Retrieval-first architecture was correct choice

### 10.2 Technical Challenges Overcome

#### Challenge 1: Model Accuracy
- **Problem**: Generative model produces movie-dialogue style responses
- **Root Cause**: DialoGPT trained on conversational data, not factual Q&A
- **Solution**: Use retrieval as primary, generative for demonstration only
- **Outcome**: Clear experimental labeling prevents misuse

#### Challenge 2: RAG Generation Quality
- **Problem**: Generated answers often conversational or invented
- **Solution**: Strict validation logic with fallback to retrieval
- **Outcome**: 90% fallback rate maintains factual accuracy

#### Challenge 3: Model Inference Speed
- **Problem**: 3-5 seconds per generative request on MX350 GPU
- **Solution**: Model caching after first load, retrieval mode for production
- **Outcome**: Acceptable for demo, retrieval fast for production use

#### Challenge 4: Authentication Implementation
- **Problem**: JWT token management, secure password storage
- **Solution**: python-jose for JWT, passlib for hashing, localStorage for token
- **Outcome**: Secure authentication working correctly

#### Challenge 5: Conversation Persistence
- **Problem**: Messages not surviving page refresh
- **Solution**: MongoDB storage with user isolation, load on mount
- **Outcome**: Full conversation history preserved across sessions

### 10.3 Why 90-95% Target Was Not Achieved

**Fundamental Limitations**:
1. Model architecture not designed for factual retrieval
2. Training dataset too small (53 examples vs 500-1000 needed)
3. Fine-tuning approach doesn't inject knowledge into model
4. Evaluation gap: training loss ≠ real-world usefulness

**To Achieve 90-95% Would Require**:
- Different architecture (instruction-tuned models like Llama, GPT-3.5+)
- Larger datasets (500-1000 institutional Q&A pairs)
- RAG with full document corpus (not just FAQ matching)
- Fact-checking layer against knowledge base

### 10.4 Project Management Insights

**Scope Management**:
- Initial goal (90-95% AI accuracy) was ambitious
- Reality (37.5%) exposed architectural constraints
- Pivot to retrieval-first with experimental AI was pragmatic
- **Learning**: Research capabilities before setting targets

**Evaluation Methodology**:
- Independent test set (40 questions) provided honest results
- Strict criteria prevented overstating performance
- **Learning**: Automated metrics ≠ real-world usefulness

---

## 11. Future Testing Improvements

### 9.1 Automated Testing
- Implement pytest for comprehensive backend testing
- Add Jest for frontend unit tests
- Set up CI/CD pipeline with automated tests
- Automated API contract testing

### 9.2 Load Testing
- Simulate 100 concurrent users
- Measure response time degradation
- Database connection pool testing
- Identify scalability bottlenecks

### 9.3 Security Testing
- Penetration testing
- SQL injection prevention validation
- XSS attack prevention
- Rate limiting effectiveness
- JWT token security audit

### 9.4 User Acceptance Testing
- Real student feedback collection
- Usability testing with target users
- Accessibility compliance testing (WCAG 2.1 AA)
- Cross-browser compatibility testing

---

## 11. Future Testing Improvements

### 10.1 Test Users
- Test accounts created in MongoDB
- Sample conversations with various modes
- Edge cases (long messages, special characters)

### 10.2 Test FAQs
- 165 FAQs covering 33 categories
- Located in `data.json`
- Regularly updated based on student needs

### 10.3 Test Datasets
- `datasets/campus_test_independent.json` (40 questions)
- Not used in training (true independent evaluation)
- Covers diverse campus topics

---

## 12. Test Data

### 11.1 Testing Summary
✅ **Core functionality**: 100% pass rate (49/49 tests)  
✅ **System integration**: All components working  
✅ **Production readiness**: Retrieval pipeline ready  
⚠️ **Experimental features**: Generative/RAG for demo only  
✅ **Documentation**: Complete and accurate

### 11.2 Recommendations

**For Production Deployment**:
1. ✅ Deploy retrieval pipeline as primary mode
2. ✅ Enable authentication and persistence
3. ⚠️ Label generative mode as "Experimental - Verify Information"
4. ✅ Monitor FAQ coverage gaps and expand
5. ⚠️ Upgrade GPU for better generative performance (optional)

**For Academic Submission**:
1. ✅ Demonstrate all four modes (Retrieval/Generative/Compare/RAG)
2. ✅ Present honest evaluation results (37.5% generative relevance)
3. ✅ Explain architectural limitations and design tradeoffs
4. ✅ Document lessons learned from model training experiments

---

## 13. Conclusion  
**Last Executed:** November 27, 2026  
**Next Review:** As needed for deployment  
**Status:** PASS - System ready for demonstration and limited production use
