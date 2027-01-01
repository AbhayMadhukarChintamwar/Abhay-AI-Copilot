import re


def tokenize(text):

    if not isinstance(text, str):
        return []

    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
