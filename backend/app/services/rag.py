import time
from typing import Dict, Any, List, Tuple
from .retriever import VectorRetriever
from .llm import LocalLLMClient

RAG_SYSTEM_PROMPT = (
    "You are a document question-answering assistant for research evaluation.\n"
    "Answer the user's question using the provided context as your primary source of truth.\n"
    "Do not invent facts or claims that are unsupported by the context.\n"
    "If the context does not contain sufficient information to answer the question, "
    "state clearly: 'The provided context does not contain enough information to answer this question.'"
)

class RAGPipeline:
    def __init__(self, retriever: VectorRetriever, llm_client: LocalLLMClient):
        self.retriever = retriever
        self.llm_client = llm_client

    def run(self, question: str, chunk_size: int = 500, top_k: int = 5, model_name: str = "qwen2.5:1.5b") -> Dict[str, Any]:
        """
        Executes full RAG workflow:
        Query -> FAISS Vector Search -> Prompt Formatting -> Local LLM -> Answer
        Returns dict containing answer, retrieved_chunks, retrieval_latency, generation_latency, total_latency.
        """
        t0 = time.time()

        # Step 1: Retrieval
        t_ret_start = time.time()
        retrieved_chunks = self.retriever.search(question, chunk_size=chunk_size, top_k=top_k)
        retrieval_latency = round(time.time() - t_ret_start, 4)

        # Step 2: Format context
        if retrieved_chunks:
            context_blocks = []
            for c in retrieved_chunks:
                context_blocks.append(
                    f"[Rank {c['rank']}] Document: {c['document_name']} | Page: {c['page_number']} | Chunk ID: {c['chunk_id']} | Similarity: {c['similarity_score']}\n"
                    f"{c['chunk_text']}"
                )
            context_str = "\n\n".join(context_blocks)
        else:
            context_str = "No relevant context found in document index."

        prompt = (
            f"CONTEXT:\n{context_str}\n\n"
            f"QUESTION:\n{question}\n\n"
            f"ANSWER:"
        )

        # Step 3: LLM Generation
        generated_answer, generation_latency = self.llm_client.generate(
            prompt=prompt,
            system_prompt=RAG_SYSTEM_PROMPT,
            model=model_name
        )

        total_latency = round(time.time() - t0, 3)

        return {
            "question": question,
            "chunk_size": chunk_size,
            "top_k": top_k,
            "model_name": model_name,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_latency": retrieval_latency,
            "generation_latency": generation_latency,
            "total_latency": total_latency,
            "generated_answer": generated_answer
        }
