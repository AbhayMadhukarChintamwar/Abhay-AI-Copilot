import re
import os
import time
import uuid
from pydantic import BaseModel, Field
from fastapi import FastAPI
from backend.Config.API_config import logger
from backend.Retriever.TF_IDF_retriever import build_retriever
from fastapi import HTTPException
from fastapi import HTTPException
from backend.Build_prompt.Generate_answer import generate_answer
from backend.Config.Log_File import save_log
from backend.Retriever.TF_IDF_retriever import retriver

PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
    "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
}


def redact(text):

    for label, pattern in PII_PATTERNS.items():

        text = re.sub(pattern, f"[{label}]", text)

    return text


class AskRequest(BaseModel):

    question: str = Field(min_length=3, max_length=1000)

    top_k: int = Field(default=3, ge=1, le=10)


app = FastAPI(
    title="AI Customer Support Copilot",
    description="AI-powered customer support API",
    version="2.1.0",
)


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "message": "AI Support API is running",
        "records_loaded": len(retriver.chunks),
        "dense_retrieval_enabled": getattr(retriver, "dense_enabled", False),
    }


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


if __name__ == "__main__":
    import uvicorn
    import os

    uvicorn.run("app:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))


#  run in terminal : uvicorn app:app --host 0.0.0.0 --port 8000 --reload
