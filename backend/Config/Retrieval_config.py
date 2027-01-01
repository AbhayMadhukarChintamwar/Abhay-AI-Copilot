from pathlib import Path
import logging

# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Knowledge base directory
KNOWLEDGE_BASE_DIR = BASE_DIR / "backend" / "datasets"

# Logger
logger = logging.getLogger("GroundedSupportCopilot")
