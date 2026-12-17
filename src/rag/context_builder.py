
def build_context(retrieved_chunks):
    context_parts = []

    for rank, chunk in enumerate(retrieved_chunks, start=1):
        chunk_id = chunk.get("chunk_id", "unknown_source")
        text = chunk.get("text", "").strip()

        if not text:
            continue

        source_block = (
            f"SOURCE {rank}\n"
            f"Chunk ID: {chunk_id}\n"
            f"Content:\n{text}"
        )

        context_parts.append(source_block)

    context = "\n\n".join(context_parts)

    return context
