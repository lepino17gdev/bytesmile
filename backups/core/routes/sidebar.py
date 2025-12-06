import os
import json
import importlib
from fastapi import APIRouter, HTTPException
from core.db import SessionLocal
from core.models.module import Module

router = APIRouter(prefix="/api/sidebar", tags=["Sidebar"])

BASE_THEME_PATH = "static/theme.json"
MODULES_DIR = "modules"


def safe_user_has_access(user=None, module_name: str = None, permission: str = "view"):
    """
    Safely check if a user has access to a given module.
    If the AccessMatrix module or model is missing, return True by default.
    """
    try:
        mod = importlib.import_module("modules.access_matrix.models.model_access_matrix")
        AccessMatrix = getattr(mod, "AccessMatrix", None)
        if not AccessMatrix:
            return True  # model not found

        db = SessionLocal()
        query = db.query(AccessMatrix).filter(
            ((AccessMatrix.role_id == getattr(user, "role_id", None)) | (AccessMatrix.user_id == getattr(user, "id", None))),
            AccessMatrix.module == module_name,
            AccessMatrix.permission == permission
        ).first()
        db.close()
        return bool(query)

    except ModuleNotFoundError:
        # Access Matrix not installed yet — allow all modules
        return True
    except Exception as e:
        print(f"⚠️ Access check failed for {module_name}: {e}")
        return True


@router.get("/")
def get_sidebar_modules():
    """
    Loads sidebar items from installed modules that define sidebar templates.
    Safe access control check if Access Matrix is available.
    """
    try:
        with open(BASE_THEME_PATH, "r", encoding="utf-8") as f:
            base_theme = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Missing static/theme.json")

    modules_list = base_theme.get("modules", [])
    sidebars_html = []

    db = SessionLocal()
    installed = db.query(Module).filter_by(enabled=True).all()
    db.close()

    # Example placeholder current_user — replace with Depends(get_current_user)
    current_user = type("TempUser", (), {"id": 1, "role_id": 1})()

    for mod in installed:
        mod_json_path = os.path.join(MODULES_DIR, mod.name, "module.json")
        if not os.path.exists(mod_json_path):
            continue

        with open(mod_json_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        # Check access
        if not safe_user_has_access(current_user, meta.get("slug", mod.name)):
            continue

        sidebar_template = meta.get("sidebar_template")

        # 🧠 Handle both dict and string formats
        if isinstance(sidebar_template, dict):
            for src_rel, _ in sidebar_template.items():
                full_sidebar_path = os.path.join("templates", "sidebar", os.path.basename(src_rel))
                if os.path.exists(full_sidebar_path):
                    with open(full_sidebar_path, "r", encoding="utf-8") as sf:
                        sidebars_html.append(sf.read())
        elif isinstance(sidebar_template, str):
            full_sidebar_path = os.path.join("templates", "sidebar", os.path.basename(sidebar_template))
            if os.path.exists(full_sidebar_path):
                with open(full_sidebar_path, "r", encoding="utf-8") as sf:
                    sidebars_html.append(sf.read())

    return {
        "app_name": base_theme.get("app_name", "ByteSmile"),
        "modules": modules_list,
        "sidebars_html": "\n".join(sidebars_html)
    }
