"""Bootstrap database and FAISS indices on first startup if empty."""
from pathlib import Path
from ..database import repository, db
from ..config import CORPUS_DIR, QUESTIONS_DIR
from .seed_data import seed_database_and_faiss, generate_pdf_files, generate_questions


def ensure_data_initialized():
    db.init_db()
    docs = repository.get_documents()
    questions = repository.get_questions()

    if not list(CORPUS_DIR.glob("*.pdf")):
        generate_pdf_files()

    questions_file = QUESTIONS_DIR / "questions.json"
    if not questions_file.exists() or questions_file.stat().st_size == 0:
        generate_questions()

    if len(docs) == 0 or len(questions) == 0:
        seed_database_and_faiss()
