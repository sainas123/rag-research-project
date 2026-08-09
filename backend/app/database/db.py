import sqlite3
import os
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "results" / "experiments.db"

def get_db_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Documents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            path TEXT NOT NULL,
            page_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'uploaded',
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Questions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            question_id TEXT PRIMARY KEY,
            question TEXT NOT NULL,
            source_document TEXT NOT NULL,
            source_pages TEXT NOT NULL, -- JSON array of page numbers e.g. [1, 2]
            ground_truth_answer TEXT NOT NULL,
            question_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Experiments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS experiments (
            experiment_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            chunk_size INTEGER DEFAULT 500,
            chunk_overlap INTEGER DEFAULT 50,
            top_k INTEGER DEFAULT 5,
            llm_model TEXT DEFAULT 'qwen2.5:1.5b',
            embedding_model TEXT DEFAULT 'all-MiniLM-L6-v2',
            is_baseline INTEGER DEFAULT 0, -- 1 if Baseline non-RAG, 0 if RAG
            status TEXT DEFAULT 'pending', -- pending, running, completed, failed
            total_questions INTEGER DEFAULT 0,
            completed_questions INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Run Results table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS run_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            experiment_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            retrieved_chunks_json TEXT, -- JSON array of retrieved chunk dicts
            retrieval_latency REAL DEFAULT 0.0,
            generation_latency REAL DEFAULT 0.0,
            total_latency REAL DEFAULT 0.0,
            generated_answer TEXT,
            correctness_score REAL DEFAULT NULL, -- 0, 1, 2, 3 (normalized to 0-100% in API)
            context_relevance_score REAL DEFAULT NULL, -- 0, 1, 2, 3
            hallucination INTEGER DEFAULT NULL, -- 0 for No, 1 for Yes
            evaluation_notes TEXT DEFAULT '',
            evaluated_at TIMESTAMP DEFAULT NULL,
            FOREIGN KEY (experiment_id) REFERENCES experiments (experiment_id),
            FOREIGN KEY (question_id) REFERENCES questions (question_id)
        )
    """)

    _migrate_schema(cursor)
    conn.commit()
    conn.close()


def _migrate_schema(cursor):
    """Add columns introduced after initial schema without breaking existing databases."""
    migrations = [
        "ALTER TABLE experiments ADD COLUMN prompt_version TEXT DEFAULT 'v1.0'",
        "ALTER TABLE experiments ADD COLUMN corpus_version TEXT DEFAULT '1.0'",
        "ALTER TABLE experiments ADD COLUMN question_dataset_version TEXT DEFAULT '1.0'",
        "ALTER TABLE run_results ADD COLUMN faithfulness_score REAL DEFAULT NULL",
    ]
    for sql in migrations:
        try:
            cursor.execute(sql)
        except sqlite3.OperationalError:
            pass  # column already exists


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at", DB_PATH)
