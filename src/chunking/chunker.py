import hashlib
import json
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data" / "processed" / "apple_10k_clean.txt"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100