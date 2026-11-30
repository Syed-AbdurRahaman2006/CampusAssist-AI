"""Local/standalone CampusAssist generative inference API.

Reuses the existing fine-tuned DialoGPT-small + LoRA checkpoint through
chatbot_pipelines.py. This process needs the ML environment; the Render
backend does not.

Run from the project root:
    .venv_gpu\\Scripts\\python.exe -m uvicorn inference_app:app --host 127.0.0.1 --port 8002
"""

from __future__ import annotations

import os
import secrets
from typing import Optional

# Force this process to use the local model before config.py is imported.
os.environ["ENABLE_GENERATIVE"] = "true"
os.environ["GENERATIVE_BACKEND"] = "local"
os.environ["INFERENCE_SERVICE_URL"] = ""

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from config import BASE_MODEL_NAME, LORA_CHECKPOINT_PATH
from chatbot_pipelines import generative_pipeline, load_generative_model

app = FastAPI(
    title="CampusAssist Local Inference API",
    description="Fine-tuned microsoft/DialoGPT-small + LoRA inference",
    version="0.1.0",
)

INFERENCE_API_KEY = os.getenv("INFERENCE_SERVICE_KEY", "").strip()
_MODEL_READY = False
_MODEL_LOAD_ERROR: Optional[str] = None


class GenerateRequest(BaseModel):
    question: str


class GenerateResponse(BaseModel):
    answer: Optional[str]
    model_name: str
    model_dataset: str
    response_time_ms: int
    error: Optional[str] = None


def verify_inference_key(x_inference_key: Optional[str] = Header(default=None)) -> None:
    """Require the shared secret on every inference endpoint."""
    if not INFERENCE_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="INFERENCE_SERVICE_KEY is not configured on the inference service.",
        )
    if not x_inference_key or not secrets.compare_digest(
        x_inference_key, INFERENCE_API_KEY
    ):
        raise HTTPException(status_code=401, detail="Invalid X-Inference-Key.")


@app.on_event("startup")
def load_model_on_startup() -> None:
    global _MODEL_READY, _MODEL_LOAD_ERROR
    ok, error = load_generative_model()
    _MODEL_READY = ok
    _MODEL_LOAD_ERROR = error
    if ok:
        print(f"[OK] Inference API loaded {BASE_MODEL_NAME} + LoRA")
        print(f"     Checkpoint: {LORA_CHECKPOINT_PATH}")
    else:
        print(f"[FAIL] Inference API model is not ready: {error}")


@app.get("/health", dependencies=[Depends(verify_inference_key)])
def health():
    payload = {
        "status": "ok" if _MODEL_READY else "error",
        "model_loaded": _MODEL_READY,
        "model_name": BASE_MODEL_NAME + " + LoRA" if _MODEL_READY else None,
        "checkpoint": LORA_CHECKPOINT_PATH,
        "error": _MODEL_LOAD_ERROR,
    }
    if not _MODEL_READY:
        return JSONResponse(status_code=503, content=payload)
    return payload


@app.post(
    "/generate",
    response_model=GenerateResponse,
    dependencies=[Depends(verify_inference_key)],
)
def generate(request: GenerateRequest):
    if not _MODEL_READY:
        raise HTTPException(
            status_code=503,
            detail=_MODEL_LOAD_ERROR or "Inference model is not ready.",
        )

    result = generative_pipeline(request.question)
    if result.get("error"):
        raise HTTPException(status_code=503, detail=result["error"])
    return result
