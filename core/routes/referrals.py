"""
core/routes/referrals.py
------------------------
Referral Program API for ByteSmile.

Each clinic can:
- Retrieve its referral code
- Register new clinics via code
- View referral statistics and monthly discounts
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/referrals", tags=["Referral Program"])


class ReferralRegister(BaseModel):
    """Schema for registering a new clinic via referral."""
    referral_code: str
    new_clinic_name: str


# Mock database for demonstration
referral_data = {
    "BYTESMILE-001": {"referrer": "Clinic A", "active_referrals": 2, "discount": 1.0},
    "BYTESMILE-002": {"referrer": "Clinic B", "active_referrals": 8, "discount": 4.0},
}


@router.get("/code/{clinic_name}")
def get_referral_code(clinic_name: str):
    """
    Returns the referral code for a clinic.

    Parameters
    ----------
    clinic_name : str
        Name of the clinic requesting its code.
    """
    code = f"BYTESMILE-{clinic_name[:3].upper()}001"
    return {"clinic_name": clinic_name, "referral_code": code}


@router.post("/register")
def register_referral(data: ReferralRegister):
    """
    Registers a new clinic using a referral code.

    Adds the new clinic to the referred list and returns success.
    """
    if data.referral_code not in referral_data:
        raise HTTPException(status_code=404, detail="Invalid referral code")

    referral_data[data.referral_code]["active_referrals"] += 1
    return {
        "message": f"{data.new_clinic_name} successfully registered under {data.referral_code}.",
        "referrer": referral_data[data.referral_code]["referrer"]
    }


@router.get("/summary/{clinic_name}")
def get_referral_summary(clinic_name: str):
    """
    Returns the referral statistics and active discount for a given clinic.
    """
    code = f"BYTESMILE-{clinic_name[:3].upper()}001"
    data = referral_data.get(code)
    if not data:
        raise HTTPException(status_code=404, detail="Referral record not found")

    return {
        "clinic_name": clinic_name,
        "referral_code": code,
        "active_referrals": data["active_referrals"],
        "discount_percent": min(data["active_referrals"] * 0.5, 5.0)
    }
