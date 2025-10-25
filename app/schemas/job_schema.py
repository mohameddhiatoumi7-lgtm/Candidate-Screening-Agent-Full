from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from bson import ObjectId
from app.schemas.user_schema import PyObjectId

class JobSchema(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    recruiter_id: PyObjectId
    title: str
    company: str
    location: str
    employment_type: str
    experience_required: str
    education_required: str
    skills_required: List[str]
    responsibilities: List[str]
    benefits: List[str]
    description: str
    domain: str
    salary: Optional[str] = None
    posted_date: Optional[str] = None

    class Config:
        json_encoders = {ObjectId: str}
        orm_mode = True

class JobOfferInput(BaseModel):
    """
    Represents the data submitted by a recruiter when creating a new job offer.
    This is the input for the embedding process.
    """
    title: str
    company: Optional[str] = None
    location: str
    description: str
    employment_type: Optional[str] = None
    experience_required: Optional[str] = None
    domain: Optional[str] = None
    salary: Optional[str] = None

    class Config:
        orm_mode = True