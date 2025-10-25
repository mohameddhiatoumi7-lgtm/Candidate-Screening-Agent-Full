from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import json
from app.orchestrator.crew_tasks import CareerPathTask

router = APIRouter(prefix="/career_path", tags=["Career Path Recommendation"])

career_task = CareerPathTask()

@router.post("/recommend")
async def generate_career_path(file: UploadFile = File(...)):
    """
    Génère des trajectoires de carrière personnalisées à partir d’un CV structuré.
    Reçoit le CV au format JSON via multipart/form-data.
    """
    # Vérifier que le fichier est bien un JSON
    if file.content_type != "application/json":
        raise HTTPException(status_code=400, detail="Le fichier doit être un JSON")

    try:
        # Lire le contenu du fichier et parser en dict Python
        content = await file.read()
        cv_json = json.loads(content)

        # Appeler la tâche CareerPathTask
        career_paths = career_task.run(cv_json)

        return JSONResponse(content=career_paths)

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Le fichier JSON est invalide")
