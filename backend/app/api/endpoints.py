import io
import json
import uuid
import pandas as pd
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Response
from fastapi.responses import StreamingResponse
from typing import List, Optional

from ..models.schemas import (
    DocumentSchema, QuestionSchema, QuestionCreateSchema, QuestionUpdateSchema, QuestionImportSchema,
    SingleTestRequest, RunExperimentRequest, EvaluationUpdateRequest
)
from ..database import repository
from ..config import (
    LLM_MODEL, EMBEDDING_MODEL, PROMPT_VERSION, CORPUS_VERSION, QUESTION_DATASET_VERSION,
    PRIMARY_EXPERIMENT_MATRIX,
)
from ..services.pdf_processor import extract_text_from_pdf
from ..services.chunker import FixedTokenChunker
from ..services.embeddings import EmbeddingEngine
from ..services.retriever import VectorRetriever
from ..services.llm import LocalLLMClient
from ..services.rag import RAGPipeline
from ..services.baseline import BaselinePipeline
from ..services.experiment_runner import ExperimentRunner

router = APIRouter()

# Singletons for services
embedding_engine = EmbeddingEngine()
vector_retriever = VectorRetriever(embedding_engine)
llm_client = LocalLLMClient()
rag_pipeline = RAGPipeline(vector_retriever, llm_client)
baseline_pipeline = BaselinePipeline(llm_client)
experiment_runner = ExperimentRunner(rag_pipeline, baseline_pipeline)

# SYSTEM STATUS
@router.get("/system/status")
def get_system_status():
    ollama_ok, ollama_msg = llm_client.is_available()
    return {
        "ollama_available": ollama_ok,
        "ollama_message": ollama_msg,
        "embedding_model": EMBEDDING_MODEL,
        "llm_model": LLM_MODEL,
        "prompt_version": PROMPT_VERSION,
        "corpus_version": CORPUS_VERSION,
        "question_dataset_version": QUESTION_DATASET_VERSION,
        "faiss_indices_present": [
            sz for sz in [200, 500, 1000]
            if (Path(__file__).resolve().parent.parent.parent / "data" / "indexes" / f"faiss_index_{sz}.bin").exists()
        ]
    }

# DOCUMENT ENDPOINTS
@router.get("/documents")
def list_documents():
    return repository.get_documents()

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    corpus_dir = Path(__file__).resolve().parent.parent.parent / "data" / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    file_id = f"doc_{uuid.uuid4().hex[:8]}"
    file_path = corpus_dir / file.filename

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    pages = extract_text_from_pdf(str(file_path), file_id, file.filename)
    doc_entry = repository.insert_document(
        doc_id=file_id,
        name=file.filename,
        path=str(file_path),
        page_count=len(pages),
        status="processed"
    )

    # Trigger background re-indexing
    reindex_corpus()

    return doc_entry

@router.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    success = repository.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found.")
    reindex_corpus()
    return {"message": "Document deleted and index updated successfully."}

@router.post("/documents/reindex")
def reindex_corpus():
    docs = repository.get_documents()
    chunker = FixedTokenChunker()

    chunks_by_size = {200: [], 500: [], 1000: []}

    for d in docs:
        if Path(d["path"]).exists():
            pages = extract_text_from_pdf(d["path"], d["id"], d["name"])
            for sz, ov in [(200, 20), (500, 50), (1000, 100)]:
                chunks_by_size[sz].extend(chunker.chunk_document(pages, chunk_size=sz, overlap=ov))

    for sz in [200, 500, 1000]:
        vector_retriever.build_and_save_index(sz, chunks_by_size[sz])

    return {"message": "Corpus re-indexed successfully across chunk sizes 200, 500, 1000."}

# QUESTION ENDPOINTS
@router.get("/questions")
def list_questions():
    return repository.get_questions()

@router.post("/questions")
def create_question(q: QuestionCreateSchema):
    q_id = f"Q{len(repository.get_questions()) + 1:03d}"
    res = repository.insert_question(
        question_id=q_id,
        question=q.question,
        source_doc=q.source_document,
        source_pages=q.source_pages,
        ground_truth=q.ground_truth_answer,
        q_type=q.question_type
    )
    return res

@router.put("/questions/{q_id}")
def update_question(q_id: str, q: QuestionUpdateSchema):
    res = repository.update_question(
        question_id=q_id,
        question=q.question,
        source_doc=q.source_document,
        source_pages=q.source_pages,
        ground_truth=q.ground_truth_answer,
        q_type=q.question_type,
    )
    if not res:
        raise HTTPException(status_code=404, detail="Question not found.")
    return res

@router.post("/questions/import")
def import_questions(payload: QuestionImportSchema):
    items = []
    for idx, q in enumerate(payload.questions):
        q_id = getattr(q, "question_id", None) or f"Q{idx + 1:03d}"
        items.append({
            "question_id": q_id,
            "question": q.question,
            "source_document": q.source_document,
            "source_pages": q.source_pages,
            "ground_truth_answer": q.ground_truth_answer,
            "question_type": q.question_type,
        })
    count = repository.bulk_import_questions(items, replace=payload.replace_existing)
    return {"message": f"Imported {count} questions successfully.", "count": count}

@router.post("/questions/import-file")
async def import_questions_file(file: UploadFile = File(...), replace: bool = False):
    content = await file.read()
    filename = file.filename.lower()

    if filename.endswith(".json"):
        data = json.loads(content.decode("utf-8"))
        if isinstance(data, dict) and "questions" in data:
            data = data["questions"]
    elif filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
        data = df.to_dict(orient="records")
        for row in data:
            if isinstance(row.get("source_pages"), str):
                row["source_pages"] = json.loads(row["source_pages"].replace("'", '"'))
    else:
        raise HTTPException(status_code=400, detail="Only JSON and CSV imports are supported.")

    count = repository.bulk_import_questions(data, replace=replace)
    return {"message": f"Imported {count} questions from file.", "count": count}

@router.delete("/questions/{q_id}")
def delete_question(q_id: str):
    success = repository.delete_question(q_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found.")
    return {"message": "Question deleted successfully."}

# QUICK SINGLE QUESTION TEST
@router.post("/test/single")
def test_single_question(req: SingleTestRequest):
    if req.is_baseline:
        result = baseline_pipeline.run(question=req.question, model_name=req.llm_model)
    else:
        result = rag_pipeline.run(
            question=req.question,
            chunk_size=req.chunk_size,
            top_k=req.top_k,
            model_name=req.llm_model
        )
    return result

# EXPERIMENTS ENDPOINTS
@router.get("/experiments")
def list_experiments():
    exps = repository.get_experiments()
    for e in exps:
        e["summary"] = repository.get_experiment_summary(e["experiment_id"])
    return exps

def _create_and_launch_experiment(cfg: dict, background_tasks: BackgroundTasks):
    exp_id = f"exp_{uuid.uuid4().hex[:8]}"
    questions = repository.get_questions()
    total_q = len(questions)

    exp_entry = repository.insert_experiment(
        exp_id=exp_id,
        name=cfg["name"],
        chunk_size=cfg.get("chunk_size", 0) if not cfg.get("is_baseline") else 0,
        chunk_overlap=cfg.get("chunk_overlap", 0) if not cfg.get("is_baseline") else 0,
        top_k=cfg.get("top_k", 0) if not cfg.get("is_baseline") else 0,
        llm_model=cfg.get("llm_model", LLM_MODEL),
        embedding_model=cfg.get("embedding_model", EMBEDDING_MODEL),
        is_baseline=1 if cfg.get("is_baseline") else 0,
        total_questions=total_q,
        prompt_version=PROMPT_VERSION,
        corpus_version=CORPUS_VERSION,
        question_dataset_version=QUESTION_DATASET_VERSION,
    )
    background_tasks.add_task(experiment_runner._execute_experiment, exp_id)
    return exp_entry

@router.post("/experiments/run")
def run_experiment(req: RunExperimentRequest, background_tasks: BackgroundTasks):
    cfg = {
        "name": req.name,
        "chunk_size": req.chunk_size,
        "chunk_overlap": req.chunk_overlap,
        "top_k": req.top_k,
        "llm_model": req.llm_model,
        "embedding_model": req.embedding_model,
        "is_baseline": req.is_baseline,
    }
    return _create_and_launch_experiment(cfg, background_tasks)

@router.post("/experiments/run-matrix")
def run_primary_matrix(background_tasks: BackgroundTasks, skip_existing: bool = True):
    """
    Launch all 7 primary controlled experiment configurations.
    RAG-500-K5 is stored once (shared across chunk-size and top-K experiment groups).
    """
    launched = []
    skipped = []

    for cfg in PRIMARY_EXPERIMENT_MATRIX:
        if skip_existing:
            existing = repository.find_experiment_by_config(
                is_baseline=cfg["is_baseline"],
                chunk_size=cfg.get("chunk_size", 0),
                top_k=cfg.get("top_k", 0),
                llm_model=LLM_MODEL,
                prompt_version=PROMPT_VERSION,
            )
            if existing and existing["status"] in ("running", "completed"):
                skipped.append({"name": cfg["name"], "experiment_id": existing["experiment_id"], "status": existing["status"]})
                continue

        cfg_full = {
            **cfg,
            "llm_model": LLM_MODEL,
            "embedding_model": EMBEDDING_MODEL,
        }
        launched.append(_create_and_launch_experiment(cfg_full, background_tasks))

    return {
        "message": f"Launched {len(launched)} experiments. Skipped {len(skipped)} existing configurations.",
        "launched": launched,
        "skipped": skipped,
    }

@router.get("/experiments/{exp_id}")
def get_experiment_details(exp_id: str):
    exp = repository.get_experiment_by_id(exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found.")
    exp["summary"] = repository.get_experiment_summary(exp_id)
    exp["results"] = repository.get_results_for_experiment(exp_id)
    return exp

@router.delete("/experiments/{exp_id}")
def delete_experiment(exp_id: str):
    success = repository.delete_experiment(exp_id)
    if not success:
        raise HTTPException(status_code=404, detail="Experiment not found.")
    return {"message": "Experiment deleted successfully."}

# RESULTS & EVALUATION ENDPOINTS
@router.get("/results")
def list_results(experiment_id: str):
    return repository.get_results_for_experiment(experiment_id)

@router.get("/results/summary")
def get_matrix_summary():
    """
    Returns comparative matrix summary across all experiments.
    """
    exps = repository.get_experiments()
    matrix = []
    for e in exps:
        summary = repository.get_experiment_summary(e["experiment_id"])
        matrix.append({
            "experiment_id": e["experiment_id"],
            "name": e["name"],
            "chunk_size": e["chunk_size"],
            "top_k": e["top_k"],
            "is_baseline": bool(e["is_baseline"]),
            "status": e["status"],
            "total_questions": e["total_questions"],
            "completed_questions": e["completed_questions"],
            "total_evaluated": summary["total_evaluated"],
            "avg_correctness_pct": summary["avg_correctness_pct"],
            "std_correctness_pct": summary.get("std_correctness_pct"),
            "avg_context_relevance_pct": summary["avg_context_relevance_pct"],
            "avg_faithfulness_pct": summary.get("avg_faithfulness_pct"),
            "hallucination_rate_pct": summary["hallucination_rate_pct"],
            "avg_latency_sec": summary["avg_latency_sec"],
            "avg_retrieval_latency_sec": summary.get("avg_retrieval_latency_sec"),
            "avg_generation_latency_sec": summary.get("avg_generation_latency_sec")
        })
    return matrix

@router.get("/results/statistics")
def get_all_statistics():
    """Statistical summaries (mean, std dev) for each experiment configuration."""
    exps = repository.get_experiments()
    stats = []
    for e in exps:
        s = repository.get_experiment_statistics(e["experiment_id"])
        stats.append({
            "experiment_id": e["experiment_id"],
            "name": e["name"],
            "chunk_size": e["chunk_size"],
            "top_k": e["top_k"],
            "is_baseline": bool(e["is_baseline"]),
            "status": e["status"],
            **s,
        })

    # Paired comparison: baseline vs best RAG by correctness
    evaluated = [s for s in stats if s.get("n", 0) > 0]
    baseline = next((s for s in evaluated if s["is_baseline"]), None)
    rag_configs = [s for s in evaluated if not s["is_baseline"]]
    best_rag = max(rag_configs, key=lambda x: x.get("mean_correctness_pct") or 0) if rag_configs else None

    comparison = None
    if baseline and best_rag:
        comparison = {
            "baseline_name": baseline["name"],
            "baseline_correctness_pct": baseline.get("mean_correctness_pct"),
            "best_rag_name": best_rag["name"],
            "best_rag_correctness_pct": best_rag.get("mean_correctness_pct"),
            "improvement_pp": round(
                (best_rag.get("mean_correctness_pct") or 0) - (baseline.get("mean_correctness_pct") or 0), 2
            ),
            "note": "Best-performing configuration on the current evaluation dataset (not universally optimal).",
        }

    return {"configurations": stats, "baseline_vs_best_rag": comparison}

@router.get("/evaluations")
def list_evaluations(experiment_id: Optional[str] = None):
    if experiment_id:
        return repository.get_results_for_experiment(experiment_id)
    exps = repository.get_experiments()
    all_results = []
    for e in exps:
        results = repository.get_results_for_experiment(e["experiment_id"])
        for r in results:
            if r.get("correctness_score") is not None:
                all_results.append(r)
    return all_results

@router.post("/evaluations")
def update_evaluation(req: EvaluationUpdateRequest):
    success = repository.update_evaluation(
        result_id=req.result_id,
        correctness=req.correctness_score,
        context_relevance=req.context_relevance_score,
        faithfulness=req.faithfulness_score,
        hallucination=req.hallucination,
        notes=req.evaluation_notes or ""
    )
    if not success:
        raise HTTPException(status_code=404, detail="Run result ID not found.")
    return {"message": "Evaluation annotation saved successfully."}

# EXPORTS (CSV & JSON)
@router.get("/exports/csv")
def export_csv(experiment_id: Optional[str] = None):
    if experiment_id:
        results = repository.get_results_for_experiment(experiment_id)
        df = pd.DataFrame(results)
    else:
        # Export all matrix summaries
        summary = get_matrix_summary()
        df = pd.DataFrame(summary)

    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = Response(content=stream.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=rag_experiment_export_{experiment_id or 'all'}.csv"
    return response

@router.get("/exports/json")
def export_json(experiment_id: str):
    exp = get_experiment_details(experiment_id)
    content = json.dumps(exp, indent=2)
    response = Response(content=content, media_type="application/json")
    response.headers["Content-Disposition"] = f"attachment; filename=experiment_{experiment_id}.json"
    return response
