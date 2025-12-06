# core/routes/migration.py
from fastapi import APIRouter, File, UploadFile, HTTPException
import csv, io
from typing import List

router = APIRouter(prefix="/api/migration", tags=["Data Migration"])

@router.post("/import/csv")
async def import_csv(file: UploadFile = File(...)):
    """
    Import data from a CSV file.
    Future version: auto-detect data type (patients, appointments, etc.)
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))

    imported_data = [row for row in reader]
    # TODO: Integrate data mapping & DB import logic here

    return {
        "filename": file.filename,
        "rows_imported": len(imported_data),
        "sample": imported_data[:5]
    }

@router.post("/import/excel")
async def import_excel(file: UploadFile = File(...)):
    """
    Placeholder for Excel import.
    Will use pandas in future for .xls/.xlsx files.
    """
    if not (file.filename.endswith(".xls") or file.filename.endswith(".xlsx")):
        raise HTTPException(status_code=400, detail="Only Excel files are supported.")
    return {"message": f"File {file.filename} uploaded successfully. Parsing coming soon!"}
