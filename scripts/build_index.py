"""
Build FAISS index from cleaned chunks.
Uses sentence-transformers for embeddings and FAISS for vector search.
"""

import json
import os
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

CHUNKS_DIR = Path(os.getenv("DATA_CHUNKS", "data/chunks"))
INDEX_DIR = Path(os.getenv("INDEX_PATH", "index/faiss_index"))
METADATA_PATH = Path(os.getenv("METADATA_PATH", "index/metadata.json"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


def main():
    chunks_file = CHUNKS_DIR / "all_chunks.json"
    if not chunks_file.exists():
        print("No chunks found. Run clean_text.py first.")
        return

    with open(chunks_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    if not chunks:
        print("Chunks file is empty.")
        return

    print(f"Loading embedding model: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)

    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunks...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)
    embeddings = np.array(embeddings, dtype=np.float32)

    dim = embeddings.shape[1]
    print(f"Embedding dimension: {dim}")

    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(INDEX_DIR / "index.faiss"))

    metadata = []
    for i, chunk in enumerate(chunks):
        metadata.append({
            "id": chunk.get("id", f"chunk_{i}"),
            "text": chunk["text"],
            "source": chunk["source"],
            "title": chunk["title"],
            "category": chunk.get("category", ""),
        })

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"\nIndex saved: {INDEX_DIR / 'index.faiss'}")
    print(f"Metadata saved: {METADATA_PATH}")
    print(f"Total vectors: {index.ntotal}")


if __name__ == "__main__":
    main()
