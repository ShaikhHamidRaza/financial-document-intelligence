
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

BASE_DIR = Path(__file__).resolve().parents[2]
CHUNKS_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"
TOP_K = 5


def tokenize(text):
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
