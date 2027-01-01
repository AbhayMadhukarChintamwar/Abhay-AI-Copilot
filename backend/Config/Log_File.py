import json
from pathlib import Path
from backend.Config.API_config import LOG_FILE, logger


def save_log(log_entry):

    try:

        with LOG_FILE.open("a", encoding="utf-8") as file:

            file.write(json.dumps(log_entry, ensure_ascii=False, default=str) + "\n")

    except Exception:

        logger.exception("Unable to save API log")
