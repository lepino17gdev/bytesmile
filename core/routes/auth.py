"""
core/routes/auth.py
-------------------
ByteSmile Authentication Routes
- User registration with DB-based roles
- Login with JWT
- Token verification
"""

from fastapi import APIRouter, HTTPException, Depends, status, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.db import SessionLocal
from core.models.user import User
from core.models.role import Role
from werkzeug.security import generate_password_hash, check_password_hash
from jose import JWTError, jwt
from datetime import datetime, timedelta
from core.utils.auth_utils import get_current_user
from core.utils.safe_import import safe_import
import os

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))


# 🧱 Pydantic Schemas
class RegisterRequest(BaseModel):
    username: str | None = None
    password: str
    role: str | None = None
    token: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


# 🔐 Utility: Token creation
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    print(f"ACCESS_TOKEN_EXPIRE_MINUTES: {ACCESS_TOKEN_EXPIRE_MINUTES}")
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# 🧍 REGISTER endpoint (now using core_roles)
@router.post("/register")
def register(data: RegisterRequest, current_user: User = Depends(get_current_user)):
    """
    Registers a new user.
    - If admin/manager: open registration for any role.
    - Otherwise: requires a valid invite token.
    """
    db = SessionLocal()

    # 🔐 1. Allow admins/managers to register directly
    user_role = current_user.role.name if current_user and current_user.role else None
    if user_role in ["admin", "manager"]:
        # Direct registration (old logic)
        role = db.query(Role).filter_by(name=data.role).first()
        if not role:
            db.close()
            raise HTTPException(status_code=400, detail=f"Role '{data.role}' does not exist")

        if db.query(User).filter_by(username=data.username).first():
            db.close()
            raise HTTPException(status_code=400, detail="Username already taken")

        new_user = User(
            username=data.username,
            password_hash=generate_password_hash(data.password),
            role_id=role.id
        )
        db.add(new_user)
        db.commit()
        db.close()
        return {"message": f"User '{data.username}' registered successfully with role '{data.role}'"}

    # 🚫 2. For everyone else, enforce invite-only flow
    else:
        from core.utils.invite_utils import decode_invite_token

        if not hasattr(data, "token") or not data.token:
            db.close()
            raise HTTPException(status_code=403, detail="Registration requires an invite token")

        token_data = decode_invite_token(data.token)
        if not token_data:
            db.close()
            raise HTTPException(status_code=400, detail="Invalid or expired invite token")

        role = db.query(Role).filter_by(name=token_data["role"]).first()
        if not role:
            db.close()
            raise HTTPException(status_code=400, detail="Invalid role in invite token")

        if db.query(User).filter_by(username=token_data["email"]).first():
            db.close()
            raise HTTPException(status_code=400, detail="User already exists")

        new_user = User(
            username=token_data["email"],
            password_hash=generate_password_hash(data.password),
            role_id=role.id
        )
        db.add(new_user)
        db.commit()
        db.close()
        return {"message": f"User '{token_data['email']}' registered successfully via invite as '{token_data['role']}'"}

@router.post("/logout")
def logout(response: Response):
    """
    Logs out user by deleting the access_token cookie.
    """
    response.delete_cookie("access_token", path="/")
    return {"message": "Logged out successfully"}

# 🔑 LOGIN endpoint
@router.post("/login")
def login(data: LoginRequest):
    db = SessionLocal()

    # 1) Authenticate user
    user = db.query(User).filter_by(username=data.username).first()
    if not user or not check_password_hash(user.password_hash, data.password):
        db.close()
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # 2) Check invite access using safe_import
    try:
        Invites = safe_import("model_staff_invites", "models", "Invites")

        if Invites:  # Only if module is installed
            invite = db.query(Invites).filter_by(email=user.username).first()
            print("Invite:", invite)

            if invite and invite.is_access_allowed is False:
                db.close()
                raise HTTPException(
                    status_code=403,
                    detail="Access revoked. Please contact your administrator."
                )
    except HTTPException:
        # IMPORTANT: re-raise so FastAPI handles it correctly
        raise
    except Exception as e:
        print(f"⚠️ Login invite-check skipped: {e}")

    # 3) Generate JWT token
    token = create_access_token({
        "sub": user.username,
        "role": user.role.name
    })

    db.close()

    # 4) Return cookie
    response = JSONResponse({"message": "Login successful"})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,  # True in production
        samesite="Lax",
        path="/"
    )
    return response


