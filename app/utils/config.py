import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.1:8b")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INDEX_DIR = PROJECT_ROOT / os.getenv("INDEX_PATH", "index/faiss_index")
METADATA_PATH = PROJECT_ROOT / os.getenv("METADATA_PATH", "index/metadata.json")
DATA_RAW = PROJECT_ROOT / os.getenv("DATA_RAW", "data/raw")
DATA_CHUNKS = PROJECT_ROOT / os.getenv("DATA_CHUNKS", "data/chunks")
CONVERSATIONS_DIR = PROJECT_ROOT / os.getenv("CONVERSATIONS_DIR", "data/conversations")

TOP_K = 5
MAX_CONTEXT_LENGTH = 2500
