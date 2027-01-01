from zipfile import Path
from Backend.Config.Retrieval_config import logger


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
