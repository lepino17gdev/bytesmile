"""
core/routes/clinic.py
---------------------
Clinic management endpoints for ByteSmile.

Provides CRUD operations for clinic information such as:
- Clinic name and logo
- Address and contact details
- Operating hours
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from core.utils.auth_utils import require_roles

router = APIRouter(prefix="/api/clinic", tags=["Clinic Info"])


class ClinicInfo(BaseModel):
    """Schema representing clinic details."""
    name: str
    address: str
    contact_number: str
    email: str
    operating_hours: str


# Mock in-memory store (replace with DB)
clinic_data = {
    "name": "ByteSmile Dental Clinic",
    "address": "123 Smile Street, Metro City",
    "contact_number": "09171234567",
    "email": "contact@bytesmile.com",
    "operating_hours": "Mon–Sat: 9 AM – 6 PM"
}


@router.get("/", response_model=ClinicInfo)
def get_clinic_info():
    """Fetch the clinic's current information."""
    return clinic_data


@router.put("/", response_model=ClinicInfo)
def update_clinic_info(data: ClinicInfo):
    """
    Update the clinic’s details.

    Parameters
    ----------
    data : ClinicInfo
        The updated clinic information.
    """
    clinic_data.update(data.dict())
    return clinic_data


router = APIRouter(prefix="/api/clinic", tags=["Clinic"])

@router.get("/patients", dependencies=[Depends(require_roles("superadmin","admin", "dentist", "assistant"))])
def get_patients():
    return {"message": "List of patients"}

@router.post("/create", dependencies=[Depends(require_roles("superadmin","admin", "manager"))])
def create_patient():
    return {"message": "Patient created"}