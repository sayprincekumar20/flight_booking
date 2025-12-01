from fastapi import HTTPException
from models import User
from database import db

# Simple token storage
active_tokens = {}

def verify_token(token: str) -> User:
    """Verify token and return user if valid"""
    user_email = active_tokens.get(token)
    if user_email and user_email in db.users:
        user_data = db.users[user_email]
        return User(**user_data)
    return None

def get_current_user(token: str) -> User:
    """Dependency to get current user from token"""
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user