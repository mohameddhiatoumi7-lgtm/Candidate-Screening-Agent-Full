import json
from pathlib import Path
from models.models import Job
from services.db_service import ingest_jobs

JOBS_FILE = Path("data/jobs.json")

def add_job(job_data: dict) -> dict:
    """Add a single Job to jobs.json and ingest only that new Job."""
    job = Job(**job_data)

    # Ensure the file exists
    if not JOBS_FILE.exists():
        JOBS_FILE.write_text("[]", encoding="utf-8")

    # Load existing Jobs (for writing only)
    with JOBS_FILE.open("r", encoding="utf-8") as f:
        jobs = json.load(f)

    job_id = job.job_offer_id["$oid"]

    # Check for duplicates by _id.$oid
    if any(existing["_id"]["$oid"] == job_id for existing in jobs):
        return {"message": f"Job with id {job_id} already exists.", "status": "skipped"}

    # Append the new Job
    jobs.append(job.model_dump())

    # Save back to jobs.json
    with JOBS_FILE.open("w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    # Ingest ONLY the new Job
    try:
        ingest_jobs([job.model_dump()])
    except Exception as e:
        print(f"Job ingestion failed: {e}")
        return {"message": "Job added, but ingestion failed", "error": str(e)}

    return {"message": "Job added and ingested successfully"}
