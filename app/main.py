from fastapi import FastAPI
from app.routes.career_booster_routes import router as career_booster_router
from fastapi.middleware.cors import CORSMiddleware

# Import des routes
from app.routes.workflow_routes import router as workflow_router
from app.routes.cv_routes import router as cv_router
from app.routes.job_routes import router as job_router
from app.routes.matcher_routes import router as matcher_router
# from app.routes.interview_routes import router as interview_router
from app.routes.cover_letter_routes import router as cover_letter_router
from app.routes.career_path_routes import router as career_path_router
from app.routes.job_embedding_routes import router as job_embedding_router
from app.routes.feedback_routes import router as feedback_router
from app.routes.user_routes import router as user_router
from app.routes.job_application_routes import router as job_application_router

app = FastAPI(title="Recrutement Intelligent 🚀", version="1.0.0")

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # Spécifier l'origine du frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routes
app.include_router(workflow_router, prefix="/workflow", tags=["Workflow"])
app.include_router(cv_router, prefix="/agents/cv")
app.include_router(job_embedding_router, prefix="/agents/job_embedding")
app.include_router(cover_letter_router, prefix="/agents/cover_letter")
app.include_router(career_path_router, prefix="/agents/career_path")
app.include_router(user_router, prefix="/users")
app.include_router(job_router)
app.include_router(job_application_router)
# app.include_router(matcher_router, prefix="/agents/matcher")
# app.include_router(interview_router, prefix="/agents/interview")
# app.include_router(feedback_router, prefix="/feedback", tags=["Feedback"])
# app.include_router(career_booster_router)

@app.get("/")
async def root():
    return {"message": "Bienvenue sur l'API Recrutement Intelligent 💼"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


