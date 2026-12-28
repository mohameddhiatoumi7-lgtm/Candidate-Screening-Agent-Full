from fastapi import FastAPI
from api.routes import router
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn
import os

load_dotenv()

app = FastAPI(
    title="CV-Job Matching API",
    description="API for matching CVs to job offers using embeddings and LLM",
    version="1.0",
    root_path="/app2"
)

app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    port = int(os.getenv("PORT"))
    uvicorn.run(app, host="0.0.0.0", port=port)