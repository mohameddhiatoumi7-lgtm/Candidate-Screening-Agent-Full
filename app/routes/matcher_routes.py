from fastapi import APIRouter
from app.orchestrator.crew_tasks import MatcherTask
from pydantic import BaseModel
from typing import Any

router = APIRouter(tags=["Matcher"])

matcher_task = MatcherTask()

class MatchInput(BaseModel):
    cv_json: Any
    job_json: Any

@router.post("/match")
async def compute_match(data: MatchInput):
    """
    Compare un CV et une offre d'emploi pour calculer un score de correspondance.
    """
    match_result = matcher_task.run(data.cv_json, data.job_json)
    return match_result
