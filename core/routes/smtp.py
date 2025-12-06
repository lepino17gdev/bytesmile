"""
core/routes/smtp.py
-------------------
Provides an API endpoint to send emails via SMTP.
Useful for testing and administrative tools.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from core.utils.smtp_utils import send_email
from core.utils.auth_utils import require_roles

router = APIRouter(prefix="/api/smtp", tags=["SMTP"])

class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    message: str


@router.post("/send", dependencies=[Depends(require_roles("superadmin","admin", "manager"))])
def send_email_route(data: EmailRequest):
    """
    Send a test or invite email via SMTP.
    """
    success = send_email(data.to, data.subject, data.message)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send email")
    return {"message": f"Email successfully sent to {data.to}"}
