from fastapi import APIRouter, HTTPException
import json
from typing import List
from services.db_service import ingest_jobs, ingest_cvs
from services.matching_service import match_cv_to_jobs
from models.models import Match

router = APIRouter(prefix="/api", tags=["matching"])

@router.post("/ingest")
def ingest_data():
    try:
        with open("data/jobs.json", "r") as f:
            jobs = json.load(f)
        with open("data/cvs.json", "r") as f:
            cvs = json.load(f)
        ingest_jobs(jobs)
        ingest_cvs(cvs)
        return {"status": "Data ingested successfully"}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=f"Data files not found: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/match/{cv_id}", response_model=List[Match])
def get_matches(cv_id: str):
    try:
        matches = match_cv_to_jobs(cv_id)
        return matches
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))