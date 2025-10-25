# app/routes/workflow_routes.py
from fastapi import APIRouter, UploadFile, File
from app.agents.cv_parser import CVParserAgent
from app.agents.cv_embedding import CvEmbeddingAgent
from app.core.database import db
from app.core.config import GOOGLE_GENAI_API_KEY
from pydantic import BaseModel
import json
# from app.orchestrator.crew_workflow import run_workflow
from pdfminer.high_level import extract_text

router = APIRouter()

@router.post("/upload_cv")
async def upload_cv(cv_file: UploadFile = File(...)):
    # Vérifier le type de fichier
    if cv_file.content_type != "application/pdf":
        return {"error": "Le CV doit être au format PDF."}
    
    # Sauvegarder temporairement le fichier
    cv_bytes = await cv_file.read()
    temp_path = "temp_cv.pdf"
    with open(temp_path, "wb") as f:
        f.write(cv_bytes)
    
    # Extraire le texte du CV
    cv_text = extract_text(temp_path)

    # --- Agent de parsing ---
    parser_agent = CVParserAgent(api_key=GOOGLE_GENAI_API_KEY)
    parsed_cv = parser_agent.parse_cv(cv_text)
    # Stocker le résultat du parsing dans MongoDB
    parsed_cv_id = await db["parsed_cvs"].insert_one(parsed_cv)

    # --- Agent d'embedding ---
    embedding_agent = CvEmbeddingAgent()
    embedding_result = embedding_agent.process_cv_json(parsed_cv)
    # Stocker l'embedding dans MongoDB
    embedding_id = await db["cv_embeddings"].insert_one(embedding_result)

    return {
        "parsed_cv_id": str(parsed_cv_id.inserted_id),
        "embedding_id": str(embedding_id.inserted_id),
        "message": "CV traité et stocké avec succès."
    }

@router.post("/process_files")
async def process_files(cv_file: UploadFile = File(...), jobs_file: UploadFile = File(...)):
    # --- Extraire texte du CV PDF ---
    if cv_file.content_type != "application/pdf":
        return {"error": "CV must be a PDF file."}
    
    cv_bytes = await cv_file.read()
    with open("temp_cv.pdf", "wb") as f:
        f.write(cv_bytes)
    
    cv_text = extract_text("temp_cv.pdf")
    
    # --- Charger offres d'emploi depuis JSON ---
    jobs_bytes = await jobs_file.read()
    try:
        jobs_list = json.loads(jobs_bytes)
        if not isinstance(jobs_list, list):
            return {"error": "Jobs JSON must contain a list of job offers."}
    except Exception as e:
        return {"error": f"Invalid JSON file: {e}"}
    
    # --- Pour chaque offre, exécuter le workflow ---
    results = []
    for job in jobs_list:
        job_text = json.dumps(job)  # transformer chaque offre en string pour l'agent
        # result = run_workflow(cv_text, job_text)  # Ligne supprimée car la fonction n'existe pas
        # results.append(result)
        # Si besoin, ajouter ici le traitement souhaité pour chaque job
    return results