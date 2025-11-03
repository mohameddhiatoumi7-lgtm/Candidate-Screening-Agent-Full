from fastapi import APIRouter, HTTPException, Body
from app.schemas.job_application_schema import JobApplication
from app.schemas.job_schema import JobOffer
from app.core.database import db
from bson import ObjectId
from bson.errors import InvalidId
from app.orchestrator.crew_tasks import CoverLetterTask
from app.agents.cv_parser import CVParserAgent
import fitz
from app.core.config import MONGO_URI, MONGO_DB_NAME

router = APIRouter()

@router.post("/job-applications", response_model=JobApplication)
async def create_job_application(job_application: JobApplication):
    if job_application.candidate_id and job_application.full_name and job_application.job_offer and job_application.cv_json:
        job_application_dict = job_application.dict(by_alias=True)
        result = await db.job_applications.insert_one(job_application_dict)
        # Récupérer le document inséré pour garantir cohérence et champs générés
        created = await db.job_applications.find_one({"_id": result.inserted_id})
        return JobApplication(**created)
    else:
        raise HTTPException(status_code=400, detail="Missing required fields for job application.")

@router.get("/job-applications/{application_id}", response_model=JobApplication)
async def get_job_application(application_id: str):
    print(f"Configuration MongoDB - URI: {MONGO_URI}, Base: {MONGO_DB_NAME}")
    print(f"Recherche dans la base {MONGO_DB_NAME}, collection: job_applications")
    print(f"Recherche pour l'id : {application_id}")
    try:
        obj_id = ObjectId(application_id)
    except InvalidId:
        print("Format d'ObjectId invalide")
        raise HTTPException(status_code=400, detail="Invalid application id format")
    
    # Vérifier que la collection existe
    collections = await db.list_collection_names()
    print(f"Collections disponibles : {collections}")
    
    application = await db.job_applications.find_one({"_id": obj_id})
    print(f"Résultat MongoDB (ObjectId) : {application}")
    if not application:
        # Essai avec l'ID en tant que chaîne
        application = await db.job_applications.find_one({"_id": application_id})
        print(f"Résultat MongoDB (str) : {application}")
    if application:
        return JobApplication(**application)
    print("Aucune candidature trouvée pour cet identifiant")
    raise HTTPException(status_code=404, detail="Job application not found")

@router.post("/job-applications/{application_id}/generate-cover-letter")
async def generate_cover_letter_for_application(application_id: str):
    # Try ObjectId first
    try:
        application = await db.job_applications.find_one({"_id": ObjectId(application_id)})
    except Exception:
        application = None
    if not application:
        # Try as string
        application = await db.job_applications.find_one({"_id": application_id})
    print(f"Recherche lettre de motivation pour id : {application_id}")
    print(f"Résultat MongoDB : {application}")
    if not application:
        raise HTTPException(status_code=404, detail="Job application not found")

    if not application.get('cv_json'):
        raise HTTPException(status_code=400, detail="CV not parsed for this application")

    cover_letter_task = CoverLetterTask()
    cover_letter = cover_letter_task.run(application['cv_json'], application['job_offer'])

    return {"cover_letter": cover_letter}