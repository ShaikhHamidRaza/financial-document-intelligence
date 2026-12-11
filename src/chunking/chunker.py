import hashlib
import json
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "processed" / "apple_10k_clean.txt"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

def generate_chunk_id(index, text):
    """Build a deterministic ID using the chunk index and content hash."""
    text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
    return f"apple_{index}_{text_hash}"

def create_chunks(text):
    """Split filing text into overlapping chunks along natural boundaries."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],)
    return splitter.split_text(text)

def add_metadata(chunks):
    """Attach IDs and source metadata to each raw text chunk."""
    return [{
            "chunk_id": generate_chunk_id(index, chunk),
            "text": chunk,
            "metadata": {
                "company": "Apple",
                "source": "apple_10k",
                "chunk_index": index,
                "chunking_method": "recursive_character",
                "chunk_size": len(chunk),},}
        for index, chunk in enumerate(chunks) ]
