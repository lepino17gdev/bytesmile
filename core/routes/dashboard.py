from fastapi import APIRouter, Depends
from core.utils.auth_utils import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/me")
def get_dashboard_user(current_user=Depends(get_current_user)):
    return {"user": current_user}