import json
import re
import time
import uuid
import inspect
import logging
import os


from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from TF_IDF_retriever import retriver as initial_retriever
from TF_IDF_retriever import build_retriever
from Build_Prompt import llm, answer_question

# ============================================================
# 1. CONFIGURATION
# ============================================================


BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "support_logs.jsonl"

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

retriver = initial_retriever


# ============================================================
# 2. PII REDACTION
# ============================================================

PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
    "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
}


def redact(text):

    for label, pattern in PII_PATTERNS.items():

        text = re.sub(pattern, f"[{label}]", text)

    return text


# ============================================================
# 3. REQUEST MODEL
# ============================================================


class AskRequest(BaseModel):

    question: str = Field(min_length=3, max_length=1000)

    top_k: int = Field(default=3, ge=1, le=10)


# ============================================================
# 4. LOGGING FUNCTION
# ============================================================


def save_log(log_entry):

    try:

        with LOG_FILE.open("a", encoding="utf-8") as file:

            file.write(json.dumps(log_entry, ensure_ascii=False, default=str) + "\n")

    except Exception:

        logger.exception("Unable to save API log")


# ============================================================
# 5. ANSWER FUNCTION COMPATIBILITY
# ============================================================


def generate_answer(question, top_k):

    signature = inspect.signature(answer_question)

    parameters = signature.parameters

    accepts_k = "k" in parameters or any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values()
    )

    if accepts_k:

        result = answer_question(question, retriver, llm, k=top_k)

    else:

        result = answer_question(question, retriver, llm)

    # Normalize output
    if isinstance(result, str):

        return {"status": "success", "answer": result, "sources": [], "reason": None}

    if not isinstance(result, dict):

        raise TypeError("answer_question must return a dictionary or string.")

    return {
        "status": result.get("status", "success"),
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "reason": result.get("reason"),
    }


# ============================================================
# 6. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Customer Support Copilot",
    description="AI-powered customer support API",
    version="2.1.0",
)


FRONTEND_URL = os.getenv("FRONTEND_URL", "")

app.add_middleware(
    CORSMiddleware,
    allow_origins=(
        ["http://localhost:8501", "http://127.0.0.1:8501", FRONTEND_URL]
        if FRONTEND_URL
        else ["http://localhost:8501", "http://127.0.0.1:8501"]
    ),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# ============================================================
# 7. HEALTH CHECK
# ============================================================


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "message": "AI Support API is running",
        "records_loaded": len(retriver.chunks),
        "dense_retrieval_enabled": getattr(retriver, "dense_enabled", False),
    }


# ============================================================
# 8. ASK ENDPOINT
# ============================================================


@app.post("/ask")
def ask(req: AskRequest):

    start = time.perf_counter()

    request_id = str(uuid.uuid4())

    question = redact(req.question.strip())

    try:

        logger.info("Processing request %s", request_id)

        # Generate response
        result = generate_answer(question, req.top_k)

        latency = round((time.perf_counter() - start) * 1000, 2)

        response = {
            "request_id": request_id,
            "status": result["status"],
            "answer": result["answer"],
            "sources": result["sources"],
            "latency_ms": latency,
        }

        # Save successful request
        save_log(
            {
                "request_id": request_id,
                "question": question,
                "status": result["status"],
                "sources": result["sources"],
                "reason": result["reason"],
                "latency_ms": latency,
            }
        )

        return response

    except Exception as exc:

        latency = round((time.perf_counter() - start) * 1000, 2)

        # Print complete traceback in terminal
        logger.exception("Error processing request %s", request_id)

        save_log(
            {
                "request_id": request_id,
                "question": question,
                "status": "error",
                "reason": str(exc),
                "latency_ms": latency,
            }
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Check API server logs.",
        )


# ============================================================
# 9. REBUILD KNOWLEDGE BASE
# ============================================================


@app.post("/rebuild")
def rebuild():

    global retriver

    try:

        new_retriever = build_retriever()

        retriver = new_retriever

        return {
            "status": "success",
            "message": "Knowledge base rebuilt successfully",
            "records_loaded": len(retriver.chunks),
            "dense_retrieval_enabled": getattr(retriver, "dense_enabled", False),
        }

    except Exception:

        logger.exception("Knowledge base rebuild failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to rebuild knowledge base. Check server logs.",
        )


# ============================================================
# 10. RUN APPLICATION
# ============================================================
if __name__ == "__main__":
    import uvicorn
    import os

    uvicorn.run("API_Serve:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
