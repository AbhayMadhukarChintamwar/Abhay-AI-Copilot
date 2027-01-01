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


def get_chunk_text(chunk: dict) -> str:

    return (chunk.get("answer") or chunk.get("text") or "").strip()
