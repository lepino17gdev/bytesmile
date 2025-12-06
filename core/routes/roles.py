# core/routes/roles.py
from fastapi import APIRouter, HTTPException, Form
from core.db import SessionLocal
from core.models.role import Role

router = APIRouter(prefix="/api/roles", tags=["Roles"])


@router.get("/")
def list_roles():
    """Return all roles."""
    db = SessionLocal()
    try:
        roles = db.query(Role).all()
        return [{"id": r.id, "name": r.name, "description": r.description} for r in roles]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.post("/add")
def add_role(name: str = Form(...), description: str = Form(None)):
    """Create a new role."""
    db = SessionLocal()
    try:
        if db.query(Role).filter_by(name=name).first():
            raise HTTPException(status_code=400, detail="Role already exists")

        new_role = Role(name=name, description=description)
        db.add(new_role)
        db.commit()
        return {"message": f"✅ Role '{name}' created successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.put("/{role_id}")
def update_role(role_id: int, name: str = Form(None), description: str = Form(None)):
    """Update a role's details."""
    db = SessionLocal()
    try:
        role = db.query(Role).get(role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

        if name:
            role.name = name
        if description:
            role.description = description

        db.commit()
        return {"message": f"✅ Role '{role.name}' updated successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.delete("/{role_id}")
def delete_role(role_id: int):
    """Delete a role."""
    db = SessionLocal()
    try:
        role = db.query(Role).get(role_id)
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

        db.delete(role)
        db.commit()
        return {"message": f"🗑️ Role '{role.name}' deleted successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
