import time
from typing import Dict, Any
from .llm import LocalLLMClient

BASELINE_SYSTEM_PROMPT = (
    "You are a document question-answering assistant.\n"
    "Answer the user's question to the best of your knowledge."
)

class BaselinePipeline:
    def __init__(self, llm_client: LocalLLMClient):
        self.llm_client = llm_client

    def run(self, question: str, model_name: str = "qwen2.5:1.5b") -> Dict[str, Any]:
        """
        Executes baseline direct LLM workflow (No RAG, no context, no retrieval).
        """
        t0 = time.time()

        prompt = (
            f"QUESTION:\n{question}\n\n"
            f"ANSWER:"
        )

        generated_answer, generation_latency = self.llm_client.generate(
            prompt=prompt,
            system_prompt=BASELINE_SYSTEM_PROMPT,
            model=model_name
        )

        total_latency = round(time.time() - t0, 3)

        return {
            "question": question,
            "chunk_size": 0,
            "top_k": 0,
            "model_name": model_name,
            "retrieved_chunks": [],
            "retrieval_latency": 0.0,
            "generation_latency": generation_latency,
            "total_latency": total_latency,
            "generated_answer": generated_answer,
            "is_baseline": True
        }
