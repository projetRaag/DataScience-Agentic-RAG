from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env")

DATA = ROOT / "data"
STORE = ROOT / "vector_store"

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

TOP_K = 5
MIN_SCORE = 0.30

LLM = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)