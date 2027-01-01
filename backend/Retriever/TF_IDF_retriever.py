from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.Config.Retrieval_config import KNOWLEDGE_BASE_DIR, logger
from backend.Retriever.load_csv import load_knowledge_base
from backend.Retriever.tokenizer import tokenize


class TfidfRetriever:

    def __init__(self, chunks=None, dense_enabled=False, **kwargs):

        self.chunks = list(chunks) if chunks is not None else []
        self.dense_enabled = dense_enabled

        self.dense_model = None
        self.dense_embeddings = None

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

        texts = [str(chunk["text"]) for chunk in self.chunks if chunk.get("text")]

        if not texts:
            raise ValueError("No valid text documents found.")

        self.tfidf_matrix = self.vectorizer.fit_transform(texts)

        logger.info("TF-IDF fitted successfully on %s documents.", len(texts))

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
# BUILD RETRIEVER
# ============================================================


def build_retriever(folder_path=None):

    if folder_path is None:
        folder_path = KNOWLEDGE_BASE_DIR

    folder_path = Path(folder_path).resolve()

    if not folder_path.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {folder_path}")

    if not folder_path.is_dir():
        raise NotADirectoryError(
            f"Expected a directory containing CSV files: {folder_path}"
        )

    logger.info("Loading knowledge base from: %s", folder_path)

    documents = load_knowledge_base(folder_path)

    if not documents:
        raise ValueError(f"No documents were loaded from: {folder_path}")

    logger.info("Loaded %s knowledge-base documents.", len(documents))

    return TfidfRetriever(chunks=documents, dense_enabled=False)


# ============================================================
# INITIALIZE GLOBAL RETRIEVER
# ============================================================


def initialize_retriever():

    return build_retriever(KNOWLEDGE_BASE_DIR)


# Global retriever
retriver = initialize_retriever()

# Backward-compatible alias
retriever = retriver

chunks = retriver.chunks


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    test_questions = [
        "How long is the password reset link valid?",
        "How can I check my refund status?",
        "How can I update my account details?",
        "What is the return policy?",
        "How can I contact customer support?",
    ]

    print("\nTotal documents:", len(chunks))

    for question in test_questions:

        print("\n" + "=" * 70)
        print("QUESTION:", question)

        results = retriver.search(question, k=3)

        if not results:
            print("No matching documents found.")
            continue

        for index, result in enumerate(results, start=1):

            print(f"\nRESULT {index}")
            print("Score:", round(result["score"], 4))
            print("Source:", result["source"])
            print("Text:", result["text"])
