from .base_agent import BaseAgent
from .langchain_compat import PromptTemplate
import json
import numpy as np
from pymongo import MongoClient

class MatcherAgent(BaseAgent):
    def compute_match(self, cv_id, job_id) -> dict:
        # Connexion à MongoDB
        client = MongoClient("mongodb://localhost:27017/")
        db = client["joblens_db"]

        # Récupérer l'embedding du CV
        cv_doc = db["cv_embeddings_vectors"].find_one({"source_id": cv_id})
        job_doc = db["job_embeddings_vectors"].find_one({"source_id": job_id})

        if not cv_doc or not job_doc:
            return {"error": "Embedding non trouvé pour le CV ou le job."}

        cv_emb = np.array(cv_doc["vector"])
        job_emb = np.array(job_doc["vector"])

        # Calcul de la similarité cosinus
        score = float(np.dot(cv_emb, job_emb) / (np.linalg.norm(cv_emb) * np.linalg.norm(job_emb)))

        return {
            "cv_id": cv_id,
            "job_id": job_id,
            "score": score
        }