from fastapi import APIRouter, UploadFile, File, HTTPException
from pdfminer.high_level import extract_text
from app.orchestrator.crew_tasks import CVParserTask, CvEmbeddingTask

router = APIRouter(prefix="/cv", tags=["CV Processing"])

cv_parser_task = CVParserTask()
cv_embedding_task = CvEmbeddingTask()

@router.post("/parse-and-embed")
async def parse_and_embed_cv(cv_file: UploadFile = File(...)):
    """
    Parses a PDF CV, processes it for NLP, and returns a structured JSON ready for embedding.
    """
    if cv_file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="CV must be a PDF file.")
    
    try:
        cv_bytes = await cv_file.read()
        if not cv_bytes:
            raise HTTPException(status_code=400, detail="Uploaded CV file is empty.")
        
        # Utiliser un gestionnaire de contexte pour le fichier temporaire
        with open("temp_cv.pdf", "wb") as f:
            f.write(cv_bytes)
        
        # 1. Extraire le texte du PDF
        cv_text = extract_text("temp_cv.pdf")
        if not cv_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the PDF.")

        # 2. Parser le texte du CV en JSON structuré
        parsed_cv_data = cv_parser_task.run(cv_text)
        if not parsed_cv_data or isinstance(parsed_cv_data, str):
             raise HTTPException(status_code=500, detail=f"Failed to parse CV text. Raw output: {parsed_cv_data}")

        # 3. Traiter le JSON pour l'embedding
        embedding_ready_data = cv_embedding_task.run(parsed_cv_data)
        if "error" in embedding_ready_data:
            raise HTTPException(status_code=500, detail=f"Failed during the embedding preparation step: {embedding_ready_data.get('message')}")

        return embedding_ready_data

    except HTTPException as e:
        # Re-lever les exceptions HTTP pour que FastAPI les gère
        raise e
    except Exception as e:
        # Gérer les erreurs inattendues
        # Idéalement, logger l'erreur ici
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
