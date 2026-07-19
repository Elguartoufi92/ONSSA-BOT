import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.utils.config import EMBEDDING_MODEL, INDEX_DIR, METADATA_PATH, TOP_K


class Retriever:
    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self.index = None
        self.metadata = []
        self._loaded = False

    def load(self) -> bool:
        index_file = INDEX_DIR / "index.faiss"
        if not index_file.exists() or not METADATA_PATH.exists():
            return False

        self.index = faiss.read_index(str(index_file))
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)
        self._loaded = True
        return True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def doc_count(self) -> int:
        return self.index.ntotal if self.index else 0

    def retrieve(self, query: str, top_k: int = TOP_K) -> list[dict]:
        if not self._loaded:
            return []

        query_embedding = self.model.encode([query])
        query_embedding = np.array(query_embedding, dtype=np.float32)

        distances, indices = self.index.search(query_embedding, top_k)

        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx < len(self.metadata):
                result = self.metadata[idx].copy()
                result["score"] = float(dist)
                results.append(result)

        return results
