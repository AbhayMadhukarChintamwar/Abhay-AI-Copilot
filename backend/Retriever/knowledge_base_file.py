from Backend.Retriever.knowledge_base_directory import get_knowledge_base_directory
from Backend.Retriever.load_csv import load_csv_knowledge_base
from Backend.Retriever.load_txt_markdown_file import load_text_knowledge_base
from Backend.Config.Retrieval_config import logger, SUPPORTED_EXTENSIONS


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
