"""
core/utils/auth_utils.py
------------------------
Handles JWT authentication, user extraction, and role-based access control (RBAC).
Supports both cookie-based and header-based tokens.
"""

from fastapi import Depends, HTTPException, status, Request
from jose import jwt, JWTError
from core.db import SessionLocal
from core.models.user import User
from core.models.role import Role
from sqlalchemy.orm import joinedload
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")


def get_current_user(request: Request):
    """
    Extracts JWT from either cookies or Authorization header.
    """
    token = request.cookies.get("access_token") or request.headers.get("Authorization")

    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    # Strip 'Bearer ' prefix if present
    if token.startswith("Bearer "):
        token = token.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    db = SessionLocal()
    user = (
        db.query(User)
        .options(joinedload(User.role))
        .filter_by(username=username)
        .first()
    )
    if not user:
        db.close()
        raise HTTPException(status_code=401, detail="User not found")

    user_data = {
        "id": user.id,
        "username": user.username,
        "role": user.role.name if user.role else None,
        "role_id": user.role.id,
    }

    db.close()
    return user_data


def require_roles(*roles):
    """
    Dependency that ensures the current user has one of the allowed roles.
    """
    def role_checker(current_user=Depends(get_current_user)):
        user_role = current_user.get("role")
        if user_role not in roles:
            raise HTTPException(status_code=403, detail="Access forbidden")
        return current_user
    return role_checker
