# # import json
# # import time
# # import uuid
# # import re
# # from pathlib import Path

# # from fastapi import FastAPI, HTTPException
# # from fastapi.middleware.cors import CORSMiddleware
# # from pydantic import BaseModel, Field

# # from TF_IDF_retriever import retriver
# # from Build_Prompt import llm, answer_question

# # # ==========================================
# # # 1. CONFIGURATION
# # # ==========================================

# # LOG_DIR = Path("logs")
# # LOG_DIR.mkdir(exist_ok=True)

# # LOG_FILE = LOG_DIR / "support_logs.jsonl"

# # logs = []


# # # ==========================================
# # # 2. PII REDACTION
# # # ==========================================

# # PII_PATTERNS = {
# #     "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
# #     "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
# #     "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
# # }


# # def redact(text):

# #     for label, pattern in PII_PATTERNS.items():

# #         text = re.sub(pattern, f"[{label}]", text)

# #     return text


# # # ==========================================
# # # 3. REQUEST MODEL
# # # ==========================================


# # class AskRequest(BaseModel):

# #     question: str = Field(min_length=3, max_length=500)


# # # ==========================================
# # # 4. CREATE FASTAPI APPLICATION
# # # ==========================================


# # def create_support_app(retriver, llm, log_sink):

# #     app = FastAPI(
# #         title="AI Customer Support Copilot",
# #         description="AI-powered customer support API",
# #         version="1.0.0",
# #     )

# #     # CORS configuration
# #     app.add_middleware(
# #         CORSMiddleware,
# #         allow_origins=["*"],
# #         allow_credentials=False,
# #         allow_methods=["*"],
# #         allow_headers=["*"],
# #     )

# #     # ======================================
# #     # HEALTH CHECK
# #     # ======================================

# #     @app.get("/health")
# #     def health():

# #         return {"status": "healthy", "message": "AI Support API is running"}

# #     # ======================================
# #     # ASK API
# #     # ======================================

# #     @app.post("/ask")
# #     def ask(req: AskRequest):

# #         start = time.perf_counter()

# #         request_id = str(uuid.uuid4())

# #         # Redact sensitive information
# #         question = redact(req.question)

# #         try:

# #             # Generate answer
# #             result = answer_question(question, retriver, llm)

# #             latency = round((time.perf_counter() - start) * 1000, 2)

# #             response = {
# #                 "request_id": request_id,
# #                 "status": result["status"],
# #                 "answer": result["answer"],
# #                 "sources": result["sources"],
# #                 "latency_ms": latency,
# #             }

# #             # Log request
# #             log_entry = {
# #                 "request_id": request_id,
# #                 "question": question,
# #                 "status": result["status"],
# #                 "sources": result["sources"],
# #                 "reason": result.get("reason"),
# #                 "latency_ms": latency,
# #             }

# #             log_sink.append(log_entry)

# #             with open(LOG_FILE, "a", encoding="utf-8") as file:

# #                 file.write(json.dumps(log_entry) + "\n")

# #             return response

# #         except Exception as e:

# #             latency = round((time.perf_counter() - start) * 1000, 2)

# #             error_log = {
# #                 "request_id": request_id,
# #                 "question": question,
# #                 "status": "error",
# #                 "reason": str(e),
# #                 "latency_ms": latency,
# #             }

# #             log_sink.append(error_log)

# #             with open(LOG_FILE, "a", encoding="utf-8") as file:

# #                 file.write(json.dumps(error_log) + "\n")

# #             raise HTTPException(
# #                 status_code=500, detail="Unable to process your question."
# #             )

# #     return app


# # # ==========================================
# # # 5. APPLICATION INSTANCE
# # # ==========================================

# # app = create_support_app(retriver, llm, logs)


# # # ==========================================
# # # 6. RUN APPLICATION
# # # ==========================================

# # if __name__ == "__main__":

# #     import uvicorn

# #     uvicorn.run("API_Serve:app", host="127.0.0.1", port=8000, reload=True)


# # import json
# # import re
# # import time
# # import uuid
# # from pathlib import Path

# # from fastapi import FastAPI, HTTPException
# # from fastapi.middleware.cors import CORSMiddleware
# # from pydantic import BaseModel, Field

# # from TF_IDF_retriever import retriver, build_retriever
# # from Build_Prompt import llm, answer_question

# # BASE_DIR = Path(__file__).resolve().parent
# # LOG_DIR = BASE_DIR / "logs"
# # LOG_DIR.mkdir(exist_ok=True)
# # LOG_FILE = LOG_DIR / "support_logs.jsonl"

# # PII_PATTERNS = {
# #     "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
# #     "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
# #     "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
# # }


# # def redact(text):
# #     for label, pattern in PII_PATTERNS.items():
# #         text = re.sub(pattern, f"[{label}]", text)
# #     return text


# # class AskRequest(BaseModel):
# #     question: str = Field(min_length=3, max_length=1000)
# #     top_k: int = Field(default=3, ge=1, le=10)


# # app = FastAPI(
# #     title="AI Customer Support Copilot",
# #     description="Multi-domain support assistant backed by the supplied CSV datasets.",
# #     version="2.0.0",
# # )
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
# #     allow_credentials=False,
# #     allow_methods=["GET", "POST"],
# #     allow_headers=["*"],
# # )


# # @app.get("/health")
# # def health():
# #     return {
# #         "status": "healthy",
# #         "message": "AI Support API is running",
# #         "records_loaded": len(retriver.chunks),
# #         "dense_retrieval_enabled": retriver.dense_enabled,
# #     }


# # @app.post("/ask")
# # def ask(req: AskRequest):
# #     start = time.perf_counter()
# #     request_id = str(uuid.uuid4())
# #     question = redact(req.question)
# #     try:
# #         result = answer_question(question, retriver, llm, k=req.top_k)
# #         latency = round((time.perf_counter() - start) * 1000, 2)
# #         log_entry = {
# #             "request_id": request_id,
# #             "question": question,
# #             "status": result.get("status"),
# #             "sources": result.get("sources", []),
# #             "reason": result.get("reason"),
# #             "latency_ms": latency,
# #         }
# #         with LOG_FILE.open("a", encoding="utf-8") as file:
# #             file.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
# #         return {
# #             "request_id": request_id,
# #             "status": result["status"],
# #             "answer": result["answer"],
# #             "sources": result["sources"],
# #             "latency_ms": latency,
# #         }
# #     except Exception as exc:
# #         latency = round((time.perf_counter() - start) * 1000, 2)
# #         with LOG_FILE.open("a", encoding="utf-8") as file:
# #             file.write(
# #                 json.dumps(
# #                     {
# #                         "request_id": request_id,
# #                         "question": question,
# #                         "status": "error",
# #                         "reason": str(exc),
# #                         "latency_ms": latency,
# #                     },
# #                     ensure_ascii=False,
# #                 )
# #                 + "\n"
# #             )
# #         raise HTTPException(status_code=500, detail="Unable to process your question.")


# # @app.post("/rebuild")
# # def rebuild():
# #     global retriver
# #     try:
# #         retriver = build_retriever()
# #         return {
# #             "status": "success",
# #             "records_loaded": len(retriver.chunks),
# #             "dense_retrieval_enabled": retriver.dense_enabled,
# #         }
# #     except Exception as exc:
# #         raise HTTPException(status_code=500, detail=str(exc))


# # if __name__ == "__main__":
# #     import uvicorn

# #     uvicorn.run("API_Serve:app", host="127.0.0.1", port=8000, reload=True)


# import json
# import re
# import time
# import uuid
# import inspect
# import logging

# from pathlib import Path

# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field

# from TF_IDF_retriever import retriver as initial_retriever
# from TF_IDF_retriever import build_retriever
# from Build_Prompt import llm, answer_question

# # ============================================================
# # 1. CONFIGURATION
# # ============================================================

# BASE_DIR = Path(__file__).resolve().parent

# LOG_DIR = BASE_DIR / "logs"
# LOG_DIR.mkdir(exist_ok=True)

# LOG_FILE = LOG_DIR / "support_logs.jsonl"

# logging.basicConfig(level=logging.INFO)

# logger = logging.getLogger(__name__)

# retriver = initial_retriever


# # ============================================================
# # 2. PII REDACTION
# # ============================================================

# PII_PATTERNS = {
#     "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
#     "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
#     "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
# }


# def redact(text):

#     for label, pattern in PII_PATTERNS.items():

#         text = re.sub(pattern, f"[{label}]", text)

#     return text


# # ============================================================
# # 3. REQUEST MODEL
# # ============================================================


# class AskRequest(BaseModel):

#     question: str = Field(min_length=3, max_length=1000)

#     top_k: int = Field(default=3, ge=1, le=10)


# # ============================================================
# # 4. LOGGING FUNCTION
# # ============================================================


# def save_log(log_entry):

#     try:

#         with LOG_FILE.open("a", encoding="utf-8") as file:

#             file.write(json.dumps(log_entry, ensure_ascii=False, default=str) + "\n")

#     except Exception:

#         logger.exception("Unable to save API log")


# # ============================================================
# # 5. ANSWER FUNCTION COMPATIBILITY
# # ============================================================


# def generate_answer(question, top_k):

#     signature = inspect.signature(answer_question)

#     parameters = signature.parameters

#     accepts_k = "k" in parameters or any(
#         p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values()
#     )

#     if accepts_k:

#         result = answer_question(question, retriver, llm, k=top_k)

#     else:

#         result = answer_question(question, retriver, llm)

#     # Normalize output
#     if isinstance(result, str):

#         return {"status": "success", "answer": result, "sources": [], "reason": None}

#     if not isinstance(result, dict):

#         raise TypeError("answer_question must return a dictionary or string.")

#     return {
#         "status": result.get("status", "success"),
#         "answer": result.get("answer", ""),
#         "sources": result.get("sources", []),
#         "reason": result.get("reason"),
#     }


# # ============================================================
# # 6. FASTAPI APPLICATION
# # ============================================================

# app = FastAPI(
#     title="AI Customer Support Copilot",
#     description="AI-powered customer support API",
#     version="2.1.0",
# )


# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
#     allow_credentials=False,
#     allow_methods=["GET", "POST"],
#     allow_headers=["*"],
# )


# # ============================================================
# # 7. HEALTH CHECK
# # ============================================================


# @app.get("/health")
# def health():

#     return {
#         "status": "healthy",
#         "message": "AI Support API is running",
#         "records_loaded": len(retriver.chunks),
#         "dense_retrieval_enabled": getattr(retriver, "dense_enabled", False),
#     }


# # ============================================================
# # 8. ASK ENDPOINT
# # ============================================================


# @app.post("/ask")
# def ask(req: AskRequest):

#     start = time.perf_counter()

#     request_id = str(uuid.uuid4())

#     question = redact(req.question.strip())

#     try:

#         logger.info("Processing request %s", request_id)

#         # Generate response
#         result = generate_answer(question, req.top_k)

#         latency = round((time.perf_counter() - start) * 1000, 2)

#         response = {
#             "request_id": request_id,
#             "status": result["status"],
#             "answer": result["answer"],
#             "sources": result["sources"],
#             "latency_ms": latency,
#         }

#         # Save successful request
#         save_log(
#             {
#                 "request_id": request_id,
#                 "question": question,
#                 "status": result["status"],
#                 "sources": result["sources"],
#                 "reason": result["reason"],
#                 "latency_ms": latency,
#             }
#         )

#         return response

#     except Exception as exc:

#         latency = round((time.perf_counter() - start) * 1000, 2)

#         # Print complete traceback in terminal
#         logger.exception("Error processing request %s", request_id)

#         save_log(
#             {
#                 "request_id": request_id,
#                 "question": question,
#                 "status": "error",
#                 "reason": str(exc),
#                 "latency_ms": latency,
#             }
#         )

#         raise HTTPException(
#             status_code=500,
#             detail="Unable to process your question. Check API server logs.",
#         )


# # ============================================================
# # 9. REBUILD KNOWLEDGE BASE
# # ============================================================


# @app.post("/rebuild")
# def rebuild():

#     global retriver

#     try:

#         new_retriever = build_retriever()

#         retriver = new_retriever

#         return {
#             "status": "success",
#             "message": "Knowledge base rebuilt successfully",
#             "records_loaded": len(retriver.chunks),
#             "dense_retrieval_enabled": getattr(retriver, "dense_enabled", False),
#         }

#     except Exception:

#         logger.exception("Knowledge base rebuild failed")

#         raise HTTPException(
#             status_code=500,
#             detail="Unable to rebuild knowledge base. Check server logs.",
#         )


# # ============================================================
# # 10. RUN APPLICATION
# # ============================================================

# if __name__ == "__main__":

#     import uvicorn

#     uvicorn.run("API_Serve:app", host="127.0.0.1", port=8000, reload=True)


import json
import re
import time
import uuid
import inspect
import logging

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
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "support_logs.jsonl"

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("AI_SUPPORT_API")

retriver = initial_retriever


# ============================================================
# 2. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Customer Support Copilot",
    description="AI-powered, knowledge-grounded customer support API",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# ============================================================
# 3. PII REDACTION
# ============================================================

PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
    "CARD": r"(?<!\d)\d(?:[ -]?\d){12,15}(?!\d)",
}


def redact(text: str) -> str:

    for label, pattern in PII_PATTERNS.items():

        text = re.sub(pattern, f"[{label}]", text)

    return text


# ============================================================
# 4. REQUEST MODEL
# ============================================================


class AskRequest(BaseModel):

    question: str = Field(min_length=3, max_length=1000)

    top_k: int = Field(default=3, ge=1, le=10)


# ============================================================
# 5. LOGGING
# ============================================================


def save_log(log_entry: dict):

    try:

        with LOG_FILE.open("a", encoding="utf-8") as file:

            file.write(json.dumps(log_entry, ensure_ascii=False, default=str) + "\n")

    except Exception:

        logger.exception("Unable to save API log")


# ============================================================
# 6. RETRIEVER INFORMATION
# ============================================================


def get_record_count():

    chunks = getattr(retriver, "chunks", [])

    return len(chunks)


def get_retrieval_mode():

    return getattr(retriver, "dense_enabled", False)


# ============================================================
# 7. ANSWER GENERATION
# ============================================================


def generate_answer(question: str, top_k: int):

    signature = inspect.signature(answer_question)

    parameters = signature.parameters

    accepts_k = "k" in parameters or any(
        parameter.kind == inspect.Parameter.VAR_KEYWORD
        for parameter in parameters.values()
    )

    if accepts_k:

        result = answer_question(question, retriver, llm, k=top_k)

    else:

        result = answer_question(question, retriver, llm)

    # String response
    if isinstance(result, str):

        return {"status": "success", "answer": result, "sources": [], "reason": None}

    # Dictionary response
    if not isinstance(result, dict):

        raise TypeError("answer_question must return a string or dictionary.")

    return {
        "status": result.get("status", "success"),
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "reason": result.get("reason"),
    }


# ============================================================
# 8. ROOT ENDPOINT
# ============================================================


@app.get("/")
def root():

    return {
        "application": "AI Customer Support Copilot",
        "status": "running",
        "version": "3.0.0",
        "documentation": "/docs",
        "health": "/health",
    }


# ============================================================
# 9. HEALTH CHECK
# ============================================================


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "message": "AI Support API is running",
        "records_loaded": get_record_count(),
        "dense_retrieval_enabled": get_retrieval_mode(),
    }


# ============================================================
# 10. ASK QUESTION ENDPOINT
# ============================================================


@app.post("/ask")
def ask(req: AskRequest):

    start = time.perf_counter()

    request_id = str(uuid.uuid4())

    question = redact(req.question.strip())

    try:

        logger.info("Processing request: %s", request_id)

        result = generate_answer(question, req.top_k)

        latency = round((time.perf_counter() - start) * 1000, 2)

        response = {
            "request_id": request_id,
            "status": result["status"],
            "answer": result["answer"],
            "sources": result["sources"],
            "latency_ms": latency,
        }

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

        logger.info("Request completed: %s", request_id)

        return response

    except Exception:

        latency = round((time.perf_counter() - start) * 1000, 2)

        logger.exception("Error processing request: %s", request_id)

        save_log(
            {
                "request_id": request_id,
                "question": question,
                "status": "error",
                "latency_ms": latency,
            }
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to process your question. " "Check the FastAPI server logs."
            ),
        )


# ============================================================
# 11. REBUILD KNOWLEDGE BASE
# ============================================================


@app.post("/rebuild")
def rebuild():

    global retriver

    try:

        logger.info("Starting knowledge base rebuild...")

        new_retriever = build_retriever()

        if new_retriever is None:

            raise ValueError("Retriever rebuilding returned None.")

        retriver = new_retriever

        logger.info("Knowledge base rebuilt successfully.")

        return {
            "status": "success",
            "message": "Knowledge base rebuilt successfully",
            "records_loaded": get_record_count(),
            "dense_retrieval_enabled": get_retrieval_mode(),
        }

    except Exception:

        logger.exception("Knowledge base rebuild failed.")

        raise HTTPException(
            status_code=500, detail="Knowledge base rebuild failed. Check server logs."
        )


# ============================================================
# 12. APPLICATION STARTUP
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run("API:app", host="0.0.0.0", port=8000, reload=False)
