# # import re
# # import math
# # import numpy as np
# # from collections import Counter

# # KB = [
# #     {
# #         "id": "refund-1",
# #         "text": "Items can be returned within 30 days of delivery for a full refund. The item must be unused and in its original packaging.",
# #     },
# #     {
# #         "id": "refund-2",
# #         "text": "Refunds are sent to the original payment method within 5 to 7 business days after we receive the returned item.",
# #     },
# #     {
# #         "id": "shipping-1",
# #         "text": "Standard delivery takes 3 to 5 business days within India. Express delivery takes 1 to 2 business days and costs 150 rupees extra.",
# #     },
# #     {
# #         "id": "shipping-2",
# #         "text": "We currently do not ship outside India. International shipping is planned for next year.",
# #     },
# #     {
# #         "id": "account-1",
# #         "text": "To reset your password, click Forgot password on the login page and enter your registered email. The reset link is valid for 15 minutes.",
# #     },
# #     {
# #         "id": "warranty-1",
# #         "text": "All electronics carry a 12 month warranty against manufacturing defects. Damage caused by water or drops is not covered.",
# #     },
# #     {
# #         "id": "privacy-1",
# #         "text": "We never share your personal data with third parties for advertising. You can request deletion of your data by emailing the privacy team.",
# #     },
# # ]
# # STOPWORDS = {
# #     "a",
# #     "an",
# #     "the",
# #     "is",
# #     "are",
# #     "to",
# #     "of",
# #     "in",
# #     "on",
# #     "for",
# #     "and",
# #     "or",
# #     "do",
# #     "does",
# #     "i",
# #     "my",
# #     "me",
# #     "we",
# #     "you",
# #     "your",
# #     "how",
# #     "what",
# #     "can",
# #     "it",
# #     "be",
# #     "by",
# #     "with",
# #     "at",
# #     "if",
# #     "will",
# #     "when",
# #     "this",
# #     "that",
# # }


# # def stem(word):
# #     for suffix in ("ing", "ed", "es", "s"):
# #         if word.endswith(suffix) and len(word) - len(suffix) >= 3:
# #             return word[: -len(suffix)]
# #     return word


# # def tokenize(text):
# #     return [
# #         stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS
# #     ]


# # class TfidfRetriver:
# #     def __init__(self, chunks):
# #         self.chunks = chunks
# #         docs = [tokenize(c["text"]) for c in chunks]
# #         self.vocab = {w: i for i, w in enumerate(sorted({w for d in docs for w in d}))}
# #         df = Counter(
# #             w for d in docs for w in set(d)
# #         )  # in how many chunks does each word occur?
# #         n = len(docs)
# #         self.idf = np.zeros(len(self.vocab))
# #         for w, i in self.vocab.items():
# #             self.idf[i] = (
# #                 math.log((1 + n) / (1 + df[w])) + 1
# #             )  # rare worfs get a higher weight
# #             self.matrix = np.array([self._vector(d) for d in docs])

# #     def _vector(self, tokens):
# #         v = np.zeros(len(self.vocab))
# #         for w, count in Counter(tokens).items():
# #             if w in self.vocab:
# #                 v[self.vocab[w]] = count * self.idf[self.vocab[w]]
# #         norm = np.linalg.norm(v)  # unit length: dot product = cosine
# #         return v / norm if norm else v

# #     def search(self, query, k=2):
# #         scores = self.matrix @ self._vector(tokenize(query))
# #         order = np.argsort(scores)[::-1][:k]
# #         return [(self.chunks[i], float(scores[i])) for i in order if scores[i] > 0]


# # retriver = TfidfRetriver(KB)
# # print(
# #     "tokens of 'Items can be returned within 30 days':",
# #     tokenize("Items can be returned within 30 days"),
# # )
# # for q in [
# #     "How long do I have to return something?",
# #     "I forgot my password",
# #     "Who won the cricket match?",
# # ]:
# #     print((q, "->", [(c["id"], round(s, 2)) for c, s in retriver.search(q)]))


# from __future__ import annotations

# import re
# import math
# from collections import Counter
# from pathlib import Path

# import numpy as np
# import pandas as pd

# DATASET_DIR = Path(__file__).resolve().parent / "datasets"
# SUPPORTED_TABLES = {".csv", ".xlsx", ".xls"}

# STOPWORDS = {
#     "a",
#     "an",
#     "the",
#     "is",
#     "are",
#     "to",
#     "of",
#     "in",
#     "on",
#     "for",
#     "and",
#     "or",
#     "do",
#     "does",
#     "i",
#     "my",
#     "me",
#     "we",
#     "you",
#     "your",
#     "how",
#     "what",
#     "can",
#     "it",
#     "be",
#     "by",
#     "with",
#     "at",
#     "if",
#     "will",
#     "when",
#     "this",
#     "that",
#     "please",
#     "could",
#     "would",
# }


# def stem(word: str) -> str:
#     # Lightweight suffix normalization; intentionally dependency-free.
#     for suffix in ("ing", "ed", "es", "s"):
#         if word.endswith(suffix) and len(word) - len(suffix) >= 3:
#             return word[: -len(suffix)]
#     return word


# def tokenize(text: str) -> list[str]:
#     return [
#         stem(w)
#         for w in re.findall(r"[a-z0-9]+", str(text).lower())
#         if w not in STOPWORDS
#     ]


# def load_csv_knowledge_base(dataset_dir: Path = DATASET_DIR) -> list[dict]:
#     """
#     Read all CSV/Excel knowledge-base tables.
#     Expected columns in the supplied files:
#     id, category, question, answer, keywords, intent.
#     Additional columns are included automatically.
#     """
#     chunks = []
#     if not dataset_dir.exists():
#         raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")

#     files = sorted(
#         p
#         for p in dataset_dir.iterdir()
#         if p.is_file() and p.suffix.lower() in SUPPORTED_TABLES
#     )
#     if not files:
#         raise FileNotFoundError(
#             f"No CSV/Excel knowledge-base files found in {dataset_dir}"
#         )

#     seen_ids = set()
#     for file_path in files:
#         if file_path.suffix.lower() == ".csv":
#             df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
#         else:
#             df = pd.read_excel(file_path, dtype=str).fillna("")

#         df.columns = [str(c).strip().lower() for c in df.columns]
#         for row_number, row in df.iterrows():
#             data = {
#                 str(k).strip().lower(): str(v).strip()
#                 for k, v in row.to_dict().items()
#                 if str(v).strip()
#             }
#             if not data:
#                 continue

#             doc_id = data.get("id") or f"{file_path.stem}-{row_number + 1}"
#             # Avoid collisions if two files happen to reuse an id.
#             unique_id = doc_id
#             if unique_id in seen_ids:
#                 unique_id = f"{file_path.stem}:{doc_id}"
#             seen_ids.add(unique_id)

#             question = data.get("question", "")
#             answer = data.get("answer", "")
#             category = data.get("category", file_path.stem)
#             keywords = data.get("keywords", "")
#             intent = data.get("intent", "")

#             # The searchable text includes both the customer question and
#             # answer, so queries can match either wording or the response.
#             searchable = (
#                 f"Category: {category}. "
#                 f"Customer question: {question}. "
#                 f"Answer: {answer}. "
#                 f"Keywords: {keywords}. "
#                 f"Intent: {intent}."
#             )
#             chunks.append(
#                 {
#                     "id": unique_id,
#                     "text": searchable,
#                     "question": question,
#                     "answer": answer,
#                     "category": category,
#                     "source": file_path.name,
#                     "metadata": data,
#                 }
#             )

#     if not chunks:
#         raise ValueError(
#             "The dataset files were found, but no non-empty rows were loaded."
#         )
#     return chunks


# class TfidfRetriver:
#     """
#     Hybrid sparse/dense retriever with a stable legacy interface:
#         search(query, k) -> [(chunk_dict, score), ...]
#     TF-IDF is always enabled. Sentence-transformer dense search is enabled
#     when the optional package/model is available.
#     """

#     def __init__(self, chunks, use_dense=True):
#         if not chunks:
#             raise ValueError("Cannot create retriever from an empty knowledge base.")
#         self.chunks = chunks
#         self.docs = [tokenize(c["text"]) for c in chunks]
#         self.vocab = {
#             w: i for i, w in enumerate(sorted({w for d in self.docs for w in d}))
#         }
#         if not self.vocab:
#             raise ValueError("No searchable terms were found in the datasets.")

#         df = Counter(w for doc in self.docs for w in set(doc))
#         n = len(self.docs)
#         self.idf = np.zeros(len(self.vocab), dtype=float)
#         for word, index in self.vocab.items():
#             self.idf[index] = math.log((1 + n) / (1 + df[word])) + 1

#         self.matrix = np.array([self._vector(doc) for doc in self.docs])
#         self.embedder = None
#         self.embeddings = None
#         self.dense_enabled = False

#         if use_dense:
#             try:
#                 from sentence_transformers import SentenceTransformer

#                 self.embedder = SentenceTransformer(
#                     "sentence-transformers/all-MiniLM-L6-v2"
#                 )
#                 self.embeddings = self.embedder.encode(
#                     [c["text"] for c in chunks],
#                     normalize_embeddings=True,
#                     show_progress_bar=False,
#                 )
#                 self.dense_enabled = True
#             except Exception as exc:
#                 # Offline/no-model environments still work in sparse mode.
#                 print(f"[Retriever] Dense embeddings disabled: {exc}")

#     def _vector(self, tokens):
#         vector = np.zeros(len(self.vocab), dtype=float)
#         for word, count in Counter(tokens).items():
#             if word in self.vocab:
#                 vector[self.vocab[word]] = count * self.idf[self.vocab[word]]
#         norm = np.linalg.norm(vector)
#         return vector / norm if norm else vector

#     def search(self, query, k=2):
#         query_vector = self._vector(tokenize(query))
#         sparse_scores = self.matrix @ query_vector

#         if self.dense_enabled and self.embedder is not None:
#             query_embedding = self.embedder.encode(
#                 [query], normalize_embeddings=True, show_progress_bar=False
#             )[0]
#             dense_scores = np.asarray(self.embeddings @ query_embedding).ravel()
#             dense_scores = np.clip((dense_scores + 1.0) / 2.0, 0.0, 1.0)
#             # Weighted hybrid score: 50% lexical + 50% semantic.
#             scores = 0.5 * np.clip(sparse_scores, 0.0, 1.0) + 0.5 * dense_scores
#         else:
#             scores = sparse_scores

#         order = np.argsort(scores)[::-1][:k]
#         return [
#             (self.chunks[int(i)], float(scores[int(i)]))
#             for i in order
#             if scores[int(i)] > 0
#         ]


# def build_retriever():
#     chunks = load_csv_knowledge_base()
#     retriever = TfidfRetriver(chunks)
#     print(
#         f"[Retriever] Loaded {len(chunks)} records from {len(set(c['source'] for c in chunks))} files. "
#         f"Dense enabled: {retriever.dense_enabled}"
#     )
#     return retriever


# retriver = build_retriever()

# if __name__ == "__main__":
#     print("\nLoaded records by source:")
#     for source in sorted(set(c["source"] for c in retriver.chunks)):
#         count = sum(c["source"] == source for c in retriver.chunks)
#         print(f" - {source}: {count}")
#     for question in [
#         "How do I reset my password?",
#         "How can I track my order?",
#         "What if my payment fails?",
#         "Who won the cricket match?",
#     ]:
#         print(
#             question,
#             "=>",
#             [
#                 (doc["id"], round(score, 3))
#                 for doc, score in retriver.search(question, k=3)
#             ],
#         )


import re
import logging
from pathlib import Path

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_BASE_DIR = BASE_DIR / "datasets"

SUPPORTED_EXTENSIONS = {".csv", ".txt", ".md"}

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

logger = logging.getLogger(__name__)


# ============================================================
# 2. TOKENIZER
# ============================================================


def tokenize(text):

    if not isinstance(text, str):
        return []

    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


# ============================================================
# 3. FIND KNOWLEDGE BASE DIRECTORY
# ============================================================


def get_knowledge_base_directory(folder_path=None):

    if folder_path is not None:

        folder_path = Path(folder_path)

        if not folder_path.is_absolute():
            folder_path = BASE_DIR / folder_path

        if not folder_path.is_dir():
            raise FileNotFoundError(f"Knowledge base folder not found: {folder_path}")

        return folder_path

    if KNOWLEDGE_BASE_DIR.is_dir():
        return KNOWLEDGE_BASE_DIR

    logger.warning("knowledge_base folder not found. " "Using project directory.")

    return BASE_DIR


# ============================================================
# 4. LOAD CSV KNOWLEDGE BASE
# ============================================================


def load_csv_knowledge_base(file_path):

    file_path = Path(file_path)

    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin-1"]

    df = None
    last_error = None

    for encoding in encodings:

        try:

            df = pd.read_csv(
                file_path,
                encoding=encoding,
                sep=None,
                engine="python",
                on_bad_lines="warn",
            )

            break

        except Exception as error:

            last_error = error

    if df is None:

        raise ValueError(f"Unable to load {file_path.name}: {last_error}")

    # Clean column names
    df.columns = [str(column).strip().lower() for column in df.columns]

    documents = []

    for index, row in df.iterrows():

        metadata = {}
        fields = []

        for column, value in row.items():

            if pd.isna(value):

                metadata[column] = ""
                continue

            value = str(value).strip()

            metadata[column] = value

            if value and value.lower() != "nan":

                fields.append(f"{column}: {value}")

        if fields:

            documents.append(
                {
                    "text": " | ".join(fields),
                    "source": file_path.name,
                    "row": int(index) + 1,
                    "metadata": metadata,
                }
            )

    logger.info("Loaded %s rows from %s", len(documents), file_path.name)

    return documents


# ============================================================
# 5. LOAD TXT / MARKDOWN FILES
# ============================================================


def load_text_knowledge_base(file_path, chunk_size=500, overlap=100):

    file_path = Path(file_path)

    text = file_path.read_text(encoding="utf-8", errors="replace")

    words = text.split()

    documents = []

    step = max(1, chunk_size - overlap)

    for start in range(0, len(words), step):

        chunk = " ".join(words[start : start + chunk_size])

        if chunk.strip():

            documents.append(
                {"text": chunk, "source": file_path.name, "row": None, "metadata": {}}
            )

    logger.info("Loaded %s chunks from %s", len(documents), file_path.name)

    return documents


# ============================================================
# 6. LOAD COMPLETE KNOWLEDGE BASE
# ============================================================


def load_knowledge_base(folder_path=None):

    folder_path = get_knowledge_base_directory(folder_path)

    all_documents = []

    for file_path in sorted(folder_path.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:

            if file_path.suffix.lower() == ".csv":

                documents = load_csv_knowledge_base(file_path)

            else:

                documents = load_text_knowledge_base(file_path)

            all_documents.extend(documents)

        except Exception as error:

            logger.exception("Failed to load %s: %s", file_path.name, error)

    if not all_documents:

        raise ValueError(f"No documents loaded from {folder_path}")

    return all_documents


# ============================================================
# 7. TF-IDF RETRIEVER CLASS
# ============================================================


class TfidfRetriever:

    def __init__(self, chunks=None, dense_enabled=False, **kwargs):

        # Knowledge base
        self.chunks = list(chunks) if chunks is not None else []

        # Dense retrieval compatibility
        self.dense_enabled = dense_enabled

        # Dense model placeholders
        self.dense_model = None
        self.dense_embeddings = None

        # TF-IDF configuration
        self.vectorizer = TfidfVectorizer(
            tokenizer=tokenize,
            token_pattern=None,
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
        )

        self.tfidf_matrix = None

        if self.chunks:
            self.fit()

    # --------------------------------------------------
    # FIT
    # --------------------------------------------------

    def fit(self):

        if not self.chunks:
            raise ValueError("Knowledge base is empty.")

        texts = [chunk["text"] for chunk in self.chunks]

        self.tfidf_matrix = self.vectorizer.fit_transform(texts)

    # --------------------------------------------------
    # ADD DOCUMENTS
    # --------------------------------------------------

    def add_documents(self, documents):

        if not documents:
            return

        self.chunks.extend(documents)

        self.fit()

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    def search(self, query, k=3):

        if not isinstance(query, str) or not query.strip():
            return []

        if not self.chunks or self.tfidf_matrix is None:
            return []

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(query_vector, self.tfidf_matrix).flatten()

        top_indices = scores.argsort()[::-1][:k]

        results = []

        for index in top_indices:

            score = float(scores[index])

            if score <= 0:
                continue

            document = self.chunks[index]

            results.append(
                {
                    "text": document["text"],
                    "score": score,
                    "source": document.get("source", "Unknown"),
                    "row": document.get("row"),
                    "metadata": document.get("metadata", {}),
                }
            )

        return results


# ============================================================
# 8. BUILD RETRIEVER FUNCTION
# ============================================================


def build_retriever(folder_path=None):
    """
    Load knowledge base and create a TF-IDF retriever.
    """

    documents = load_knowledge_base(folder_path)

    retriever = TfidfRetriever(chunks=documents)

    return retriever


# ============================================================
# 9. INITIALIZE GLOBAL RETRIEVER
# ============================================================


def initialize_retriever():

    return build_retriever()


# Global variables used by other project files
retriver = initialize_retriever()

# Backward-compatible alias
retriever = retriver

chunks = retriver.chunks


# ============================================================
# 10. TESTING
# ============================================================

if __name__ == "__main__":

    test_questions = [
        "How long is the password reset link valid?",
        "How can I check my refund status?",
        "How can I update my account details?",
        "What is the return policy?",
        "How can I contact customer support?",
    ]

    for question in test_questions:

        print("\n" + "=" * 70)

        print("QUESTION:", question)

        results = retriver.search(question, k=3)

        if not results:

            print("No matching documents found.")

        for index, result in enumerate(results, start=1):

            print(f"\nRESULT {index}")

            print("Score:", round(result["score"], 4))

            print("Source:", result["source"])

            print("Text:", result["text"])
