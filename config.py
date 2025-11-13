# scripts/config.py

import logging
import os
from pathlib import Path
from dotenv import load_dotenv

# ─── Project paths ──────────────────────────────────────────────────────────────
# Project root = one level up from this scripts/ folder
ROOT = Path(__file__).parent.parent

# Path to your .env
ENV_PATH = ROOT / "scripts" / "env"
load_dotenv(ENV_PATH)

# Path to system prompt
SYSTEM_PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"
SYSTEM_PROMPT = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

# Input / output files
DATA_CSV   = ROOT / "data" / "consumer_reviews_clothing.csv"
OUTPUT_CSV = ROOT / "reports" / "consumer_quotes.csv"
BAD_LOG    = ROOT / "bad_batches.log"

# ─── OpenAI API Key ─────────────────────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError(f"OPENAI_API_KEY not set in {ENV_PATH!r}")

# ─── Logging configuration ──────────────────────────────────────────────────────
logging.basicConfig(
    filename=str(BAD_LOG),
    filemode="a",
    level=logging.ERROR,
    format="%(asctime)s %(levelname)s: %(message)s",
)
