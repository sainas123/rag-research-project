"""
Application configuration loaded from environment variables.
All experimental defaults are centralized here for reproducibility.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CORPUS_DIR = DATA_DIR / "corpus"
QUESTIONS_DIR = DATA_DIR / "questions"
INDEX_DIR = DATA_DIR / "indexes"
RESULTS_DIR = DATA_DIR / "results"

# Local LLM (Ollama)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:1.5b")

# Embeddings
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Chunking defaults (primary experiment values)
CHUNK_SIZES = [200, 500, 1000]
CHUNK_OVERLAPS = {200: 20, 500: 50, 1000: 100}  # 10% proportional overlap
TOP_K_VALUES = [3, 5, 10]

# Reproducibility metadata
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1.0")
CORPUS_VERSION = os.getenv("CORPUS_VERSION", "1.0")
QUESTION_DATASET_VERSION = os.getenv("QUESTION_DATASET_VERSION", "1.0")

# Primary controlled experiment matrix (7 configurations; RAG-500-K5 appears once)
PRIMARY_EXPERIMENT_MATRIX = [
    {"name": "Baseline-LLM", "is_baseline": True, "chunk_size": 0, "chunk_overlap": 0, "top_k": 0},
    {"name": "RAG-200-K5", "is_baseline": False, "chunk_size": 200, "chunk_overlap": 20, "top_k": 5},
    {"name": "RAG-500-K5", "is_baseline": False, "chunk_size": 500, "chunk_overlap": 50, "top_k": 5},
    {"name": "RAG-1000-K5", "is_baseline": False, "chunk_size": 1000, "chunk_overlap": 100, "top_k": 5},
    {"name": "RAG-500-K3", "is_baseline": False, "chunk_size": 500, "chunk_overlap": 50, "top_k": 3},
    {"name": "RAG-500-K10", "is_baseline": False, "chunk_size": 500, "chunk_overlap": 50, "top_k": 10},
]
