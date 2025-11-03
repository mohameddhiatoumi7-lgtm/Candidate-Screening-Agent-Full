from fastapi import APIRouter
from app.orchestrator.crew_tasks import MatcherTask
from pydantic import BaseModel
from typing import Any

router = APIRouter(tags=["Matcher"])

matcher_task = MatcherTask()

class MatchInput(BaseModel):
    cv_id: str
    job_id: str

@router.post("/match")
async def compute_match(data: MatchInput):
    """
    Compare un CV et une offre d'emploi via leurs embeddings vectoriels.
    """
    match_result = matcher_task.run(data.cv_id, data.job_id)
    return match_result