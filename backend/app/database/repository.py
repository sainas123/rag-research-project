import json
import sqlite3
from typing import List, Dict, Any, Optional
from .db import get_db_connection

# Document CRUD
def get_documents() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents ORDER BY uploaded_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def insert_document(doc_id: str, name: str, path: str, page_count: int, status: str = "processed") -> Dict[str, Any]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO documents (id, name, path, page_count, status) VALUES (?, ?, ?, ?, ?)",
        (doc_id, name, path, page_count, status)
    )
    conn.commit()
    conn.close()
    return {"id": doc_id, "name": name, "path": path, "page_count": page_count, "status": status}

def delete_document(doc_id: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    conn.commit()
    count = cursor.rowcount
    conn.close()
    return count > 0

# Questions CRUD
def get_questions() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM questions ORDER BY question_id ASC")
    rows = cursor.fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        try:
            d["source_pages"] = json.loads(d["source_pages"])
        except Exception:
            d["source_pages"] = []
        res.append(d)
    return res

def get_question_by_id(question_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM questions WHERE question_id = ?", (question_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    try:
        d["source_pages"] = json.loads(d["source_pages"])
    except Exception:
        d["source_pages"] = []
    return d

def insert_question(question_id: str, question: str, source_doc: str, source_pages: List[int], ground_truth: str, q_type: str) -> Dict[str, Any]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO questions (question_id, question, source_document, source_pages, ground_truth_answer, question_type) VALUES (?, ?, ?, ?, ?, ?)",
        (question_id, question, source_doc, json.dumps(source_pages), ground_truth, q_type)
    )
    conn.commit()
    conn.close()
    return {
        "question_id": question_id,
        "question": question,
        "source_document": source_doc,
        "source_pages": source_pages,
        "ground_truth_answer": ground_truth,
        "question_type": q_type
    }

def update_question(question_id: str, question: str, source_doc: str, source_pages: List[int], ground_truth: str, q_type: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE questions
           SET question = ?, source_document = ?, source_pages = ?, ground_truth_answer = ?, question_type = ?
           WHERE question_id = ?""",
        (question, source_doc, json.dumps(source_pages), ground_truth, q_type, question_id)
    )
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    if not updated:
        return None
    return get_question_by_id(question_id)


def bulk_import_questions(questions: List[Dict[str, Any]], replace: bool = False) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    if replace:
        cursor.execute("DELETE FROM questions")
    count = 0
    for q in questions:
        cursor.execute(
            """INSERT OR REPLACE INTO questions
               (question_id, question, source_document, source_pages, ground_truth_answer, question_type)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                q["question_id"],
                q["question"],
                q["source_document"],
                json.dumps(q["source_pages"]),
                q["ground_truth_answer"],
                q["question_type"],
            ),
        )
        count += 1
    conn.commit()
    conn.close()
    return count

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions WHERE question_id = ?", (question_id,))
    conn.commit()
    count = cursor.rowcount
    conn.close()
    return count > 0

# Experiment CRUD
def insert_experiment(
    exp_id: str,
    name: str,
    chunk_size: int,
    chunk_overlap: int,
    top_k: int,
    llm_model: str,
    embedding_model: str,
    is_baseline: int,
    total_questions: int,
    prompt_version: str = "v1.0",
    corpus_version: str = "1.0",
    question_dataset_version: str = "1.0",
) -> Dict[str, Any]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO experiments
           (experiment_id, name, chunk_size, chunk_overlap, top_k, llm_model, embedding_model,
            is_baseline, status, total_questions, completed_questions,
            prompt_version, corpus_version, question_dataset_version)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'running', ?, 0, ?, ?, ?)""",
        (
            exp_id, name, chunk_size, chunk_overlap, top_k, llm_model, embedding_model,
            is_baseline, total_questions, prompt_version, corpus_version, question_dataset_version,
        ),
    )
    conn.commit()
    conn.close()
    return {
        "experiment_id": exp_id,
        "name": name,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "top_k": top_k,
        "llm_model": llm_model,
        "embedding_model": embedding_model,
        "is_baseline": is_baseline,
        "status": "running",
        "total_questions": total_questions,
        "completed_questions": 0,
        "prompt_version": prompt_version,
        "corpus_version": corpus_version,
        "question_dataset_version": question_dataset_version,
    }

def update_experiment_progress(exp_id: str, completed: int, status: str = "running"):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE experiments SET completed_questions = ?, status = ? WHERE experiment_id = ?",
        (completed, status, exp_id)
    )
    conn.commit()
    conn.close()

def get_experiments() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM experiments ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_experiment_by_id(exp_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM experiments WHERE experiment_id = ?", (exp_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_experiment(exp_id: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM run_results WHERE experiment_id = ?", (exp_id,))
    cursor.execute("DELETE FROM experiments WHERE experiment_id = ?", (exp_id,))
    conn.commit()
    count = cursor.rowcount
    conn.close()
    return count > 0

# Run Results CRUD
def insert_run_result(
    exp_id: str,
    question_id: str,
    retrieved_chunks: List[Dict[str, Any]],
    retrieval_latency: float,
    generation_latency: float,
    total_latency: float,
    generated_answer: str,
    correctness_score: Optional[float] = None,
    context_relevance_score: Optional[float] = None,
    faithfulness_score: Optional[float] = None,
    hallucination: Optional[int] = None
) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO run_results
           (experiment_id, question_id, retrieved_chunks_json, retrieval_latency, generation_latency,
            total_latency, generated_answer, correctness_score, context_relevance_score,
            faithfulness_score, hallucination)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            exp_id, question_id, json.dumps(retrieved_chunks), retrieval_latency, generation_latency,
            total_latency, generated_answer, correctness_score, context_relevance_score,
            faithfulness_score, hallucination,
        )
    )
    conn.commit()
    res_id = cursor.lastrowid
    conn.close()
    return res_id

def get_results_for_experiment(exp_id: str) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT r.*, q.question, q.source_document, q.source_pages, q.ground_truth_answer, q.question_type
           FROM run_results r
           JOIN questions q ON r.question_id = q.question_id
           WHERE r.experiment_id = ?
           ORDER BY r.question_id ASC""",
        (exp_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        try:
            d["retrieved_chunks"] = json.loads(d["retrieved_chunks_json"]) if d["retrieved_chunks_json"] else []
        except Exception:
            d["retrieved_chunks"] = []
        try:
            d["source_pages"] = json.loads(d["source_pages"]) if d["source_pages"] else []
        except Exception:
            d["source_pages"] = []
        # Normalized scores
        d["normalized_correctness"] = (d["correctness_score"] / 3.0 * 100.0) if d["correctness_score"] is not None else None
        d["normalized_context_relevance"] = (d["context_relevance_score"] / 3.0 * 100.0) if d["context_relevance_score"] is not None else None
        d["normalized_faithfulness"] = (d["faithfulness_score"] / 3.0 * 100.0) if d.get("faithfulness_score") is not None else None
        res.append(d)
    return res

def update_evaluation(
    result_id: int,
    correctness: float,
    context_relevance: Optional[float],
    faithfulness: Optional[float],
    hallucination: int,
    notes: str,
) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE run_results
           SET correctness_score = ?, context_relevance_score = ?, faithfulness_score = ?,
               hallucination = ?, evaluation_notes = ?, evaluated_at = CURRENT_TIMESTAMP
           WHERE id = ?""",
        (correctness, context_relevance, faithfulness, hallucination, notes, result_id),
    )
    conn.commit()
    count = cursor.rowcount
    conn.close()
    return count > 0

def get_experiment_summary(exp_id: str) -> Dict[str, Any]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT
             COUNT(*) as total_evaluated,
             AVG(correctness_score) as avg_correctness,
             AVG(context_relevance_score) as avg_context_relevance,
             AVG(hallucination) as hallucination_rate,
             AVG(retrieval_latency) as avg_retrieval_latency,
             AVG(generation_latency) as avg_generation_latency,
             AVG(total_latency) as avg_total_latency,
             AVG(faithfulness_score) as avg_faithfulness
           FROM run_results
           WHERE experiment_id = ? AND correctness_score IS NOT NULL""",
        (exp_id,)
    )
    row = cursor.fetchone()
    conn.close()
    if not row or row["total_evaluated"] == 0:
        return {
            "total_evaluated": 0,
            "avg_correctness_pct": None,
            "avg_context_relevance_pct": None,
            "avg_faithfulness_pct": None,
            "hallucination_rate_pct": None,
            "std_correctness_pct": None,
            "avg_latency_sec": None
        }

    d = dict(row)
    avg_corr = d["avg_correctness"]
    avg_rel = d["avg_context_relevance"]
    hal_rate = d["hallucination_rate"]
    avg_faith = d.get("avg_faithfulness")
    stats = get_experiment_statistics(exp_id)

    return {
        "total_evaluated": d["total_evaluated"],
        "avg_correctness_pct": round((avg_corr / 3.0) * 100.0, 2) if avg_corr is not None else None,
        "avg_context_relevance_pct": round((avg_rel / 3.0) * 100.0, 2) if avg_rel is not None else None,
        "avg_faithfulness_pct": round((avg_faith / 3.0) * 100.0, 2) if avg_faith is not None else None,
        "std_correctness_pct": stats.get("std_correctness_pct"),
        "hallucination_rate_pct": round(hal_rate * 100.0, 2) if hal_rate is not None else None,
        "avg_latency_sec": round(d["avg_total_latency"], 2) if d["avg_total_latency"] is not None else None,
        "avg_retrieval_latency_sec": round(d["avg_retrieval_latency"], 3) if d["avg_retrieval_latency"] is not None else None,
        "avg_generation_latency_sec": round(d["avg_generation_latency"], 2) if d["avg_generation_latency"] is not None else None,
    }


def get_experiment_statistics(exp_id: str) -> Dict[str, Any]:
    """Compute mean, standard deviation, and normalized percentages for evaluated results."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT correctness_score, context_relevance_score, faithfulness_score, hallucination
           FROM run_results
           WHERE experiment_id = ? AND correctness_score IS NOT NULL""",
        (exp_id,),
    )
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if not rows:
        return {"n": 0}

    import statistics

    correctness = [r["correctness_score"] for r in rows]
    context_rel = [r["context_relevance_score"] for r in rows if r["context_relevance_score"] is not None]
    faithfulness = [r["faithfulness_score"] for r in rows if r.get("faithfulness_score") is not None]
    hallucinations = [r["hallucination"] for r in rows if r["hallucination"] is not None]

    def norm_pct(values):
        return round((statistics.mean(values) / 3.0) * 100.0, 2)

    def norm_std(values):
        if len(values) < 2:
            return 0.0
        return round((statistics.stdev(values) / 3.0) * 100.0, 2)

    return {
        "n": len(rows),
        "mean_correctness_pct": norm_pct(correctness),
        "std_correctness_pct": norm_std(correctness),
        "mean_context_relevance_pct": norm_pct(context_rel) if context_rel else None,
        "mean_faithfulness_pct": norm_pct(faithfulness) if faithfulness else None,
        "hallucination_rate_pct": round(statistics.mean(hallucinations) * 100.0, 2) if hallucinations else None,
    }


def find_experiment_by_config(
    is_baseline: bool,
    chunk_size: int,
    top_k: int,
    llm_model: str,
    prompt_version: str,
) -> Optional[Dict[str, Any]]:
    """Find an existing completed/running experiment with identical configuration."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT * FROM experiments
           WHERE is_baseline = ? AND chunk_size = ? AND top_k = ?
             AND llm_model = ? AND prompt_version = ?
           ORDER BY created_at DESC LIMIT 1""",
        (1 if is_baseline else 0, chunk_size, top_k, llm_model, prompt_version),
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None
