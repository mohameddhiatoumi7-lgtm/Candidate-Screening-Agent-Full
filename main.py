"""
main.py
--------
This file contains the FastAPI app for CV parsing.
It loads the custom spaCy NER model and exposes a /parse endpoint.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import api as api
from api_rest import router as cv_router
#  Lifespan block: load spaCy model once
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.nlp_model = api.load_spacy_model()
    yield
    print("App shutting down.")
#  App instance with lifespan event
app = FastAPI(
    title="CV Parsing API",
    description="Upload a PDF CV and get structured information.",
    version="1.0.0",
    lifespan=lifespan
)

#  CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Register the routes from api_rest.py
app.include_router(cv_router)