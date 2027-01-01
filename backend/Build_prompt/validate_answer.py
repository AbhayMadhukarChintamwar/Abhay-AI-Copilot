import re


def validate_answer(answer: str, hits: list) -> bool:

    if not answer:
        return False

    cited_ids = set(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer))

    valid_ids = {chunk["id"] for chunk in hits if chunk.get("id") != "UNKNOWN"}

    if not cited_ids:
        return False

    # Every citation must belong to a retrieved record.
    return cited_ids.issubset(valid_ids)
