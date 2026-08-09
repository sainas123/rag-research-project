from abc import ABC, abstractmethod
from typing import List, Dict, Any
import tiktoken

class BaseChunker(ABC):
    @abstractmethod
    def chunk_document(self, pages: List[Dict[str, Any]], chunk_size: int, overlap: int) -> List[Dict[str, Any]]:
        pass

class FixedTokenChunker(BaseChunker):
    """
    Fixed-size token chunker using tiktoken (cl100k_base).
    Splits text into chunks of specified token count with specified token overlap.
    """
    def __init__(self, encoding_name: str = "cl100k_base"):
        try:
            self.tokenizer = tiktoken.get_encoding(encoding_name)
        except Exception:
            self.tokenizer = tiktoken.get_encoding("gpt-4")

    def count_tokens(self, text: str) -> int:
        return len(self.tokenizer.encode(text))

    def chunk_document(self, pages: List[Dict[str, Any]], chunk_size: int = 500, overlap: int = 50) -> List[Dict[str, Any]]:
        chunks = []
        global_chunk_idx = 0

        for page in pages:
            doc_id = page["document_id"]
            doc_name = page["document_name"]
            page_num = page["page_number"]
            text = page["text"]

            if not text:
                continue

            tokens = self.tokenizer.encode(text)
            if not tokens:
                continue

            step = chunk_size - overlap
            if step <= 0:
                step = max(1, chunk_size // 2)

            start = 0
            while start < len(tokens):
                end = min(start + chunk_size, len(tokens))
                chunk_tokens = tokens[start:end]
                chunk_text = self.tokenizer.decode(chunk_tokens).strip()

                if chunk_text:
                    global_chunk_idx += 1
                    chunks.append({
                        "chunk_id": f"{doc_id}_p{page_num}_c{global_chunk_idx}",
                        "document_id": doc_id,
                        "document_name": doc_name,
                        "page_number": page_num,
                        "chunk_index": global_chunk_idx,
                        "chunk_text": chunk_text,
                        "token_count": len(chunk_tokens),
                        "start_token": start,
                        "end_token": end
                    })

                if end == len(tokens):
                    break
                start += step

        return chunks
