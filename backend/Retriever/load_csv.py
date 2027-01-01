from pathlib import Path
import pandas as pd

from backend.Config.Retrieval_config import logger


def load_single_csv(file_path):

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
# LOAD ONE CSV OR ALL CSV FILES FROM A DIRECTORY
# ============================================================


def load_knowledge_base(path):

    path = Path(path).resolve()

    if not path.exists():

        raise FileNotFoundError(f"Knowledge base path does not exist: {path}")

    # Single CSV file
    if path.is_file():

        if path.suffix.lower() != ".csv":

            raise ValueError(f"Unsupported file type: {path.suffix}")

        return load_single_csv(path)

    # Directory containing CSV files
    if path.is_dir():

        csv_files = sorted(path.glob("*.csv"))

        if not csv_files:

            raise FileNotFoundError(f"No CSV files found in: {path}")

        all_documents = []

        successful_files = 0
        failed_files = []

        for csv_file in csv_files:

            try:

                documents = load_single_csv(csv_file)

                all_documents.extend(documents)

                successful_files += 1

            except Exception as error:

                failed_files.append((csv_file.name, str(error)))

                logger.exception("Failed to load CSV: %s", csv_file.name)

        logger.info(
            "CSV loading completed. Files: %s/%s, Documents: %s",
            successful_files,
            len(csv_files),
            len(all_documents),
        )

        if failed_files:

            logger.warning("Failed CSV files: %s", failed_files)

        if not all_documents:

            raise ValueError(f"No documents could be loaded from: {path}")

        return all_documents


# Backward compatibility
load_csv_knowledge_base = load_knowledge_base
