import json
from pathlib import Path

from app.rag.retrieve import Retriever


def test_retriever_loads():
    r = Retriever()
    loaded = r.load()
    if Path("index/faiss_index/index.faiss").exists():
        assert loaded
        assert r.is_loaded
        assert r.doc_count > 0
    else:
        assert not loaded


def test_retrieve_returns_results():
    r = Retriever()
    if not r.load():
        return
    results = r.retrieve("missions ONSSA", top_k=3)
    assert len(results) <= 3
    for result in results:
        assert "text" in result
        assert "source" in result
        assert "score" in result
