from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict

class DocumentSchema(BaseModel):
    id: str
    name: str
    path: str
    page_count: int
    status: str
    uploaded_at: str

class QuestionSchema(BaseModel):
    question_id: str
    question: str
    source_document: str
    source_pages: List[int]
    ground_truth_answer: str
    question_type: str

class QuestionCreateSchema(BaseModel):
    question: str
    source_document: str
    source_pages: List[int]
    ground_truth_answer: str
    question_type: str

class QuestionUpdateSchema(BaseModel):
    question: str
    source_document: str
    source_pages: List[int]
    ground_truth_answer: str
    question_type: str

class QuestionImportSchema(BaseModel):
    questions: List[QuestionCreateSchema]
    replace_existing: bool = False

class SingleTestRequest(BaseModel):
    question: str
    chunk_size: int = 500
    top_k: int = 5
    is_baseline: bool = False
    llm_model: str = "qwen2.5:1.5b"

class RunExperimentRequest(BaseModel):
    name: str
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k: int = 5
    llm_model: str = "qwen2.5:1.5b"
    embedding_model: str = "all-MiniLM-L6-v2"
    is_baseline: bool = False

class EvaluationUpdateRequest(BaseModel):
    result_id: int
    correctness_score: float = Field(..., ge=0.0, le=3.0)
    context_relevance_score: Optional[float] = Field(None, ge=0.0, le=3.0)
    faithfulness_score: Optional[float] = Field(None, ge=0.0, le=3.0)
    hallucination: int = Field(..., ge=0, le=1) # 0 for No, 1 for Yes
    evaluation_notes: Optional[str] = ""
