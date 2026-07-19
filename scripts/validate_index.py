"""
Validate the FAISS index: check vector count matches metadata,
test a sample query, and report stats.
"""

import json
import os
from pathlib import Path

import faiss
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

INDEX_DIR = Path(os.getenv("INDEX_PATH", "index/faiss_index"))
METADATA_PATH = Path(os.getenv("METADATA_PATH", "index/metadata.json"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


def main():
    # Check files exist
    index_file = INDEX_DIR / "index.faiss"
    if not index_file.exists():
        print("ERROR: index.faiss not found. Run build_index.py first.")
        return

    if not METADATA_PATH.exists():
        print("ERROR: metadata.json not found. Run build_index.py first.")
        return

    # Load index
    index = faiss.read_index(str(index_file))
    print(f"FAISS index loaded: {index.ntotal} vectors, dimension={index.d}")

    # Load metadata
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)
    print(f"Metadata entries: {len(metadata)}")

    # Check count match
    if index.ntotal != len(metadata):
        print("ERROR: Vector count != metadata count!")
        print(f"  Vectors: {index.ntotal}, Metadata: {len(metadata)}")
    else:
        print("OK: Vector count matches metadata count")

    # Sample query test
    print("\nRunning sample query...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    query = "Quelles sont les missions de l'ONSSA ?"
    q_embed = model.encode([query])
    q_embed = np.array(q_embed, dtype=np.float32)

    k = 3
    distances, indices = index.search(q_embed, k)

    print(f"Query: '{query}'")
    print(f"Top {k} results:")
    for rank, (idx, dist) in enumerate(zip(indices[0], distances[0]), 1):
        if idx < len(metadata):
            meta = metadata[idx]
            print(f"  {rank}. [{meta['category']}] {meta['title']}")
            print(f"     Source: {meta['source']}")
            print(f"     Distance: {dist:.2f}")
            text_preview = meta["text"][:120].replace("\n", " ")
            print(f"     Preview: {text_preview}...")
        else:
            print(f"  {rank}. Index {idx} out of range!")

    # Category stats
    categories = {}
    for m in metadata:
        cat = m.get("category", "unknown")
        categories[cat] = categories.get(cat, 0) + 1

    print(f"\nCategory breakdown ({len(categories)} categories):")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count} chunks")

    print("\nValidation complete.")


if __name__ == "__main__":
    main()
