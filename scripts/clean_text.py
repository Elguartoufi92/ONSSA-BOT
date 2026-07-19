"""
Clean scraped ONSSA pages: remove boilerplate, normalize whitespace,
and split into chunks suitable for embedding.
"""

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

RAW_DIR = Path(os.getenv("DATA_RAW", "data/raw"))
PROCESSED_DIR = Path(os.getenv("DATA_PROCESSED", "data/processed"))
CHUNKS_DIR = Path(os.getenv("DATA_CHUNKS", "data/chunks"))

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

BOILERPLATE_PATTERNS = [
    r"(?i)menu\s*:",
    r"(?i)accueil\s*$",
    r"(?i)contact\s*$",
    r"(?i)partager\s*$",
    r"(?i)imprimer\s*$",
    r"(?i)envoyer\s+à\s+un\s+ami",
    r"(?i)recherche\s*$",
    r"(?i)suivez-nous\s*$",
    r"(?i)liens\s+utiles\s*$",
    r"(?i)politique\s+de\s+confidentialité",
    r"(?i)tous\s+droits\s+réservés",
    r"(?i)©\s*\d{4}",
    r"(?i)twitter|facebook|youtube|linkedin|instagram",
]


def clean_text(text: str) -> str:
    """Remove noise from scraped text."""
    for pattern in BOILERPLATE_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.MULTILINE)

    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"www\.\S+", "", text)
    text = re.sub(r"\S+@\S+", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def chunk_text(text: str, title: str, url: str, label: str) -> list[dict]:
    """Split text into overlapping chunks with metadata."""
    words = text.split()
    chunks = []

    if len(words) <= CHUNK_SIZE:
        chunks.append({
            "text": text,
            "source": url,
            "title": title,
            "category": label,
        })
        return chunks

    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE
        chunk_words = words[start:end]
        chunk_text_str = " ".join(chunk_words)

        chunks.append({
            "text": chunk_text_str,
            "source": url,
            "title": title,
            "category": label,
        })

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    raw_files = list(RAW_DIR.glob("*.json"))
    raw_files = [f for f in raw_files if not f.name.startswith("_")]

    if not raw_files:
        print("No raw files found. Run scrape_onssa.py first.")
        return

    print(f"Cleaning {len(raw_files)} scraped pages...")

    all_chunks = []
    total_chunks = 0

    for raw_file in raw_files:
        with open(raw_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        cleaned = clean_text(data["text"])

        processed_file = PROCESSED_DIR / raw_file.name
        processed_data = {
            "url": data["url"],
            "title": data["title"],
            "label": data["label"],
            "text": cleaned,
        }
        with open(processed_file, "w", encoding="utf-8") as f:
            json.dump(processed_data, f, ensure_ascii=False, indent=2)

        chunks = chunk_text(cleaned, data["title"], data["url"], data["label"])
        for i, chunk in enumerate(chunks):
            chunk["id"] = f"{raw_file.stem}_{i}"
        all_chunks.extend(chunks)
        total_chunks += len(chunks)
        print(f"  {data['label']}: {len(chunks)} chunks")

    # Save all chunks
    chunks_file = CHUNKS_DIR / "all_chunks.json"
    with open(chunks_file, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"\nDone: {total_chunks} chunks from {len(raw_files)} pages")
    print(f"Chunks saved to: {chunks_file}")


if __name__ == "__main__":
    main()
