from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="CV-Job Matching API",
    description="API for matching CVs to job offers using embeddings and LLM",
    version="1.0"
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)