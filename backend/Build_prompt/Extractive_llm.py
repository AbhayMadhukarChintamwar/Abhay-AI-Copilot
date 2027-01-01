import random
from backend.Build_prompt.tokenizer import tokenize
from backend.Build_prompt.relevance_scoring import calculate_relevance
from backend.Build_prompt.Normalize_retriever import get_chunk_text


class ExtractiveLLM:
    """
    Returns answers directly from retrieved CSV records.

    Multiple matching records can be returned for one question.
    """

    def generate(self, prompt: str, max_tokens: int = 300):

        return "Use generate_answer() with structured " "knowledge-base records."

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


llm = ExtractiveLLM()
