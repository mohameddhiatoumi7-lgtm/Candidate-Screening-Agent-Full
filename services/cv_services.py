import json
from pathlib import Path
from models.models import CV
from services.db_service import ingest_cvs

CVS_FILE = Path("data/cvs.json")

def add_cv(cv_data: dict) -> dict:
    """Add a single CV to cvs.json and ingest only that new CV."""
    cv = CV(**cv_data)  # Validate input

    # Ensure the file exists
    if not CVS_FILE.exists():
        CVS_FILE.write_text("[]", encoding="utf-8")

    # Load existing CVs (for writing only)
    with CVS_FILE.open("r", encoding="utf-8") as f:
        cvs = json.load(f)
    
    cv_id = cv._id["$oid"]

    # Check for duplicates by _id.$oid
    if any(existing["_id"]["$oid"] == cv_id for existing in cvs):
        return {"message": f"CV with id {cv_id} already exists.", "status": "skipped"}

    # Append the new CV
    cvs.append(cv.model_dump())

    # Save back to cvs.json
    with CVS_FILE.open("w", encoding="utf-8") as f:
        json.dump(cvs, f, indent=2, ensure_ascii=False)

    # Ingest ONLY the new CV, not the entire list
    try:
        ingest_cvs([cv.model_dump()])
    except Exception as e:
        print(f"CV ingestion failed: {e}")
        return {"message": "CV added, but ingestion failed", "error": str(e)}

    return {"message": "CV added and ingested successfully"}
