from fastapi import APIRouter, HTTPException
import json
from typing import List
from services.cv_services import add_cv
from services.job_service import add_job
#from services.db_service import ingest_jobs, ingest_cvs
from services.matching_service import match_cv_to_jobs , match_jobs_to_cvs
from models.models import Match

router = APIRouter(prefix="/api", tags=["matching"])

@router.post("/add-cv")
def add_cv_route(cv: dict):
    """API endpoint to add and ingest a single CV"""
    return add_cv(cv)

@router.post("/add-job")
def add_job_route(job: dict):
    """API endpoint to add and ingest a single Job"""
    return add_job(job)

#@router.post("/ingest")
#def ingest_data():
#    try:
#        with open("data/jobs.json", "r") as f:
#            jobs = json.load(f)
#        with open("data/cvs.json", "r") as f:
#            cvs = json.load(f)
#        ingest_jobs(jobs)
#        ingest_cvs(cvs)
#        return {"status": "Data ingested successfully"}
#    except FileNotFoundError as e:
#        raise HTTPException(status_code=404, detail=f"Data files not found: {str(e)}")
#    except Exception as e:
#        raise HTTPException(status_code=500, detail=str(e))

@router.get("/match/{cv_id}", response_model=List[Match])
def get_matches(cv_id: str):
    try:
        matches = match_cv_to_jobs(cv_id)
        return matches
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/match/job/{job_id}", response_model=List[Match])
def get_job_matches(job_id: str):
    try:
        matches = match_jobs_to_cvs(job_id)
        return matches
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
