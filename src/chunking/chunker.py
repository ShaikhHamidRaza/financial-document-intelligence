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


def validate_chunks(chunks):
    """Validate generated chunks before saving."""
    if not chunks:
        raise ValueError("No chunks were generated.")

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]
    texts = [chunk["text"] for chunk in chunks]
    empty_count = sum(1 for text in texts if not text.strip())
    duplicate_ids = len(chunk_ids) != len(set(chunk_ids))
    duplicate_texts = len(texts) != len(set(texts))
    oversized_count = sum(
        1 for text in texts if len(text) > CHUNK_SIZE)
    
    print(f"Total chunks: {len(chunks)}")
    print(f"Empty chunks: {empty_count}")
    print(f"Oversized chunks: {oversized_count}")
    print(f"Duplicate IDs: {duplicate_ids}")
    print(f"Duplicate texts: {duplicate_texts}")

    if empty_count or duplicate_ids or oversized_count:
        raise ValueError("Chunk validation failed.")
    print("Chunk validation passed.")


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")
    text = INPUT_FILE.read_text(encoding="utf-8")
    raw_chunks = create_chunks(text)
    chunk_data = add_metadata(raw_chunks)
    validate_chunks(chunk_data)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(chunk_data, indent=4, ensure_ascii=False),
        encoding="utf-8",)
    print(f"Saved {len(chunk_data)} chunks to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
