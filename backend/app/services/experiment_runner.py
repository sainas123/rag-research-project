import threading
import time
from typing import Dict, Any, List
from ..database import repository
from .rag import RAGPipeline
from .baseline import BaselinePipeline

class ExperimentRunner:
    def __init__(self, rag_pipeline: RAGPipeline, baseline_pipeline: BaselinePipeline):
        self.rag_pipeline = rag_pipeline
        self.baseline_pipeline = baseline_pipeline

    def run_experiment_async(self, exp_id: str):
        """
        Launches background thread to run benchmark experiment over all questions.
        """
        thread = threading.Thread(target=self._execute_experiment, args=(exp_id,))
        thread.daemon = True
        thread.start()

    def _execute_experiment(self, exp_id: str):
        exp = repository.get_experiment_by_id(exp_id)
        if not exp:
            return

        questions = repository.get_questions()
        total_q = len(questions)

        if total_q == 0:
            repository.update_experiment_progress(exp_id, 0, status="completed")
            return

        is_baseline = bool(exp["is_baseline"])
        chunk_size = exp["chunk_size"]
        top_k = exp["top_k"]
        llm_model = exp["llm_model"]

        completed_count = 0

        for q in questions:
            q_id = q["question_id"]
            question_text = q["question"]

            if is_baseline:
                res = self.baseline_pipeline.run(question=question_text, model_name=llm_model)
            else:
                res = self.rag_pipeline.run(
                    question=question_text,
                    chunk_size=chunk_size,
                    top_k=top_k,
                    model_name=llm_model
                )

            # Store result in database
            repository.insert_run_result(
                exp_id=exp_id,
                question_id=q_id,
                retrieved_chunks=res["retrieved_chunks"],
                retrieval_latency=res["retrieval_latency"],
                generation_latency=res["generation_latency"],
                total_latency=res["total_latency"],
                generated_answer=res["generated_answer"]
            )

            completed_count += 1
            repository.update_experiment_progress(exp_id, completed_count, status="running")

        repository.update_experiment_progress(exp_id, completed_count, status="completed")
