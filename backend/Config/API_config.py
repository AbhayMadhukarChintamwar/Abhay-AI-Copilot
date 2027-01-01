from pathlib import Path as FilePath
import logging

# Project root
BASE_DIR = FilePath(__file__).resolve().parents[2]

# Logs directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Log file
LOG_FILE = LOG_DIR / "support_logs.jsonl"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler()],
    force=True,
)

logger = logging.getLogger("GroundedSupportCopilot")
