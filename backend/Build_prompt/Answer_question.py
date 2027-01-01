import re
from typing import Any
from backend.Build_prompt.Normalize_retriever import normalize_hits
from backend.Build_prompt.build_prompt import build_prompt
from backend.Build_prompt.validate_answer import validate_answer
from backend.Build_prompt.relevance_scoring import is_relevant


def answer_question(
    question: str,
    retriever: Any,
    llm: Any,
    k: int = 5,
    min_score: float = 0.10,
    max_answers: int = 6,
) -> dict:

    question = str(question).strip()

    if not question:

        return {
            "answer": "Please enter a valid question.",
            "citations": [],
            "confidence": 0.0,
            "escalated": True,
            "retrieved_count": 0,
        }

    try:

        # ----------------------------------------------------
        # A. RETRIEVE FROM CSV KNOWLEDGE BASE
        # ----------------------------------------------------

        raw_hits = retriever.search(question, k=k)

        # ----------------------------------------------------
        # B. NORMALIZE RETRIEVAL RESULTS
        # ----------------------------------------------------

        hits = normalize_hits(raw_hits)

        if not hits:

            return {
                "answer": (
                    "I could not find relevant information "
                    "in the knowledge base. I will escalate "
                    "this question to the support team."
                ),
                "citations": [],
                "confidence": 0.0,
                "escalated": True,
                "retrieved_count": 0,
            }

        # ----------------------------------------------------
        # C. FILTER RELEVANT RECORDS
        # ----------------------------------------------------

        relevant_hits = [
            chunk for chunk in hits if is_relevant(question, chunk, min_score=min_score)
        ]

        if not relevant_hits:

            return {
                "answer": (
                    "I'm sorry, I couldn't understand your question. Please try asking something related to our e-commerce services, such as products, orders, payments, shipping, refunds, returns, discounts, or account support.I'm here to help you! 😊"
                ),
                "citations": [],
                "confidence": hits[0]["score"],
                "escalated": True,
                "retrieved_count": len(hits),
            }

        # ----------------------------------------------------
        # D. BUILD PROMPT
        # ----------------------------------------------------

        prompt = build_prompt(question, relevant_hits)

        # ----------------------------------------------------
        # E. GENERATE MULTIPLE CSV ANSWERS
        # ----------------------------------------------------

        if hasattr(llm, "generate_answer"):

            answer = llm.generate_answer(
                question, relevant_hits, max_answers=max_answers
            )

        else:

            # Compatibility with another LLM implementation.
            answer = llm.generate(prompt)

            if isinstance(answer, dict):
                answer = answer.get("answer", "")

            answer = str(answer)

        answer = answer.strip()

        # ----------------------------------------------------
        # F. VALIDATE CITATIONS
        # ----------------------------------------------------

        if not validate_answer(answer, relevant_hits):

            return {
                "answer": (
                    "I could not generate a verified answer "
                    "from the knowledge base. I will escalate "
                    "this question to support."
                ),
                "citations": [],
                "confidence": relevant_hits[0]["score"],
                "escalated": True,
                "retrieved_count": len(relevant_hits),
            }

        # ----------------------------------------------------
        # G. EXTRACT CITATIONS
        # ----------------------------------------------------

        citations = list(dict.fromkeys(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer)))

        # ----------------------------------------------------
        # H. RETURN RESPONSE
        # ----------------------------------------------------

        return {
            "answer": answer,
            "citations": citations,
            "confidence": round(relevant_hits[0]["score"], 4),
            "escalated": False,
            "retrieved_count": len(relevant_hits),
        }

    except Exception as error:

        print("ERROR inside answer_question():", repr(error))

        return {
            "answer": (
                "An internal error occurred while processing "
                "your question. Please contact support."
            ),
            "citations": [],
            "confidence": 0.0,
            "escalated": True,
            "retrieved_count": 0,
            "error": str(error),
        }
