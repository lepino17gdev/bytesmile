"""
core/routes/modules_store.py
----------------------------
Module Store API: list, install, uninstall modules from GitHub.
Adapts to existing core/models/module.Module (no price column).
"""

import io
import os
import sys
import shutil
import zipfile
import tempfile
import importlib.util
import json
import requests
from fastapi import APIRouter, HTTPException, Depends, Request
from core.db import SessionLocal
from core.models.module import Module
from core.utils.auth_utils import require_roles
from core.utils.sqlalchemy_tools import unregister_models
import traceback
from core.utils.file_utils import copy_module_assets, remove_module_assets
from core.utils.export_module_assets import export_module_assets



router = APIRouter(prefix="/api/modules/store", tags=["Module Store"])

# Configure your repo here
GITHUB_REPO = os.getenv("MODULES_REPO", "lepino17gdev/bytesmile-core-modules")
GITHUB_BRANCH = os.getenv("MODULES_BRANCH", "main")
RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}"
API_CONTENTS = f"https://api.github.com/repos/{GITHUB_REPO}/contents"
ZIP_URL = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/{GITHUB_BRANCH}.zip"

# Where installed modules live locally
MODULES_DIR = os.getenv("MODULES_DIR", "modules")



def _fetch_json(url: str) -> dict:
    r = requests.get(url, timeout=20)
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Upstream fetch failed: {url}")
    try:
        return r.json()
    except Exception:
        raise HTTPException(status_code=500, detail=f"Invalid JSON at: {url}")


@router.get("/list", dependencies=[Depends(require_roles("superadmin"))])
def list_modules():
    """
    Fetch available modules by scanning GitHub repo top-level dirs and reading each module.json.
    """
    res = requests.get(API_CONTENTS, timeout=20)
    if res.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to list repo contents from GitHub.")

    items = res.json()
    modules = []
    for item in items:
        if item.get("type") == "dir":
            meta_url = f"{RAW_BASE}/{item['name']}/module.json"
            meta = requests.get(meta_url, timeout=20)
            if meta.status_code == 200:
                try:
                    m = meta.json()
                    # Normalize/ensure fields for frontend
                    modules.append({
                        "name": m.get("name", item["name"]),
                        "slug": m.get("slug", item["name"]),
                        "version": m.get("version", "1.0.0"),
                        "description": m.get("description", ""),
                        "price": m.get("price", 0),
                        "currency": m.get("currency", "PHP"),
                        "category": m.get("category", "Misc"),
                        "entry_point": m.get("entry_point"),
                    })
                except Exception:
                    # Skip invalid module.json
                    continue
    return {"modules": modules}


@router.post("/install/{slug}", dependencies=[Depends(require_roles("superadmin"))])
def install_module(slug: str, request: Request):
    """
    Download repo zip, extract target module folder, run its install.py, and persist Module row.
    Handles re-installs cleanly (no duplicate model registration).
    """
    unregister_models(slug)
    
    z = requests.get(ZIP_URL, timeout=60)
    if z.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to download repository bundle.")

    temp_dir = tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(io.BytesIO(z.content)) as zf:
            zf.extractall(temp_dir)

        root_dir = os.path.join(temp_dir, f"{os.path.basename(GITHUB_REPO)}-{GITHUB_BRANCH}")
        module_src = os.path.join(root_dir, slug)
        if not os.path.isdir(module_src):
            raise HTTPException(status_code=404, detail=f"Module folder '{slug}' not found in repo.")

        os.makedirs(MODULES_DIR, exist_ok=True)
        module_dst = os.path.join(MODULES_DIR, slug)
        if os.path.isdir(module_dst):
            shutil.rmtree(module_dst)
        shutil.copytree(module_src, module_dst)


        # Read metadata
        meta_path = os.path.join(module_dst, "module.json")
        if not os.path.isfile(meta_path):
            raise HTTPException(status_code=400, detail="module.json missing in module.")
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        # --- Reset import cache for module before running install.py ---
        for name in list(sys.modules.keys()):
            if name.startswith(f"modules.{slug}") or name.startswith(f"{slug}_install"):
                del sys.modules[name]

        # --- Copy module assets ---
        copy_module_assets(module_dst)
        
        # --- Clean up SQLAlchemy model registry if module previously registered ---
        from core.db import Base

        # ✅ Handle both SQLAlchemy 1.x and 2.x
        if hasattr(Base, "_decl_class_registry"):
            registry = Base._decl_class_registry
        elif hasattr(Base, "registry") and hasattr(Base.registry, "_class_registry"):
            registry = Base.registry._class_registry
        else:
            registry = {}

        removed = []
        for model_name in list(registry.keys()):
            if isinstance(model_name, str) and slug.lower() in model_name.lower():
                del registry[model_name]
                removed.append(model_name)

        print(f"🧹 Cleared {len(removed)} model(s) from registry for module: {slug}")

        # --- Execute install.py safely ---
        install_py = os.path.join(module_dst, "install.py")
        if os.path.isfile(install_py):
            sys.path.insert(0, module_dst)
            try:
                spec = importlib.util.spec_from_file_location(f"{slug}_install", install_py)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "install"):
                    mod.install(request.app)
            finally:
                sys.path.pop(0)

        # --- Save module metadata ---
        db = SessionLocal()
        existing = db.query(Module).filter_by(name=meta.get("slug", slug)).first()
        if existing:
            print(f"Updating existing module '{slug}' to version {meta.get('version', existing.version)}")
            existing.version = meta.get("version", existing.version)
            existing.enabled = True
            existing.is_core = False
        else:
            print(f"Adding new module '{slug}' with version {meta.get('version', '1.0.0')} and enabling it")
            db.add(Module(
                name=meta.get("slug", slug),
                version=meta.get("version", "1.0.0"),
                enabled=True,
                is_core=False
            ))
        db.commit()
        db.close()

        # 🧹 Clear old models before reloading
        try:
            from core.utils.sqlalchemy_tools import clear_module_models
            clear_module_models(slug)
        except Exception as e:
            print(f"⚠️ Could not clear models for {slug}: {e}")

        # 🔁 Register module routes immediately after install
        try:
            from core.utils.module_loader import register_module_routes
            register_module_routes(request.app, module_dst)
        except Exception as e:
            print(f"⚠️ Failed to register module routes: {e}")
            
        # 🔁 Dynamically reload modules after install
        try:
            from core.utils.module_loader import reload_modules
            reload_modules(request.app)
        except Exception as e:
            print(f"⚠️ Failed to reload modules after install: {e}")
        

        return {"message": f"✅ Installed '{slug}' successfully."}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Install failed: {e}")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


@router.post("/uninstall/{slug}", dependencies=[Depends(require_roles("superadmin"))])
def uninstall_module(slug: str):
    """
    Run uninstall.py if present, disable in DB, keep data and files.
    """
    module_path = os.path.join(MODULES_DIR, slug)
    try:
        uninstall_py = os.path.join(module_path, "uninstall.py")
        if os.path.isfile(uninstall_py):
            for name in list(sys.modules.keys()):
                if name.startswith(f"modules.{slug}") or name.startswith(f"{slug}_uninstall"):
                    del sys.modules[name]

            sys.path.insert(0, module_path)
            try:
                spec = importlib.util.spec_from_file_location(f"{slug}_uninstall", uninstall_py)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "uninstall"):
                    mod.uninstall()
            finally:
                sys.path.pop(0)

        # Disable in DB only (preserve data)
        db = SessionLocal()
        row = db.query(Module).filter_by(name=slug).first()
        if row:
            row.enabled = False
            db.commit()
        db.close()

        remove_module_assets(module_path)
        
        shutil.rmtree(module_path, ignore_errors=True)  # Remove module folder

        try:
            from core.utils.module_loader import reload_modules
            reload_modules(request.app)
        except Exception as e:
            print(f"⚠️ Failed to reload modules after uninstall: {e}")
            
        print(f"🧩 Module '{slug}' disabled, data preserved.")
        return {"message": f"🗑️ Uninstalled '{slug}' successfully."}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Uninstall failed: {e}")


@router.get("/installed", dependencies=[Depends(require_roles("superadmin"))])
def list_installed():
    """
    List installed modules from DB (only enabled=True).
    """
    db = SessionLocal()
    rows = db.query(Module).filter_by(enabled=True).all()  # ✅ Filter enabled only
    data = [
        {
            "name": r.name,
            "version": r.version,
            "enabled": r.enabled,
            "is_core": r.is_core,
            "installed_at": r.installed_at.isoformat() if r.installed_at else None
        }
        for r in rows
    ]
    db.close()
    return {"installed": data}


@router.post("/export/{slug}")
def export_module(slug: str):
    """
    Export an installed module by copying its assets back into modules/{slug}
    and generating a ZIP archive for download.
    """
    module_path = os.path.join("modules", slug)
    module_json = os.path.join(module_path, "module.json")

    if not os.path.exists(module_json):
        raise HTTPException(status_code=404, detail=f"Module {slug} not found or missing module.json")

    try:
        with open(module_json, "r", encoding="utf-8") as f:
            meta = json.load(f)

        result = export_module_assets(module_path, meta, zip_output=True)
        zip_path = result.get("zip_path")

        if not zip_path or not os.path.exists(zip_path):
            raise HTTPException(status_code=500, detail=f"Export failed for module {slug}")

        print(f"📦 Exported {slug} → {zip_path}")
        return {"message": f"✅ Module '{slug}' exported successfully.", "zip_path": zip_path}

    except Exception as e:
        print(f"❌ Export failed for {slug}: {e}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")