import re
from pathlib import Path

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
