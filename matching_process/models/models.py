from pydantic import BaseModel
from typing import List, Dict, Any

class Job(BaseModel):
    _id: Dict[str, str]  # {"$oid": "id_string"}
    job_offer_id: Dict[str, str]
    embedding_ready_corpus: str
    structured_extraction: Dict[str, Any]
    title: str
    description: str


class CV(BaseModel):
    _id: Dict[str, str]
    file_name: str
    personal_info: Dict[str, str]
    embedding: str  # Corpus for embedding

class Match(BaseModel):
    cv_id: str
    job_id: str
    title: str
    description: str
    similarity_score: float  # Cosine similarity (0-1)
    llm_explanation: str
    llm_score: int  # 0-100 from LLM
    final_score: float # average final score of llm_score and similarity_score 