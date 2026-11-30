"""Lightweight client for the separate CampusAssist generative inference service.

This module intentionally uses only the Python standard library so the 512 MB
Render backend never needs PyTorch or another heavy ML dependency.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Tuple

from config import (
    BASE_MODEL_NAME,
    INFERENCE_SERVICE_KEY,
    INFERENCE_SERVICE_URL,
    INFERENCE_TIMEOUT_SECONDS,
)

MODEL_DATASET = "SMU University FAQ Dataset (Saint Mary's University, Canada)"


def _headers() -> Dict[str, str]:
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    if INFERENCE_SERVICE_KEY:
        headers["X-Inference-Key"] = INFERENCE_SERVICE_KEY
    return headers


def _error_result(message: str, started_at: float) -> Dict[str, Any]:
    return {
        "answer": None,
        "model_name": BASE_MODEL_NAME + " + LoRA",
        "model_dataset": MODEL_DATASET,
        "response_time_ms": int((time.time() - started_at) * 1000),
        "error": message,
    }


def remote_generate(question: str) -> Dict[str, Any]:
    """Call POST /generate on the inference service.

    Returns the same dictionary shape as chatbot_pipelines.generative_pipeline().
    On failure, ``answer`` is None and ``error`` contains the reason.
    """
    started_at = time.time()

    if not INFERENCE_SERVICE_URL:
        return _error_result("INFERENCE_SERVICE_URL is not configured.", started_at)

    payload = json.dumps({"question": question}).encode("utf-8")
    request = urllib.request.Request(
        f"{INFERENCE_SERVICE_URL}/generate",
        data=payload,
        headers=_headers(),
        method="POST",
    )

    try:
        with urllib.request.urlopen(
            request, timeout=INFERENCE_TIMEOUT_SECONDS
        ) as response:
            data = json.loads(response.read().decode("utf-8"))

        return {
            "answer": data.get("answer"),
            "model_name": data.get("model_name") or (BASE_MODEL_NAME + " + LoRA"),
            "model_dataset": data.get("model_dataset") or MODEL_DATASET,
            "response_time_ms": data.get("response_time_ms")
            or int((time.time() - started_at) * 1000),
            "error": data.get("error"),
        }
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
            detail = body.get("detail", raw) if isinstance(body, dict) else raw
        except json.JSONDecodeError:
            detail = raw
        return _error_result(
            f"Inference service returned HTTP {exc.code}: {detail}", started_at
        )
    except Exception as exc:
        return _error_result(f"Inference service request failed: {exc}", started_at)


def remote_health(timeout: float = 3.0) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """Check GET /health on the inference service.

    Returns ``(ready, payload, error)``.
    """
    if not INFERENCE_SERVICE_URL:
        return False, None, "INFERENCE_SERVICE_URL is not configured."

    request = urllib.request.Request(
        f"{INFERENCE_SERVICE_URL}/health",
        headers=_headers(),
        method="GET",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        ready = payload.get("status") == "ok" and bool(payload.get("model_loaded"))
        return ready, payload, None if ready else payload.get("error")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw)
            detail = payload.get("detail", raw) if isinstance(payload, dict) else raw
        except json.JSONDecodeError:
            payload = None
            detail = raw
        return False, payload, f"HTTP {exc.code}: {detail}"
    except Exception as exc:
        return False, None, f"Inference service health check failed: {exc}"
