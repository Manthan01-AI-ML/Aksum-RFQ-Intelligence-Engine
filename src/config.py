# config.py
# configuration settings for the rfq engine

import os
from dotenv import load_dotenv

# load environment variables
load_dotenv()

# api key for gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# model names
GEMINI_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "models/embedding-001"

# file paths - using absolute paths to avoid issues
import pathlib
BASE_DIR = pathlib.Path(__file__).parent.parent

VENDOR_FILE = str(BASE_DIR / "data" / "vendors.json")
FAISS_INDEX_FILE = str(BASE_DIR / "data" / "vendor_index.faiss")
FAISS_MAPPING_FILE = str(BASE_DIR / "data" / "vendor_mapping.json")
QUEUE_FILE = str(BASE_DIR / "data" / "rfq_queue.json")

# matching weights
WEIGHTS = {
    "semantic": 0.35,
    "region": 0.25,
    "material": 0.25,
    "reliability": 0.15
}

# how many vendors to return
DEFAULT_TOP_K = 5

# token limits to save api costs
MAX_TOKENS = 150