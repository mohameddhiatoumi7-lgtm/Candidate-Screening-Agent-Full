from fastapi import APIRouter, File, UploadFile, HTTPException, Request

import os
import tempfile
import schema as sch
import model as mdl
import api as api

router = APIRouter()
ALLOWED_MIME = ['application/pdf']
ALLOWED_EXTENSION = ['.pdf']

#  Main CV upload endpoint
@router.post("/upload-cv/")
async def upload_cv(request: Request, file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    file_bytes = await file.read()
    if not sch.is_pdf(file_bytes, file.filename, ALLOWED_MIME, ALLOWED_EXTENSION):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(file_bytes)
            tmp_path = tmp_file.name

        #  Get the model from app state
        nlp_model = request.app.state.nlp_model
        result = api.extract_full_cv_info(tmp_path, nlp_model)

        return mdl.convert_JSON(result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)