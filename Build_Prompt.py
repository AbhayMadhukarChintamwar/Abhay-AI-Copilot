# # import re
# # import math
# # import numpy as np
# # from collections import Counter
# # from TF_IDF_retriever import tokenize, retriver


# # def build_prompt(question, hits):
# #     context = "\n".join(f"[{c['id']}] {c['text']}" for c, _ in hits)
# #     return (
# #         "Answer the customer's question using ONLY the context below. "
# #         "Cite the source id in square brackets after each claim. "
# #         "If the context does not contain the answer, reply exactly: NOT_FOUND\n\n"
# #         f"<context>\n{context}\n</context>\n\nQuestion: {question}"
# #     )


# # class ExtractiveLLM:
# #     """Stand-in for a real model: returns the context sentence that best overlaps the question, with its citation."""

# #     def generate(self, prompt, max_tokens=300):
# #         question = prompt.rsplit("Question:", 1)[1].strip()
# #         q_words = set(tokenize(question))
# #         best, best_score = None, 0
# #         for doc_id, text in re.findall(r"^\[([^\]]+)\]\s*(.*)$", prompt, flags=re.M):
# #             for sentence in re.split(r"(?<=[].!?])\s+", text):
# #                 score = len(q_words & set(tokenize(sentence)))
# #                 if score > best_score:
# #                     best, best_score = (doc_id, sentence), score
# #         return "NOT_FOUND" if best is None else f"{best[1]}[{best[0]}]"


# # class MisleadingLLM:
# #     """Simulates a model that was tricked into inventing a number."""

# #     def generate(self, prompt, max_tokens=300):
# #         return "Refunds take 90 business days. [refund-2]"


# # ESCALATE = {
# #     "status": "escalate",
# #     "answer": "I'll connect you with a human agent.",
# #     "sources": [],
# # }


# # def numbers_in(text):
# #     return set(re.findall(r"\d+", text))


# # def validate(raw, hits):
# #     cited = set(re.findall(r"\[([^\]]+)\]", raw))
# #     if not cited or not cited <= {c["id"] for c, _ in hits}:
# #         return False, "citation missing or not from the retrieved context"
# #     body = re.sub(r"\[[^\]]+\]", "", raw)  # ignore the ids themselves
# #     context = " ".join(c["text"] for c, _ in hits)
# #     if numbers_in(body) - numbers_in(context):
# #         return False, "answer contains a number that is not in the context"
# #     return True, ""


# # def answer_question(question, retriever, llm, k=2, min_score=0.15):
# #     hits = retriever.search(question, k)
# #     if not hits or hits[0][1] < min_score:
# #         return {**ESCALATE, "reason": "no relevant document"}

# #     raw = llm.generate(build_prompt(question, hits))
# #     if raw.strip() == "NOT_FOUND":
# #         return {**ESCALATE, "reason": "model found no answer"}
# #     ok, reason = validate(raw, hits)
# #     if not ok:
# #         return {**ESCALATE, "reason": reason}
# #     return {
# #         "status": "answered",
# #         "answer": raw,
# #         "sources": sorted(set(re.findall(r"\[([^\]]+)\]", raw))),
# #     }


# # llm = ExtractiveLLM()
# # for q in ["How long is the password reset link valid?", "Who won the cricket match?"]:
# #     print(q, "->", answer_question(q, retriver, llm))


# # from __future__ import annotations

# # import re
# # from TF_IDF_retriever import tokenize


# # def build_prompt(question, hits):
# #     context_lines = []
# #     for chunk, score in hits:
# #         context_lines.append(
# #             f"[{chunk['id']}] Category: {chunk.get('category', 'general')}. "
# #             f"Question: {chunk.get('question', '')}. "
# #             f"Answer: {chunk.get('answer', chunk.get('text', ''))}"
# #         )
# #     context = "\n".join(context_lines)
# #     return (
# #         "Answer the customer's question using ONLY the knowledge-base context below. "
# #         "Use the answer field as the authoritative response where available. "
# #         "Do not invent policy details, amounts, deadlines, eligibility, or guarantees. "
# #         "Cite the record id in square brackets. "
# #         "If the context does not contain the answer, reply exactly: NOT_FOUND\n\n"
# #         f"<context>\n{context}\n</context>\n\nQuestion: {question}"
# #     )


# # class ExtractiveLLM:
# #     """
# #     Deterministic local baseline. It returns the best-matching dataset answer.
# #     Replace with a hosted LLM later if desired; the rest of the interface stays.
# #     """

# #     def generate(self, prompt, max_tokens=300):
# #         question = prompt.rsplit("Question:", 1)[1].strip()
# #         q_words = set(tokenize(question))
# #         candidates = re.findall(
# #             r"^\[([^\]]+)\]\s*Category:.*?Question:.*?Answer:\s*(.*)$",
# #             prompt,
# #             flags=re.M,
# #         )
# #         best_id, best_answer, best_score = None, None, 0
# #         for record_id, answer in candidates:
# #             answer = answer.strip()
# #             # Compare question words against the full record context.
# #             score = len(q_words & set(tokenize(answer)))
# #             if score > best_score:
# #                 best_id, best_answer, best_score = record_id, answer, score

# #         # Also match question wording from the retrieved record.
# #         if best_id is None:
# #             for record_id, answer in candidates:
# #                 if answer:
# #                     return f"{answer} [{record_id}]"
# #             return "NOT_FOUND"
# #         return f"{best_answer} [{best_id}]"


# # class MisleadingLLM:
# #     def generate(self, prompt, max_tokens=300):
# #         return "Refunds take 90 business days. [refund-2]"


# # ESCALATE = {
# #     "status": "escalate",
# #     "answer": "I couldn't verify that information in the available support records. I'll connect you with a human agent.",
# #     "sources": [],
# # }


# # def numbers_in(text):
# #     return set(re.findall(r"\d+", text))


# # def validate(raw, hits):
# #     cited = set(re.findall(r"\[([^\]]+)\]", raw))
# #     valid_ids = {chunk["id"] for chunk, _ in hits}
# #     if not cited or not cited <= valid_ids:
# #         return False, "citation missing or not from retrieved context"
# #     body = re.sub(r"\[[^\]]+\]", "", raw)
# #     context = " ".join(chunk.get("text", "") for chunk, _ in hits)
# #     if numbers_in(body) - numbers_in(context):
# #         return False, "answer contains a number that is not in retrieved context"
# #     return True, ""


# # def answer_question(question, retriever, llm, k=3, min_score=0.08):
# #     hits = retriever.search(question, k=k)
# #     if not hits or hits[0][1] < min_score:
# #         return {**ESCALATE, "reason": "no sufficiently relevant dataset record"}

# #     raw = llm.generate(build_prompt(question, hits))
# #     if raw.strip() == "NOT_FOUND":
# #         return {**ESCALATE, "reason": "answer not present in dataset context"}

# #     ok, reason = validate(raw, hits)
# #     if not ok:
# #         return {**ESCALATE, "reason": reason}

# #     citation_ids = sorted(set(re.findall(r"\[([^\]]+)\]", raw)))
# #     source_map = {chunk["id"]: chunk for chunk, _ in hits}
# #     sources = []
# #     for citation_id in citation_ids:
# #         chunk = source_map[citation_id]
# #         sources.append(
# #             {
# #                 "id": citation_id,
# #                 "source": chunk.get("source", "unknown"),
# #                 "category": chunk.get("category", "general"),
# #                 "score": round(
# #                     next(score for item, score in hits if item["id"] == citation_id), 4
# #                 ),
# #             }
# #         )

# #     return {"status": "answered", "answer": raw, "sources": sources, "reason": None}


# # llm = ExtractiveLLM()

# # if __name__ == "__main__":
# #     from TF_IDF_retriever import retriver

# #     for question in [
# #         "How do I reset my password?",
# #         "How can I track my order?",
# #         "How long does delivery take?",
# #         "Who won the cricket match?",
# #     ]:
# #         print(question, "->", answer_question(question, retriver, llm))


# """
# Build_Prompt.py
# Grounded Support Copilot - Prompt Builder and Extractive LLM

# Compatible with TF_IDF_retriever.py results containing:
# {
#     "text": "...",
#     "score": 0.46,
#     "source": "accounts.csv",
#     "row": 1,
#     "metadata": {
#         "id": "ACC001",
#         "category": "accounts",
#         "question": "How do I reset my password?",
#         "answer": "Use the Forgot Password option...",
#         "keywords": "password reset login",
#         "intent": "password_reset"
#     }
# }
# """

# import re
# from typing import Any

# # ============================================================
# # 1. TEXT TOKENIZATION
# # ============================================================

# STOP_WORDS = {
#     "a",
#     "an",
#     "the",
#     "is",
#     "are",
#     "was",
#     "were",
#     "do",
#     "does",
#     "did",
#     "can",
#     "could",
#     "would",
#     "should",
#     "will",
#     "what",
#     "when",
#     "where",
#     "who",
#     "why",
#     "how",
#     "which",
#     "i",
#     "we",
#     "you",
#     "they",
#     "he",
#     "she",
#     "it",
#     "my",
#     "your",
#     "our",
#     "their",
#     "me",
#     "us",
#     "to",
#     "of",
#     "in",
#     "on",
#     "at",
#     "for",
#     "from",
#     "and",
#     "or",
#     "but",
#     "with",
#     "about",
#     "please",
#     "tell",
#     "give",
#     "explain",
#     "is",
#     "be",
#     "been",
# }


# def tokenize(text: str) -> list[str]:
#     """Convert text into lowercase meaningful words."""

#     if not text:
#         return []

#     words = re.findall(r"[a-zA-Z0-9]+", str(text).lower())

#     return [word for word in words if word not in STOP_WORDS and len(word) > 1]


# # ============================================================
# # 2. NORMALIZE RETRIEVER RESULTS
# # ============================================================


# def normalize_hits(hits: list) -> list[dict]:
#     """
#     Convert dictionary-based or tuple-based retriever results
#     into one consistent dictionary format.
#     """

#     normalized = []

#     if not hits:
#         return normalized

#     for item in hits:

#         score = 0.0
#         chunk = {}

#         # Current retriever format:
#         # {"text": "...", "score": 0.4, "metadata": {...}}
#         if isinstance(item, dict):

#             metadata = item.get("metadata", {})

#             if not isinstance(metadata, dict):
#                 metadata = {}

#             chunk = {**item, **metadata}

#             score = item.get("score", metadata.get("score", 0.0))

#         # Older retriever format:
#         # (chunk, score)
#         elif isinstance(item, (tuple, list)) and len(item) >= 2:

#             raw_chunk = item[0]
#             score = item[1]

#             if isinstance(raw_chunk, dict):

#                 metadata = raw_chunk.get("metadata", {})

#                 if not isinstance(metadata, dict):
#                     metadata = {}

#                 chunk = {**raw_chunk, **metadata}

#             else:
#                 chunk = {"text": str(raw_chunk)}

#         else:
#             continue

#         try:
#             score = float(score)
#         except (TypeError, ValueError):
#             score = 0.0

#         # Extract record information.
#         record_id = chunk.get("id", "UNKNOWN")
#         category = chunk.get("category", "general")
#         question = chunk.get("question", "")
#         answer = chunk.get("answer", "")
#         keywords = chunk.get("keywords", "")
#         intent = chunk.get("intent", "")
#         source = chunk.get("source", "unknown")

#         # Fallback: use text if metadata answer is unavailable.
#         if not answer:
#             answer = chunk.get("text", "")

#         normalized.append(
#             {
#                 "id": str(record_id),
#                 "category": str(category),
#                 "question": str(question),
#                 "answer": str(answer),
#                 "keywords": str(keywords),
#                 "intent": str(intent),
#                 "source": str(source),
#                 "score": score,
#                 "text": str(chunk.get("text", "")),
#             }
#         )

#     normalized.sort(key=lambda x: x["score"], reverse=True)

#     return normalized


# # ============================================================
# # 3. GET ANSWER TEXT
# # ============================================================


# def get_chunk_text(chunk: dict) -> str:

#     return (chunk.get("answer") or chunk.get("text") or "").strip()


# # ============================================================
# # 4. BUILD PROMPT
# # ============================================================


# def build_prompt(question: str, hits: list) -> str:
#     """
#     Build a grounded prompt using retrieved knowledge-base records.
#     """

#     normalized_hits = normalize_hits(hits)

#     context_lines = []

#     for chunk in normalized_hits:

#         context_lines.append(
#             f"[{chunk['id']}]\n"
#             f"Category: {chunk['category']}\n"
#             f"Question: {chunk['question']}\n"
#             f"Answer: {chunk['answer']}\n"
#             f"Keywords: {chunk['keywords']}\n"
#         )

#     context = "\n".join(context_lines)

#     prompt = f"""
# You are a customer support assistant.

# Answer the user's question using ONLY the knowledge-base context.

# Rules:
# 1. Do not invent information.
# 2. Do not use outside knowledge.
# 3. If the context does not answer the question, escalate it.
# 4. Include the source record ID in square brackets.
# 5. Keep the answer simple and clear.

# KNOWLEDGE BASE CONTEXT:

# {context}

# USER QUESTION:

# {question}

# FINAL ANSWER:
# """

#     return prompt.strip()


# # ============================================================
# # 5. EXTRACTIVE LLM
# # ============================================================


# class ExtractiveLLM:
#     """
#     A simple extractive LLM replacement.

#     It returns the answer from the best matching knowledge-base
#     record instead of generating unsupported information.
#     """

#     def generate(self, prompt: str, max_tokens: int = 300) -> str:
#         """
#         Basic generate interface for compatibility.

#         The main answer_question() function uses generate_answer()
#         directly because it already has structured retrieval results.
#         """

#         return (
#             "I could not process the structured knowledge-base "
#             "records directly. Please use answer_question()."
#         )

#     def generate_answer(self, question, hits):

#         if not hits:
#             return "No relevant information found in the CSV files."

#         query_words = set(tokenize(question))

#         candidates = []

#         for chunk in hits:

#             # Extract information from CSV metadata
#             record_text = " ".join(
#                 [
#                     chunk.get("question", ""),
#                     chunk.get("keywords", ""),
#                     chunk.get("intent", ""),
#                     chunk.get("category", ""),
#                     chunk.get("answer", ""),
#                 ]
#             )

#         record_words = set(tokenize(record_text))

#         # Calculate keyword overlap
#         overlap = query_words.intersection(record_words)

#         overlap_score = len(overlap) / max(len(query_words), 1)

#         retrieval_score = chunk.get("score", 0.0)

#         final_score = 0.60 * retrieval_score + 0.40 * overlap_score

#         if overlap:
#             candidates.append({"chunk": chunk, "score": final_score})

#         if not candidates:
#             return (
#                 "I could not find a matching answer in the "
#                 "CSV knowledge base. I will escalate this to support."
#             )

#         # Sort all matching CSV records
#         candidates.sort(key=lambda x: x["score"], reverse=True)

#         # Select up to three different relevant records
#         selected = []
#         seen_answers = set()

#         for item in candidates:

#             chunk = item["chunk"]
#             answer = get_chunk_text(chunk)

#             if answer and answer.lower() not in seen_answers:

#                 selected.append(chunk)
#                 seen_answers.add(answer.lower())

#             if len(selected) == 3:
#                 break

#         # Return answers from actual CSV records
#         responses = []

#         for chunk in selected:

#             responses.append(f"- {get_chunk_text(chunk)} [{chunk['id']}]")

#         return (
#             "I found the following relevant information "
#             "in our support knowledge base:\n" + "\n".join(responses)
#         )


# # ============================================================
# # 6. RELEVANCE CHECK
# # ============================================================


# def is_relevant(question: str, chunk: dict, min_score: float = 0.15) -> bool:
#     """
#     Check whether the retrieved result is relevant enough.

#     The score threshold is a starting point based on your
#     current retrieval debug output. Tune it after testing.
#     """

#     score = chunk.get("score", 0.0)

#     if score < min_score:
#         return False

#     query_words = set(tokenize(question))

#     record_text = " ".join(
#         [
#             chunk.get("question", ""),
#             chunk.get("keywords", ""),
#             chunk.get("intent", ""),
#             chunk.get("category", ""),
#         ]
#     )

#     record_words = set(tokenize(record_text))

#     # Require at least one meaningful overlapping word.
#     if not query_words.intersection(record_words):
#         return False

#     return True


# # ============================================================
# # 7. ANSWER VALIDATION
# # ============================================================


# def validate_answer(answer: str, hits: list[dict]) -> bool:
#     """
#     Verify that the generated answer cites a retrieved record.
#     """

#     if not answer:
#         return False

#     cited_ids = set(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer))

#     valid_ids = {
#         chunk["id"] for chunk in hits if chunk.get("id") and chunk["id"] != "UNKNOWN"
#     }

#     if not cited_ids:
#         return False

#     return bool(cited_ids.intersection(valid_ids))


# # ============================================================
# # 8. MAIN ANSWER FUNCTION
# # ============================================================


# def answer_question(
#     question: str, retriever: Any, llm: Any, k: int = 3, min_score: float = 0.15
# ) -> dict:
#     """
#     Main function called by API_Serve.py.

#     Returns a dictionary containing:
#         answer
#         citations
#         confidence
#         escalated
#         retrieved_count
#     """

#     question = str(question).strip()

#     if not question:
#         return {
#             "answer": "Please enter a valid question.",
#             "citations": [],
#             "confidence": 0.0,
#             "escalated": True,
#             "retrieved_count": 0,
#         }

#     try:

#         # ----------------------------------------------------
#         # A. RETRIEVE KNOWLEDGE
#         # ----------------------------------------------------

#         raw_hits = retriever.search(question, k=k)

#         # ----------------------------------------------------
#         # B. NORMALIZE RESULTS
#         # ----------------------------------------------------

#         hits = normalize_hits(raw_hits)

#         if not hits:

#             return {
#                 "answer": (
#                     "I could not find relevant information in "
#                     "the knowledge base. I will escalate this "
#                     "question to the support team."
#                 ),
#                 "citations": [],
#                 "confidence": 0.0,
#                 "escalated": True,
#                 "retrieved_count": 0,
#             }

#         best = hits[0]

#         # ----------------------------------------------------
#         # C. CHECK RELEVANCE
#         # ----------------------------------------------------

#         if not is_relevant(question, best, min_score=min_score):

#             return {
#                 "answer": (
#                     "I could not find a sufficiently relevant "
#                     "answer in the knowledge base. I will "
#                     "escalate this question to the support team."
#                 ),
#                 "citations": [],
#                 "confidence": best["score"],
#                 "escalated": True,
#                 "retrieved_count": len(hits),
#             }

#         # ----------------------------------------------------
#         # D. BUILD PROMPT
#         # ----------------------------------------------------

#         prompt = build_prompt(question, hits)

#         # ----------------------------------------------------
#         # E. GENERATE ANSWER
#         # ----------------------------------------------------

#         if hasattr(llm, "generate_answer"):

#             answer = llm.generate_answer(question, hits)

#         else:

#             # Compatibility with other LLM implementations.
#             result = llm.generate(prompt)

#             if isinstance(result, dict):
#                 answer = result.get("answer", "")
#             else:
#                 answer = str(result)

#         answer = str(answer).strip()

#         # ----------------------------------------------------
#         # F. VALIDATE ANSWER
#         # ----------------------------------------------------

#         if not validate_answer(answer, hits):

#             return {
#                 "answer": (
#                     "I could not generate a verified answer "
#                     "from the knowledge base. I will escalate "
#                     "this question to the support team."
#                 ),
#                 "citations": [],
#                 "confidence": best["score"],
#                 "escalated": True,
#                 "retrieved_count": len(hits),
#             }

#         # ----------------------------------------------------
#         # G. EXTRACT CITATIONS
#         # ----------------------------------------------------

#         citations = list(set(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer)))

#         # ----------------------------------------------------
#         # H. RETURN FINAL RESULT
#         # ----------------------------------------------------

#         return {
#             "answer": answer,
#             "citations": citations,
#             "confidence": round(best["score"], 4),
#             "escalated": False,
#             "retrieved_count": len(hits),
#         }

#     except Exception as error:

#         print("ERROR inside answer_question():", repr(error))

#         return {
#             "answer": (
#                 "An internal error occurred while processing "
#                 "your question. Please contact the support team."
#             ),
#             "citations": [],
#             "confidence": 0.0,
#             "escalated": True,
#             "retrieved_count": 0,
#             "error": str(error),
#         }


# # ============================================================
# # 9. INITIALIZE LLM
# # ============================================================

# llm = ExtractiveLLM()


# # ============================================================
# # 10. LOCAL TESTING
# # ============================================================

# if __name__ == "__main__":

#     from TF_IDF_retriever import retriver

#     test_questions = [
#         "How do I reset my password?",
#         "How can I track my order?",
#         "How long does delivery take?",
#         "Who won the cricket match?",
#     ]

#     print("\n" + "=" * 60)
#     print("GROUNDED SUPPORT COPILOT - TESTING")
#     print("=" * 60)

#     for question in test_questions:

#         print("\nQUESTION:", question)

#         result = answer_question(
#             question=question, retriever=retriver, llm=llm, k=3, min_score=0.15
#         )

#         print("ANSWER:", result["answer"])
#         print("CITATIONS:", result["citations"])
#         print("CONFIDENCE:", result["confidence"])
#         print("ESCALATED:", result["escalated"])

#     print("\n" + "=" * 60)
#     print("TESTING COMPLETED")
#     print("=" * 60)


"""
Build_Prompt.py
Grounded Customer Support Copilot

Features:
1. Retrieves knowledge from CSV files through TF-IDF retriever.
2. Supports dictionary and tuple retrieval formats.
3. Returns multiple relevant CSV answers.
4. Removes duplicate answers.
5. Validates citation IDs.
6. Escalates unrelated questions.
"""

import re
import random
from typing import Any

# ============================================================
# 1. TOKENIZATION
# ============================================================

STOP_WORDS = {
    "a",
    "an",
    "the",
    "is",
    "are",
    "was",
    "were",
    "do",
    "does",
    "did",
    "can",
    "could",
    "would",
    "should",
    "will",
    "what",
    "when",
    "where",
    "who",
    "why",
    "how",
    "which",
    "i",
    "we",
    "you",
    "they",
    "he",
    "she",
    "it",
    "my",
    "your",
    "our",
    "their",
    "me",
    "us",
    "to",
    "of",
    "in",
    "on",
    "at",
    "for",
    "from",
    "and",
    "or",
    "but",
    "with",
    "about",
    "please",
    "tell",
    "give",
    "explain",
    "be",
    "been",
    "have",
    "has",
    "had",
}


def normalize_word(word: str) -> str:
    """Basic singular/plural normalization."""

    word = word.lower()

    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"

    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]

    return word


def tokenize(text: str) -> list:
    """Convert text into meaningful lowercase tokens."""

    if not text:
        return []

    words = re.findall(r"[a-zA-Z0-9]+", str(text).lower())

    return [
        normalize_word(word)
        for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]


# ============================================================
# 2. NORMALIZE RETRIEVER RESULTS
# ============================================================


def normalize_hits(hits: list) -> list:
    """
    Supports current retriever format:

    {
        "text": "...",
        "score": 0.45,
        "source": "payments.csv",
        "metadata": {
            "id": "PAY001",
            "category": "payments",
            "question": "...",
            "answer": "...",
            "keywords": "...",
            "intent": "..."
        }
    }

    Also supports older tuple format:
    (chunk, score)
    """

    normalized = []

    if not hits:
        return normalized

    for item in hits:

        chunk = {}
        score = 0.0

        if isinstance(item, dict):

            metadata = item.get("metadata", {})

            if not isinstance(metadata, dict):
                metadata = {}

            chunk = {**item, **metadata}

            score = item.get("score", metadata.get("score", 0.0))

        elif isinstance(item, (tuple, list)) and len(item) >= 2:

            raw_chunk = item[0]
            score = item[1]

            if isinstance(raw_chunk, dict):

                metadata = raw_chunk.get("metadata", {})

                if not isinstance(metadata, dict):
                    metadata = {}

                chunk = {**raw_chunk, **metadata}

            else:
                chunk = {"text": str(raw_chunk)}

        else:
            continue

        try:
            score = float(score)
        except (ValueError, TypeError):
            score = 0.0

        record = {
            "id": str(chunk.get("id", "UNKNOWN")),
            "category": str(chunk.get("category", "general")),
            "question": str(chunk.get("question", "")),
            "answer": str(chunk.get("answer", "")),
            "keywords": str(chunk.get("keywords", "")),
            "intent": str(chunk.get("intent", "")),
            "source": str(chunk.get("source", "unknown")),
            "text": str(chunk.get("text", "")),
            "score": score,
        }

        # Use text as a fallback when answer is unavailable.
        if not record["answer"]:
            record["answer"] = record["text"]

        normalized.append(record)

    normalized.sort(key=lambda item: item["score"], reverse=True)

    return normalized


# ============================================================
# 3. GET ANSWER TEXT
# ============================================================


def get_chunk_text(chunk: dict) -> str:

    return (chunk.get("answer") or chunk.get("text") or "").strip()


# ============================================================
# 4. BUILD PROMPT
# ============================================================


def build_prompt(question: str, hits: list) -> str:

    normalized_hits = normalize_hits(hits)

    context_lines = []

    for chunk in normalized_hits:

        context_lines.append(
            f"[{chunk['id']}]\n"
            f"Category: {chunk['category']}\n"
            f"Question: {chunk['question']}\n"
            f"Answer: {chunk['answer']}\n"
            f"Keywords: {chunk['keywords']}\n"
        )

    context = "\n".join(context_lines)

    return f"""
You are a customer support assistant.

Answer using only the knowledge-base information below.

Rules:
1. Never invent information.
2. Do not use outside knowledge.
3. Return relevant information only.
4. Include the original record ID in square brackets.
5. If no relevant information exists, escalate the question.

KNOWLEDGE BASE:

{context}

CUSTOMER QUESTION:

{question}

ANSWER:
""".strip()


# ============================================================
# 5. RELEVANCE SCORING
# ============================================================


def calculate_relevance(question: str, chunk: dict) -> float:

    query_words = set(tokenize(question))

    if not query_words:
        return 0.0

    record_text = " ".join(
        [
            chunk.get("question", ""),
            chunk.get("keywords", ""),
            chunk.get("intent", ""),
            chunk.get("category", ""),
            chunk.get("answer", ""),
        ]
    )

    record_words = set(tokenize(record_text))

    overlap = query_words.intersection(record_words)

    overlap_score = len(overlap) / len(query_words)

    retrieval_score = max(0.0, chunk.get("score", 0.0))

    # Boost a direct category match, such as payment/payments.
    category_words = set(tokenize(chunk.get("category", "")))

    category_match = bool(query_words.intersection(category_words))

    final_score = 0.65 * retrieval_score + 0.35 * overlap_score

    if category_match:
        final_score += 0.10

    return final_score


def is_relevant(question: str, chunk: dict, min_score: float = 0.10) -> bool:

    query_words = set(tokenize(question))

    record_text = " ".join(
        [
            chunk.get("question", ""),
            chunk.get("keywords", ""),
            chunk.get("intent", ""),
            chunk.get("category", ""),
            chunk.get("answer", ""),
        ]
    )

    record_words = set(tokenize(record_text))

    has_overlap = bool(query_words.intersection(record_words))

    final_score = calculate_relevance(question, chunk)

    return has_overlap and final_score >= min_score


# ============================================================
# 6. EXTRACTIVE LLM
# ============================================================


class ExtractiveLLM:
    """
    Returns answers directly from retrieved CSV records.

    Multiple matching records can be returned for one question.
    """

    def generate(self, prompt: str, max_tokens: int = 300):

        return "Use generate_answer() with structured " "knowledge-base records."

        # def generate_answer(self, question: str, hits: list, max_answers: int = 3) -> str:

        if not hits:
            return "No relevant information was found."

        candidates = []

        for chunk in hits:

            relevance = calculate_relevance(question, chunk)

            candidates.append({"chunk": chunk, "relevance": relevance})

        candidates.sort(key=lambda item: item["relevance"], reverse=True)

        selected = []
        seen_answers = set()
        seen_ids = set()

        for item in candidates:

            chunk = item["chunk"]

            answer = get_chunk_text(chunk)
            record_id = chunk.get("id", "UNKNOWN")

            if not answer:
                continue

            if record_id == "UNKNOWN":
                continue

            if answer.lower() in seen_answers:
                continue

            if record_id in seen_ids:
                continue

            selected.append(chunk)

            seen_answers.add(answer.lower())
            seen_ids.add(record_id)

            if len(selected) >= max_answers:
                break

        if not selected:
            return "No relevant answer was found in the CSV files."

        responses = []

        for chunk in selected:

            responses.append(f"- {get_chunk_text(chunk)} [{chunk['id']}]")

        return "\n".join(responses)

    def generate_answer(self, question: str, hits: list, max_answers: int = 5) -> str:

        if not hits:
            return "No relevant information was found."

        candidates = []

        for chunk in hits:

            relevance = calculate_relevance(question, chunk)

            candidates.append({"chunk": chunk, "relevance": relevance})

        # Sort by relevance
        candidates.sort(key=lambda item: item["relevance"], reverse=True)

        selected = []
        seen_answers = set()
        seen_ids = set()

        for item in candidates:

            chunk = item["chunk"]

            answer = get_chunk_text(chunk)
            record_id = chunk.get("id", "UNKNOWN")

            if not answer:
                continue

            if record_id == "UNKNOWN":
                continue

            normalized_answer = answer.strip().lower()

            if normalized_answer in seen_answers:
                continue

            if record_id in seen_ids:
                continue

            selected.append(
                {"answer": answer, "id": record_id, "relevance": item["relevance"]}
            )

            seen_answers.add(normalized_answer)
            seen_ids.add(record_id)

            if len(selected) >= max_answers:
                break

        if not selected:
            return "No relevant answer was found in the CSV files."

        # Randomly select ONE answer from the relevant candidates
        chosen = random.choice(selected)

        return f"{chosen['answer']} [{chosen['id']}]"


# ============================================================
# 7. VALIDATE ANSWER
# ============================================================


def validate_answer(answer: str, hits: list) -> bool:

    if not answer:
        return False

    cited_ids = set(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer))

    valid_ids = {chunk["id"] for chunk in hits if chunk.get("id") != "UNKNOWN"}

    if not cited_ids:
        return False

    # Every citation must belong to a retrieved record.
    return cited_ids.issubset(valid_ids)


# ============================================================
# 8. MAIN ANSWER FUNCTION
# ============================================================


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


# ============================================================
# 9. INITIALIZE LLM
# ============================================================

llm = ExtractiveLLM()


# ============================================================
# 10. LOCAL TESTING
# ============================================================

if __name__ == "__main__":

    from TF_IDF_retriever import retriver

    test_questions = [
        "I have an issue with my payment",
        "My payment failed",
        "Money deducted but order not placed",
        "My payment is still pending",
        "I was charged twice",
        "My refund has not arrived",
        "How do I reset my password?",
        "How can I track my order?",
        "Who won the cricket match?",
    ]

    print("\n" + "=" * 65)
    print("GROUNDED CUSTOMER SUPPORT COPILOT")
    print("=" * 65)

    for question in test_questions:

        print("\nQUESTION:")
        print(question)

        result = answer_question(
            question=question,
            retriever=retriver,
            llm=llm,
            k=10,
            min_score=0.10,
            max_answers=3,
        )

        print("\nANSWER:")
        print(result["answer"])

        print("\nCITATIONS:")
        print(result["citations"])

        print("\nCONFIDENCE:")
        print(result["confidence"])

        print("\nESCALATED:")
        print(result["escalated"])

        print("\nRETRIEVED RECORDS:")
        print(result["retrieved_count"])

        print("-" * 65)

    print("\nTESTING COMPLETED")
