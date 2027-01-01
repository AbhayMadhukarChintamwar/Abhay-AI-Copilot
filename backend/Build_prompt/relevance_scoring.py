from backend.Build_prompt.tokenizer import tokenize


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
