# app/orchestrator/crew_tasks.py

from crewai import Task
from typing import List, Dict
from app.core.config import GOOGLE_GENAI_API_KEY

# Import des agents
from app.agents.cv_parser import CVParserAgent
from app.agents.job_parser import JobParserAgent
from app.agents.matcher import MatcherAgent
# from app.agents.interview import InterviewAgent
from app.agents.cover_letter import CoverLetterAgent
from app.agents.career_path import CareerPathAgent  # 🆕 Nouvel agent
from app.agents.cv_embedding import CvEmbeddingAgent
from app.agents.job_embedding import JobEmbeddingAgent
from app.core.database import db
import motor.motor_asyncio

from app.agents.job_embedding import JobEmbeddingAgent
from app.agents.career_booster import CareerBoosterAgent
from app.agents.market_trends import MarketTrendsAgent
from app.agents.learning_path import LearningPathAgent
from app.agents.motivation import MotivationAgent
from app.agents.cv_parser import CVParserAgent

class CareerBoosterTask:
    def __init__(self, api_key=None):
        if api_key is None:
            from app.core.config import GOOGLE_GENAI_API_KEY
            api_key = GOOGLE_GENAI_API_KEY
        self.cv_parser = CVParserAgent(api_key)
        self.market_trends = MarketTrendsAgent(api_key)
        self.career_booster = CareerBoosterAgent(api_key)
        self.learning_path = LearningPathAgent(api_key)
        self.motivation = MotivationAgent(api_key)

    def run(self, cv_json, aspirations):
        # 1. Parse CV (si nécessaire)
        parsed_cv = cv_json  # Supposons déjà parsé
        # 2. Analyse du marché
        market_info = self.market_trends.analyze(aspirations)
        # 3. Gap analysis
        gaps = self.career_booster.gap_analysis(parsed_cv, aspirations, market_info)
        # 4. Recommandations de formation
        learning = self.learning_path.recommend(gaps)
        # 5. Message de motivation
        motivation_msg = self.motivation.generate(parsed_cv, aspirations)
        # 6. Génération du plan
        plan = self.career_booster.generate_plan(parsed_cv, aspirations, market_info, gaps)
        # 7. Retourne le plan complet
        return {
            "plan": plan,
            "learning": learning,
            "motivation": motivation_msg,
            "market_info": market_info,
            "gaps": gaps
        }



# ==========================================================
# =============   TASK 1 — CV PARSER TASK =================
# ==========================================================

class CVParserTask(Task):
    description: str = "Parse candidate CV text into structured JSON"
    expected_output: dict = {"type": "json"}

    def run(self, cv_text: str) -> dict:
        """
        Analyse le texte brut du CV et renvoie un JSON structuré
        """
        agent = CVParserAgent(GOOGLE_GENAI_API_KEY)
        return agent.parse_cv(cv_text)


# ==========================================================
# =============   TASK 2 — JOB PARSER TASK =================
# ==========================================================

class JobParserTask(Task):
    description: str = "Parse job description(s) into structured JSON"
    expected_output: dict = {"type": "json"}

    def run(self, job_text: str) -> dict:
        """
        Analyse un texte unique de description de job et renvoie un JSON structuré
        """
        agent = JobParserAgent(GOOGLE_GENAI_API_KEY)
        return agent.parse_job(job_text)

    def run_from_list(self, jobs_list: List[Dict]) -> List[Dict]:
        """
        Analyse une liste de jobs (ex: provenant d’un fichier JSON)
        """
        agent = JobParserAgent(GOOGLE_GENAI_API_KEY)
        parsed_jobs = []

        for job in jobs_list:
            description = job.get("description", "")
            parsed_job = agent.parse_job(description)

            # Compléter les informations manquantes
            parsed_job["title"] = parsed_job.get("title") or job.get("title", "")
            parsed_job["company"] = parsed_job.get("company") or job.get("companyName", "")
            parsed_job["location"] = parsed_job.get("location") or job.get("location", "")
            parsed_job["domain"] = parsed_job.get("domain") or job.get("sector", "Unknown")
            parsed_job["employment_type"] = parsed_job.get("employment_type") or job.get("contractType", "")
            parsed_job["experience_required"] = parsed_job.get("experience_required") or job.get("experienceLevel", "")
            parsed_job["description"] = parsed_job.get("description") or description
            parsed_job["benefits"] = parsed_job.get("benefits") or job.get("benefits", [])

            parsed_jobs.append(parsed_job)

        return parsed_jobs





# ==========================================================
# =============   TASK 5 — COVER LETTER TASK ===============
# ==========================================================

class CoverLetterTask(Task):
    description: str = "Generate a cover letter based on CV and job"
    expected_output: dict = {"type": "text"}

    def run(self, cv_json: dict, job_json: dict) -> str:
        """
        Génère une lettre de motivation personnalisée selon le CV et le job
        """
        agent = CoverLetterAgent(GOOGLE_GENAI_API_KEY)
        return agent.generate_letter(cv_json, job_json)




# ==========================================================
# =============   TASK 7 — CV EMBEDDING TASK ===============
# ==========================================================

class CvEmbeddingTask(Task):
    description: str = "Process a parsed CV JSON to extract key info and create an embedding-ready corpus."
    expected_output: dict = {"type": "json"}

    def run(self, cv_data: dict) -> dict:
        """
        Takes a parsed CV JSON and returns a dictionary with extracted data and a clean corpus for embeddings.
        """
        agent = CvEmbeddingAgent()
        return agent.process_cv_json(cv_data)


# ==========================================================
# =============   TASK 8 — JOB EMBEDDING TASK ===============
# ==========================================================
class JobEmbeddingTask(Task):
    description: str = "Process a parsed job JSON to extract key info and create an embedding-ready corpus."
    expected_output: dict = {"type": "json"}

    def run(self, job_data: dict) -> dict:
        """
        Takes a parsed job JSON and returns a dictionary with extracted data and a clean corpus for embeddings.
        """
        agent = JobEmbeddingAgent(model="gemini-2.5-pro")  # ⚡ Passer le modèle correct ici
        return agent.process_job_json(job_data)


async def job_offer_parse_and_embed_task(job_offer_data: dict):
    """
    Workflow pour traiter une nouvelle offre d'emploi :
    - Enregistre l'offre dans la collection 'job_offers'
    - Génère le corpus embedding et le stocke dans 'job_embeddings'
    """
    # Use the global db object
    job_offers_collection = db["job_offers"]
    job_embeddings_collection = db["job_embeddings"]

    # 1. Enregistrer l'offre brute
    job_offer_to_insert = job_offer_data.copy()
    job_offer_insert_result = await job_offers_collection.insert_one(job_offer_to_insert)
    job_offer_id = job_offer_insert_result.inserted_id

    # 2. Générer l'embedding ready corpus
    embedding_agent = JobEmbeddingAgent()
    embedding_result = embedding_agent.process_job_json(job_offer_data)

    # 3. Stocker l'embedding dans une autre collection
    embedding_doc = {
        "job_offer_id": job_offer_id,
        "embedding_ready_corpus": embedding_result.get("embedding_ready_corpus"),
        "structured_extraction": embedding_result.get("structured_extraction"),
        "original_json": embedding_result.get("original_json"),
    }
    embedding_insert_result = await job_embeddings_collection.insert_one(embedding_doc)
    embedding_id = embedding_insert_result.inserted_id

    return {
        "job_offer_id": str(job_offer_id),
        "embedding_id": str(embedding_id),
        "embedding_result": embedding_result
    }

















































async def cv_parse_and_embed_task(cv_text: str):
    """
    Parse le texte du CV et génère l'embedding, puis stocke les deux dans MongoDB.
    Retourne les IDs et les résultats.
    """
    # --- Agent de parsing ---
    parser_agent = CVParserAgent(api_key=GOOGLE_GENAI_API_KEY)
    parsed_cv = parser_agent.parse_cv(cv_text)
    parsed_cv_id = await db["parsed_cvs"].insert_one(parsed_cv)

    # --- Agent d'embedding ---
    embedding_agent = CvEmbeddingAgent(api_key=GOOGLE_GENAI_API_KEY)
    embedding_result = embedding_agent.process_cv_json(parsed_cv)
    embedding_id = await db["cv_embedding_db"].insert_one(embedding_result)

    return {
        "parsed_cv_id": str(parsed_cv_id.inserted_id),
        "embedding_id": str(embedding_id.inserted_id),
        "parsed_cv": parsed_cv,
        "embedding": embedding_result,
        "message": "CV traité et stocké avec succès."
    }




# ==========================================================
# =============   TASK 3 — MATCHER TASK ====================
# ==========================================================

class MatcherTask(Task):
    description: str = "Compare CV JSON with job JSON and compute match"
    expected_output: dict = {"type": "json"}

    def run(self, cv_json: dict, job_json: dict) -> dict:
        """
        Compare les informations du CV et du job pour estimer le matching
        """
        agent = MatcherAgent(GOOGLE_GENAI_API_KEY)
        return agent.compute_match(cv_json, job_json)
    


    
# ==========================================================
# =============   TASK 4 — INTERVIEW TASK ==================
# ==========================================================

# class InterviewTask(Task):
#     description: str = "Generate interview questions based on CV and job"
#     expected_output: dict = {"type": "json"}

#     def run(self, cv_json: dict, job_json: dict) -> dict:
#         """
#         Génère des questions d’entretien pertinentes selon le CV et le job
#         """
#         agent = InterviewAgent(GOOGLE_GENAI_API_KEY)
#         return agent.generate_questions(cv_json, job_json)




# ==========================================================
# =============   TASK 6 — CAREER PATH TASK 🆕 ==============
# ==========================================================

class CareerPathTask(Task):
    description: str = "Generate personalized career path suggestions for a candidate"
    expected_output: dict = {"type": "json"}

    def run(self, cv_json: dict, difficulty: str = "moyen") -> dict:
        agent = CareerPathAgent(GOOGLE_GENAI_API_KEY)
        return agent.generate_career_path(cv_json, difficulty=difficulty)

