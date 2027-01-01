from zipfile import Path
from backend.Config.Retrieval_config import BASE_DIR, KNOWLEDGE_BASE_DIR, logger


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
