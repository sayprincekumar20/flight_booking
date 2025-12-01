from fastapi import APIRouter, HTTPException
from datetime import datetime
import uuid
from models import UserCreate, LoginRequest, LoginResponse, User, UserType
from database import db
from dependencies import active_tokens

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    user_data = db.users.get(login_data.email)
    if not user_data or user_data["password"] != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate simple token
    token = str(uuid.uuid4())
    active_tokens[token] = login_data.email
    
    user = User(**user_data)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }

@router.post("/signup", response_model=LoginResponse)
async def signup(user_data: UserCreate):
    if user_data.email in db.users:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    new_user = {
        "id": len(db.users) + 1,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "phone": user_data.phone,
        "loyalty_tier": "standard",
        "user_type": UserType.NEW_USER,
        "password": user_data.password,
        "created_at": datetime.utcnow()
    }
    
    db.users[user_data.email] = new_user
    
    # Generate token
    token = str(uuid.uuid4())
    active_tokens[token] = user_data.email
    
    user = User(**new_user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }