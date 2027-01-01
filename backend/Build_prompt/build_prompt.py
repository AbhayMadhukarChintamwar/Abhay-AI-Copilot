from backend.Build_prompt.Normalize_retriever import normalize_hits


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
