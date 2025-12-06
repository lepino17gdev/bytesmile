import os
import json
from fastapi import APIRouter, HTTPException
from core.db import SessionLocal
from fastapi import Depends
from core.utils.auth_utils import get_current_user  # adjust import path as needed
from core.models.user import User
from core.models.module import Module
from core.utils.safe_import import safe_import

router = APIRouter(prefix="/api/sidebar", tags=["Sidebar"])

BASE_THEME_PATH = "static/theme.json"
MODULES_DIR = "modules"


def safe_user_has_access(user=None, module_name: str = None, permission: str = "view"):
    """
    Safely check if a user has access to a given module.
    Uses AccessMatrix if available, else allows all.
    """
    try:
        # Try to load user_has_access() dynamically from utils_access_matrix
        user_has_access = safe_import("utils_access_matrix", "utils", "user_has_access")
        print(f"🧪 Checking if module is callable {module_name}, {callable(user_has_access)}")
        # If the util module doesn't exist or failed to import, allow access
        if not callable(user_has_access):
            print(f"⚠️ Access utility missing — allowing module '{module_name}' by default.")
            return True

        # Run access check safely
        try:
            safe = user_has_access(user, module_name, permission)
            print(f"🔑 Access check for {module_name}: {user}, {safe}")
            return safe
        except Exception as e:
            print(f"⚠️ Error checking access for {module_name}: {e}")
            return True

    except ModuleNotFoundError:
        # Access control module not installed yet
        return True
    except Exception as e:
        print(f"⚠️ Fallback: failed access check for {module_name}: {e}")
        return True


@router.get("/")
def get_sidebar_modules(current_user: User = Depends(get_current_user)):
    """
    Loads sidebar items from installed modules that define sidebar templates.
    Uses access control if AccessMatrix is available.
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


    for mod in installed:
        mod_json_path = os.path.join(MODULES_DIR, mod.name, "module.json")
        if not os.path.exists(mod_json_path):
            continue

        with open(mod_json_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        
        safe_user = safe_user_has_access(current_user, mod.name, "view")
        print(f"🧠 Checking access for module '{mod.name}': {safe_user}")
        # 🧠 Permission-aware: skip modules user cannot view
        if not safe_user:
            print(f"🚫 Hiding module '{mod.name}' (no access).")
            continue

        sidebar_template = meta.get("sidebar_template")

        # 🧩 Handle both dict and string formats
        if isinstance(sidebar_template, dict):
            for src_rel, _ in sidebar_template.items():
                full_sidebar_path = os.path.join(
                    "templates", "sidebar", os.path.basename(src_rel)
                )
                if os.path.exists(full_sidebar_path):
                    with open(full_sidebar_path, "r", encoding="utf-8") as sf:
                        sidebars_html.append(sf.read())
        elif isinstance(sidebar_template, str):
            full_sidebar_path = os.path.join(
                "templates", "sidebar", os.path.basename(sidebar_template)
            )
            if os.path.exists(full_sidebar_path):
                with open(full_sidebar_path, "r", encoding="utf-8") as sf:
                    sidebars_html.append(sf.read())


    return {
        "app_name": base_theme.get("app_name", "ByteSmile"),
        "modules": modules_list,
        "sidebars_html": "\n".join(sidebars_html)
    }
