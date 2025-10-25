"""
=========================================================
AGENT NLP OPTIMISÉ POUR EMBEDDING DE JOB OFFERS
=========================================================

Version légère : produit uniquement le corpus nettoyé et le vecteur d'embedding.
Optimisée pour faible consommation d'API Gemini.
"""

import json
import logging
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.config import GOOGLE_GENAI_API_KEY
from sentence_transformers import SentenceTransformer


class JobEmbeddingAgent(BaseAgent):
    """
    Transforme une offre d'emploi JSON en texte nettoyé et vectorisé avec BERT.
    Retourne uniquement le texte embedding_ready_corpus et le vecteur associé.
    """

    def __init__(self, model: str = "gemini-2.5-pro", embedding_model_name: str = "all-MiniLM-L6-v2"):
        if not GOOGLE_GENAI_API_KEY:
            raise ValueError("La clé API GOOGLE_GENAI_API_KEY est manquante.")
        super().__init__(api_key=GOOGLE_GENAI_API_KEY, model=model)
        self.logger = logging.getLogger(__name__)
        self.embedding_model = SentenceTransformer(embedding_model_name)

    # --------------------------
    # Prompt minimal et efficace
    # --------------------------
    def _build_prompt(self, data: Dict[str, Any]) -> str:
        """
        Génère un prompt minimaliste pour produire un corpus nettoyé prêt pour embedding.
        """
        return f"""
You are a text preprocessing expert. Transform the following job offer into a single, clean, embedding-ready corpus.

### Instructions:
- Combine all relevant text fields (title, description, skills, etc.)
- Translate to English if needed.
- Convert to lowercase.
- Remove punctuation, special characters, and stopwords.
- Apply lemmatization.
- Output only one continuous clean text string.
- Do NOT return JSON or explanations — only the final text.

### Job data:
{json.dumps(data, ensure_ascii=False)}
"""

    # --------------------------
    # Traitement principal
    # --------------------------
    def process_job_json(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Traite un job JSON et renvoie :
        - embedding_ready_corpus : texte nettoyé
        - embedding_vector : vecteur BERT
        """
        prompt = self._build_prompt(job_data)

        try:
            raw_response = self.ask(prompt)

            # Nettoyage du texte renvoyé
            corpus = raw_response.strip().strip('"').strip("'")

            if not corpus:
                raise ValueError("Le corpus généré est vide.")

            # Vectorisation avec SentenceTransformer
            vector = self.embedding_model.encode(corpus).tolist()

            return {
                "job_id": job_data.get("id"),
                "embedding_ready_corpus": corpus,
                "embedding_vector": vector
            }

        except Exception as e:
            self.logger.exception("Erreur pendant le traitement du job.")
            return {"error": str(e)}


# -------------------------------
# Exemple d'utilisation directe
# -------------------------------
if __name__ == "__main__":
    sample_job = {
        "id": "job_001",
        "title": "Développeur Python",
        "description": "Nous recherchons un développeur Python expérimenté en Django et API REST.",
        "contract": "CDI",
        "experience": "2-3 ans",
        "skills": ["Python", "Django", "REST", "Git"],
        "industry": "Informatique / Software"
    }

    agent = JobEmbeddingAgent()
    result = agent.process_job_json(sample_job)

    print("\n=== Résultat ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))
