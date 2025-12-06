# page_routes/page_dashboard.py
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from core.utils.auth_utils import get_current_user

templates = Jinja2Templates(directory="templates")
router = APIRouter(tags=["Pages"])

@router.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request, current_user: dict = Depends(get_current_user)):
    """
    Render dashboard if user is authenticated.
    """
    print(f"Current User: {current_user}")
    if not current_user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "user": current_user}
    )
