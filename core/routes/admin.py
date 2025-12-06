"""
core/routes/admin.py
--------------------
Admin routes for ByteSmile.
Provides endpoints to reload modules and manage system-level tasks.
"""

from fastapi import APIRouter
from core.db import SessionLocal
from core.utils.module_loader import reload_modules
from main import app

router = APIRouter(prefix="/api/admin", tags=["Admin"])

@router.post("/reload-modules")
def reload_all_modules():
    """Reloads all modules without restarting the backend."""
    db = SessionLocal()
    reload_modules(app, db)
    db.close()
    return {"message": "✅ Modules reloaded successfully."}
