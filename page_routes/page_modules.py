# page_routes/page_modules.py
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Pages"])
templates = Jinja2Templates(directory="templates")

@router.get("/modules", response_class=HTMLResponse)
def modules_page(request: Request):
    return templates.TemplateResponse("modules.html", {"request": request})
