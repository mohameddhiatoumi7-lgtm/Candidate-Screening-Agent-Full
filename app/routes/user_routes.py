from fastapi import APIRouter, Depends, HTTPException, status, Body
from typing import Annotated, Optional, Dict, Any

from app.core.database import db
from app.schemas.user_schema import UserDB, UserCreate

# Security imports
from passlib.context import CryptContext

router = APIRouter(tags=["Users"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Password Utilities ---
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# --- Routes ---

@router.post("/signup", response_model=UserDB)
async def signup(user_create: UserCreate, cv_json: Optional[Dict[str, Any]] = None):
    """
    Handles user registration. CV is required only for the 'candidate' role.
    """
    if await db.users.find_one({"email": user_create.email}):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    if user_create.role == "candidate" and not cv_json:
        raise HTTPException(status_code=400, detail="A CV is required for the candidate role.")

    # Hash password and create user document
    user_data = {
        "full_name": user_create.full_name,
        "email": user_create.email,
        "hashed_password": get_password_hash(user_create.password),
        "role": user_create.role,
        "is_active": True,
        "cv_json": cv_json
    }
    
    result = await db.users.insert_one(user_data)
    created_user = await db.users.find_one({"_id": result.inserted_id})
    return created_user


@router.post("/login", response_model=UserDB)
async def login(form_data: Annotated[dict, Body(...)]):
    """
    Handles user login by verifying email and password.
    Returns the basic user document from the 'users' collection.
    """
    email = form_data.get('email')
    password = form_data.get('password')

    user = await db.users.find_one({"email": email})
    if not user or not verify_password(password, user.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    return UserDB(**user)
