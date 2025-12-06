# core/routes/billing.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api/billing", tags=["Billing"])

# --- Mock data (replace later with DB integration) ---
bills = []

class Bill(BaseModel):
    bill_id: int
    patient_id: int
    amount: float
    status: str  # pending, paid, cancelled
    description: str = ""

@router.get("/", response_model=List[Bill])
def list_bills():
    """Get all billing records."""
    return bills

@router.post("/", response_model=Bill)
def create_bill(bill: Bill):
    """Create a new bill for a patient."""
    bills.append(bill)
    return bill

@router.get("/{bill_id}", response_model=Bill)
def get_bill(bill_id: int):
    """Retrieve a specific bill by ID."""
    for b in bills:
        if b.bill_id == bill_id:
            return b
    raise HTTPException(status_code=404, detail="Bill not found")

@router.put("/{bill_id}", response_model=Bill)
def update_bill(bill_id: int, update: Bill):
    """Update an existing bill."""
    for i, b in enumerate(bills):
        if b.bill_id == bill_id:
            bills[i] = update
            return update
    raise HTTPException(status_code=404, detail="Bill not found")

@router.delete("/{bill_id}")
def delete_bill(bill_id: int):
    """Delete a billing record."""
    global bills
    bills = [b for b in bills if b.bill_id != bill_id]
    return {"message": f"Bill {bill_id} deleted successfully."}
