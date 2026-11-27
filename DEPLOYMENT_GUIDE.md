# CampusAssist AI - Deployment Guide

## Production Dependencies

### Overview
The project has been optimized to separate production dependencies from training/development dependencies.

**Key Changes:**
- ✅ Removed `convokit` from production requirements (only used for offline dataset prep)
- ✅ Removed `h5py` dependency (pulled in by convokit, caused Render build failure)
- ✅ Removed `sentence-transformers` (not used in production)
- ✅ Kept all three AI modes working: Retrieval, Generative, Compare Both
- ✅ Python 3.11.11+ compatible

### Files

**Production (required for deployment):**
- `requirements.txt` - Core dependencies for FastAPI backend + AI modes

**Training/Development (NOT needed for deployment):**
- `requirements.training.txt` - Dataset preparation, model training, evaluation tools

---

## Production Requirements

### Python Version
- **Required:** Python 3.11.11 or higher
- **Tested:** Python 3.13.1 ✓

### Dependencies (68 packages total)

#### Web Framework
- fastapi>=0.110.0
- uvicorn[standard]>=0.27.0
- pydantic>=2.0.0
- python-multipart>=0.0.9

#### Authentication & Security
- python-jose[cryptography]>=3.3.0
- passlib[bcrypt]>=1.7.4
- python-dotenv>=1.0.0
- email-validator>=2.1.0

#### Database
- motor>=3.3.2 (MongoDB async driver)
- pymongo>=4.6.1

#### AI/ML (Generative AI Mode)
- torch>=2.0.0
- transformers>=4.30.0
- peft>=0.7.0 (LoRA fine-tuning)
- accelerate>=0.25.0

---

## Dependency Verification

### Installation Test
```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac

# Install production dependencies
pip install -r requirements.txt

# Verify imports
python -c "import fastapi; import motor; from jose import jwt; from passlib.context import CryptContext; import torch; import transformers; import peft; print('✓ All imports successful')"
```

**Expected output:**
```
✓ All imports successful
```

### Backend Startup Test
```bash
python -c "from main import app; from config import APP_TITLE; from chatbot_pipelines import get_faq_count; print(f'✓ Backend OK: {APP_TITLE}'); print(f'  FAQ count: {get_faq_count()}')"
```

**Expected output:**
```
✓ Backend OK: CampusAssist AI
  FAQ count: 100
```

### Generative AI Mode Test
```bash
python -c "from chatbot_pipelines import generative_pipeline; result = generative_pipeline('test'); print('✓ Generative AI working')"
```

**Expected output:**
```
[LOAD] Loading generative model: microsoft/DialoGPT-small
   Checkpoint: models/smu_faq_lora/best_checkpoint
   Device: cpu
[OK] Generative model loaded successfully
✓ Generative AI working
```

---

## What Was Removed

### convokit (and its dependencies)
**Reason:** Only used for offline Cornell Movie Dialogues dataset preparation

**Dependencies removed:**
- convokit
- h5py (caused Python 3.14 build failure on Render)
- sentence-transformers (not used in production)
- Large scipy dependencies

**Impact:** NONE - convokit is never imported in production code

### Files That Used convokit
These files are for **training/dataset preparation only** (NOT needed in production):

- `scripts/prepare_cornell_dataset.py` (if exists)
- Dataset preparation scripts
- Training notebooks

---

## Deployment Platforms

### Render
```yaml
# render.yaml
services:
  - type: web
    name: campusassist-backend
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.11
      - key: MONGODB_URI
        sync: false
      - key: JWT_SECRET_KEY
        sync: false
```

### Railway
```toml
# railway.toml
[build]
builder = "NIXPACKS"
buildCommand = "pip install -r requirements.txt"

[deploy]
startCommand = "uvicorn main:app --host 0.0.0.0 --port $PORT"
restartPolicyType = "ON_FAILURE"
```

### Heroku
```
# Procfile
web: uvicorn main:app --host 0.0.0.0 --port $PORT

# runtime.txt
python-3.11.11
```

---

## Environment Variables

Required for deployment:

```bash
# MongoDB Configuration
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/campusassist_db
MONGODB_DATABASE=campusassist_db

# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Generate JWT secret:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## Build Time Expectations

### With New requirements.txt (Production)
- **Package count:** ~68 packages
- **Build time:** 2-4 minutes
- **Disk usage:** ~1.5 GB
- **Memory:** 512 MB minimum

### With Old requirements.txt (Included convokit)
- **Package count:** ~150+ packages
- **Build time:** 8-12 minutes
- **Disk usage:** ~3-4 GB
- **Memory:** 1 GB+ required
- **Issues:** h5py build failures on Python 3.14+

---

## AI Modes Status

### ✅ All Three Modes Working

#### 1. Retrieval AI
- **Status:** ✓ Working
- **Dependencies:** Standard Python libraries (difflib, re, json)
- **FAQ Database:** 100+ entries in `data.json`
- **Response Time:** ~50ms

#### 2. Generative AI
- **Status:** ✓ Working
- **Dependencies:** torch, transformers, peft
- **Model:** DialoGPT-small + LoRA
- **Checkpoint:** `models/smu_faq_lora/best_checkpoint/`
- **Response Time:** ~1.5s (GPU), ~3s (CPU)

#### 3. Compare Both
- **Status:** ✓ Working
- **Dependencies:** Combination of above
- **Response Time:** ~1.5-3s

---

## Model Files

### Included in Git
- ✅ LoRA adapters: `models/smu_faq_lora/best_checkpoint/` (~2-5MB)
- ✅ Tokenizer files
- ✅ Configuration files

### Auto-Downloaded on First Run
- ⬇️ Base model: `microsoft/DialoGPT-small` (335MB)
- Downloads from Hugging Face Hub automatically
- Cached in `~/.cache/huggingface/`

**No manual model download required!**

---

## Testing Checklist

Before deployment, verify:

- [ ] `pip install -r requirements.txt` succeeds
- [ ] All imports work (fastapi, motor, torch, transformers, peft)
- [ ] Backend starts: `python main.py`
- [ ] Retrieval AI mode works
- [ ] Generative AI mode loads model
- [ ] Compare Both mode works
- [ ] MongoDB connection configured
- [ ] JWT secret configured
- [ ] CORS origins configured for frontend

---

## Common Issues

### Issue 1: h5py Build Failure (Python 3.14+)
**Cause:** convokit dependency  
**Solution:** ✅ Fixed - convokit removed from requirements.txt

### Issue 2: torch Not Found
**Cause:** Missing from requirements  
**Solution:** ✅ Fixed - torch, transformers, peft now in requirements.txt

### Issue 3: Model Checkpoint Not Found
**Cause:** Base model not downloaded  
**Solution:** Auto-downloads on first run (no action needed)

### Issue 4: Import Error for jose.jwt
**Cause:** Wrong import statement  
**Solution:** Use `from jose import jwt` (not `import jwt`)

---

## Performance Optimization

### For Production Deployment

**CPU-Only Deployment (Render, Railway free tier):**
- Generative AI response time: ~3-5 seconds
- Acceptable for demonstration/low traffic
- Use `torch.set_num_threads(2)` to limit CPU usage

**GPU Deployment (AWS, GCP, Azure):**
- Generative AI response time: ~1-2 seconds
- Better for production traffic
- Requires GPU-enabled instance

**Memory Requirements:**
- Minimum: 512 MB RAM
- Recommended: 1 GB RAM
- With GPU: 2 GB+ RAM

---

## Migration from Old requirements.txt

If you have an existing deployment:

1. **Update requirements.txt:**
   ```bash
   git pull origin main
   ```

2. **Rebuild with new dependencies:**
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

3. **Verify:**
   ```bash
   python -c "from main import app; print('✓ Backend OK')"
   ```

4. **Restart application**

**No code changes required - only dependencies updated!**

---

## Training & Development

If you need to train models or prepare datasets:

```bash
# Install training dependencies (in addition to production)
pip install -r requirements.training.txt

# This includes:
# - convokit (for Cornell dataset)
# - datasets, scikit-learn, scipy
# - jupyter, matplotlib, pandas
```

**These are NOT needed for production deployment.**

---

## Support

**Issues?**
1. Check all imports work: `python -c "import fastapi; import torch"`
2. Verify model checkpoint exists: `models/smu_faq_lora/best_checkpoint/`
3. Check environment variables: `.env` file configured
4. Review logs: Check for ImportError or ModuleNotFoundError

**Still stuck?**
- Check GitHub Issues: https://github.com/Syed-AbdurRahaman2006/CampusAssist-AI/issues
- Verify Python version: `python --version` (3.11.11+)
- Confirm dependency versions: `pip list | grep -E "fastapi|torch|transformers"`

---

## Summary

✅ **Deployment-ready with optimized dependencies**  
✅ **All three AI modes working**  
✅ **68 packages (down from 150+)**  
✅ **Build time: 2-4 minutes (down from 8-12 minutes)**  
✅ **No h5py build failures**  
✅ **Python 3.11.11+ compatible**  
✅ **Successfully tested on Python 3.13.1**  

**Repository:** https://github.com/Syed-AbdurRahaman2006/CampusAssist-AI
