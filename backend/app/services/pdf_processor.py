import fitz  # PyMuPDF
import os
from typing import List, Dict, Any

def extract_text_from_pdf(pdf_path: str, doc_id: str, doc_name: str) -> List[Dict[str, Any]]:
    """
    Extracts text page by page from a PDF file preserving document and page metadata.
    Returns a list of page dicts.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at path: {pdf_path}")

    doc = fitz.open(pdf_path)
    pages = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text") or ""
        # Clean text slightly (remove excess null bytes or invalid control chars)
        text = text.replace("\x00", "").strip()

        pages.append({
            "document_id": doc_id,
            "document_name": doc_name,
            "page_number": page_num + 1,  # 1-indexed for human readability
            "text": text
        })

    doc.close()
    return pages
