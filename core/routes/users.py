# core/routes/users.py
from fastapi import APIRouter, HTTPException, Form
from core.db import SessionLocal
from core.models.user import User
from core.models.role import Role
from werkzeug.security import generate_password_hash
from datetime import datetime

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/")
def list_users():
    """Return all active users with role info."""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "full_name": u.full_name,
                "role_id": u.role_id,
                "role": getattr(u.role, "name", None),
                "is_active": u.is_active,
                "position_title": u.position_title,
                "department": u.department,
                "created_at": u.created_at,
            }
            for u in users
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.post("/add")
def add_user(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role_id: int = Form(...),
    full_name: str = Form(None),
    position_title: str = Form(None),
    department: str = Form(None)
):
    """Add a new user."""
    db = SessionLocal()
    try:
        if db.query(User).filter_by(username=username).first():
            raise HTTPException(status_code=400, detail="Username already exists")
        if db.query(User).filter_by(email=email).first():
            raise HTTPException(status_code=400, detail="Email already exists")

        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role_id=role_id,
            full_name=full_name,
            position_title=position_title,
            department=department,
            is_active=True,
            updated_at=datetime.utcnow()
        )
        db.add(new_user)
        db.commit()
        return {"message": f"✅ User '{username}' added successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.put("/{user_id}")
def update_user(
    user_id: int,
    username: str = Form(None),
    email: str = Form(None),
    password: str = Form(None),
    role_id: int = Form(None),
    full_name: str = Form(None),
    position_title: str = Form(None),
    department: str = Form(None),
    is_active: bool = Form(True)
):
    """Update user details."""
    db = SessionLocal()
    try:
        user = db.query(User).get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if username: user.username = username
        if email: user.email = email
        if password: user.password_hash = generate_password_hash(password)
        if role_id: user.role_id = role_id
        if full_name: user.full_name = full_name
        if position_title: user.position_title = position_title
        if department: user.department = department
        user.is_active = is_active
        user.updated_at = datetime.utcnow()

        db.commit()
        return {"message": f"✅ User '{user.username}' updated successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.delete("/{user_id}")
def delete_user(user_id: int):
    """Delete a user."""
    db = SessionLocal()
    try:
        user = db.query(User).get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()
        return {"message": f"🗑️ User '{user.username}' deleted successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
