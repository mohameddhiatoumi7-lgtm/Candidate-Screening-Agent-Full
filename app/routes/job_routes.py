from fastapi import APIRouter, UploadFile, File, HTTPException
import json
from app.orchestrator.crew_tasks import JobParserTask

router = APIRouter(prefix="/jobs", tags=["Job Parser"])

job_task = JobParserTask()

@router.post("/parse")
async def parse_job(job_file: UploadFile = File(...)):
    """
    Parse un fichier JSON contenant une ou plusieurs descriptions de jobs.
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
