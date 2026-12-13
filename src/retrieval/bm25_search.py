
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

BASE_DIR = Path(__file__).resolve().parents[2]
CHUNKS_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"
TOP_K = 5


def tokenize(text):
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

def load_documents():
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(f"Chunk file not found: {CHUNKS_FILE}")

    try:
        chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON file: {error}") from error

    if not isinstance(chunks, list) or not chunks:
        raise ValueError("No chunks found. Run the chunker first.")

    unique_chunks = []
    seen_ids = set()

    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue

        chunk_id = chunk.get("chunk_id")
        text = chunk.get("text")
        metadata = chunk.get("metadata", {})

        if not isinstance(chunk_id, str) or not chunk_id.strip():
            continue
        if not isinstance(text, str) or not text.strip():
            continue
        if not isinstance(metadata, dict):
            continue
        if chunk_id in seen_ids:
            continue

        seen_ids.add(chunk_id)
        unique_chunks.append(chunk)

    if not unique_chunks:
        raise ValueError("No valid document chunks found.")

    return unique_chunks

def build_bm25(chunks):
    if not chunks:
        raise ValueError("Cannot build BM25 with empty chunks.")

    corpus = [tokenize(chunk["text"]) for chunk in chunks]
    return BM25Okapi(corpus)
