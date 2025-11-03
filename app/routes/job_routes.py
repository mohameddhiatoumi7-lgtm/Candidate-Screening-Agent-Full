from fastapi import APIRouter, UploadFile, File, HTTPException, Body
from pydantic import Field
import json
from app.orchestrator.crew_tasks import JobParserTask
from app.core.database import db, obj_id_to_str
from app.schemas.job_schema import JobOffer
from typing import List, Optional
from app.schemas.user_schema import PyObjectId
from bson import ObjectId
import datetime

# Import the agent
from app.agents.cover_letter import CoverLetterAgent

# Model for creating a job, which is just JobOffer without the ID
class JobOfferCreate(JobOffer):
    id: Optional[PyObjectId] = Field(None, alias="_id")

router = APIRouter(prefix="/jobs", tags=["Jobs"])

job_task = JobParserTask()

@router.post("/", response_model=JobOffer)
async def create_job_offer(job: JobOfferCreate = Body(...)):
    """
    Create a new job offer and save it to the database.
    """
    job_dict = job.dict()
    result = await db.job_offers.insert_one(job_dict)
    created_job = await db.job_offers.find_one({"_id": result.inserted_id})
    return obj_id_to_str(created_job)

@router.get("/", response_model=List[JobOffer])
async def get_all_jobs():
    """
    Get all job offers from the database.
    """
    jobs_cursor = db.job_offers.find().limit(200)
    jobs = await jobs_cursor.to_list(length=200)
    return obj_id_to_str(jobs)

@router.get("/{job_id}", response_model=JobOffer)
async def get_job_by_id(job_id: str):
    """
    Get a single job offer by its ID.
    """
    job = await db.job_offers.find_one({"_id": ObjectId(job_id)})
    if not job:
        raise HTTPException(status_code=404, detail="Job offer not found")
    return obj_id_to_str(job)

@router.post("/{job_id}/apply")
async def apply_for_job(job_id: str, candidate_email: str = Body(..., embed=True)):
    """
    Apply for a job, record the application, and generate a cover letter.
    """
    # 1. Fetch Job and Candidate data
    job = await db.job_offers.find_one({"_id": ObjectId(job_id)})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    # Assuming the parsed CV is stored in 'parsed_cvs' with the user's email
    candidate_cv = await db.parsed_cvs.find_one({"personal_info.email": candidate_email})
    if not candidate_cv:
        raise HTTPException(status_code=404, detail=f"CV for candidate {candidate_email} not found.")

    # 2. Record the application
    application_data = {
        "job_id": ObjectId(job_id),
        "candidate_email": candidate_email,
        "application_date": datetime.datetime.utcnow()
    }
    await db.job_applications.insert_one(application_data)

    # 3. Activate Cover Letter Agent
    cover_letter_agent = CoverLetterAgent()
    generated_letter = cover_letter_agent.generate_letter(cv_json=candidate_cv, job_json=job)

    return {
        "message": "Application successful!",
        "cover_letter": generated_letter
    }


@router.post("/parse")
async def parse_job(job_file: UploadFile = File(...)):
    """
    Parse a JSON file containing one or more job descriptions.
    """
    if job_file.content_type != "application/json":
        raise HTTPException(status_code=400, detail="Job file must be a JSON file.")
    
    job_bytes = await job_file.read()
    if not job_bytes:
        raise HTTPException(status_code=400, detail="Uploaded job file is empty.")
    
    try:
        jobs_list = json.loads(job_bytes.decode("utf-8"))
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
    
    if not isinstance(jobs_list, list):
        jobs_list = [jobs_list]
    
    parsed_jobs = job_task.run_from_list(jobs_list)
    return parsed_jobs
