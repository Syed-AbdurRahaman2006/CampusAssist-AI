# CampusAssist AI Frontend - Step 3 Complete

## Quick Start

### Start Backend
```bash
cd D:\Projects\CampusAssistAI
.\.venv_gpu\Scripts\python.exe start_server_gpu.py
# Backend runs on http://localhost:8001
```

### Start Frontend
```bash
cd D:\Projects\CampusAssistAI\frontend
npm run dev
# Frontend runs on http://localhost:5174
```

## Three Model Modes

### 1. Retrieval (Campus FAQ)
- Fast (<1ms)
- 100% verified campus information
- Shows confidence score and matched FAQ

### 2. Generative (Fine-tuned AI)
- ~600ms response time
- DialoGPT-small + LoRA model
- Trained on Cornell Movie Dialogues
- Shows experimental disclaimer

### 3. Compare Both
- Runs both models simultaneously
- Side-by-side comparison view
- Shows which pipeline succeeded

## UI Features

- Dark navy sidebar with campus illustration
- Three prominent mode selector buttons
- Clean white chat area
- Color-coded response cards
- Backend/model status indicators
- Responsive mobile layout

## API Integration

All endpoints verified working:
- ✅ GET /health
- ✅ GET /models/status
- ✅ POST /chat/retrieval
- ✅ POST /chat/generative
- ✅ POST /chat/compare

## Production Build

```bash
npm run build
# Output: dist/ folder ready for deployment
```
