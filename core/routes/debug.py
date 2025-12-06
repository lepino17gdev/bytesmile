"""
core/routes/debug.py
--------------------
Debug utilities for ByteSmile.

Provides:
- View registered modules
- View all database tables and their contents
"""

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import text, inspect
from core.db import SessionLocal
from core.models.module import Module

router = APIRouter(prefix="/api/debug", tags=["Debug"])


@router.get("/modules")
def list_modules():
    """Return all modules currently registered in the database."""
    db = SessionLocal()
    modules = db.query(Module).all()
    data = [
        {
            "id": m.id,
            "name": m.name,
            "version": m.version,
            "enabled": m.enabled,
            "is_core": m.is_core
        }
        for m in modules
    ]
    db.close()
    return data


@router.get("/tables")
def list_tables():
    """Return a list of all tables in the database."""
    db = SessionLocal()
    inspector = inspect(db.bind)
    tables = inspector.get_table_names()
    db.close()
    return {"tables": tables}


@router.get("/table")
def view_table(
    table_name: str = Query(..., description="Name of the table to view"),
    limit: int = Query(50, description="Number of rows to return")
):
    """
    View contents of a specific table.
    Example: /api/debug/table?table_name=users&limit=10
    """
    db = SessionLocal()
    try:
        result = db.execute(text(f"SELECT * FROM {table_name} LIMIT :limit"), {"limit": limit})
        columns = result.keys()
        rows = [dict(zip(columns, row)) for row in result.fetchall()]
        db.close()
        return {"table": table_name, "rows": rows}
    except Exception as e:
        db.close()
        raise HTTPException(status_code=400, detail=str(e))
