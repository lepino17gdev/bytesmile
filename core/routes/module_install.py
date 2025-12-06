# core/routes/module_install.py
import os, zipfile, json, shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from core.db import SessionLocal
from core.models.module import Module
from core.utils.module_loader import reload_modules
from main import app

router = APIRouter(prefix="/api/modules", tags=["Modules"])

MODULES_PATH = "modules"
BACKUP_PATH = "modules_backup"


def load_module_meta(slug: str):
    """Helper: Load module.json if exists."""
    path = os.path.join(MODULES_PATH, slug, "module.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


@router.get("/")
def list_all_modules():
    """Return all modules, enabled and disabled."""
    db = SessionLocal()
    try:
        rows = db.query(Module).all()
        return [
            {
                "id": m.id,
                "name": m.name,
                "enabled": m.enabled,
                "permission_based": m.permission_based,
                "path": f"/{m.name}",
            }
            for m in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()




@router.get("/enabled")
def list_enabled_modules():
    """Return only enabled modules."""
    db = SessionLocal()
    try:
        rows = db.query(Module).filter_by(enabled=True, permission_based=True).all()
        return [
            {
                "id": m.id,
                "name": m.name,
                "path": f"/{m.name}",
                "meta": load_module_meta(m.name),
            }
            for m in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.get("/disabled")
def list_disabled_modules():
    """Return only disabled modules."""
    db = SessionLocal()
    try:
        rows = db.query(Module).filter_by(enabled=False).all()
        return [
            {
                "id": m.id,
                "name": m.name,
                "path": f"/{m.name}",
                "meta": load_module_meta(m.name),
            }
            for m in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

def extract_module(file: UploadFile):
    """Extract uploaded zip to /modules/ and return metadata."""
    temp_path = os.path.join("/tmp", file.filename)
    with open(temp_path, "wb") as f:
        f.write(file.file.read())

    with zipfile.ZipFile(temp_path, "r") as zip_ref:
        zip_ref.extractall(MODULES_PATH)
        extracted = zip_ref.namelist()[0].split("/")[0]

    module_path = os.path.join(MODULES_PATH, extracted)
    meta_path = os.path.join(module_path, "module.json")
    if not os.path.exists(meta_path):
        raise HTTPException(status_code=400, detail="module.json not found in package.")

    with open(meta_path, "r") as f:
        meta = json.load(f)

    return extracted, meta


@router.post("/install")
async def install_module(file: UploadFile = File(...)):
    """Install a new module (upload .zip)."""
    extracted, meta = extract_module(file)

    db = SessionLocal()
    if db.query(Module).filter_by(name=meta["name"]).first():
        db.close()
        raise HTTPException(status_code=400, detail="Module already exists.")

    db.add(Module(
        name=meta["name"],
        version=meta.get("version", "1.0.0"),
        enabled=True,
        is_core=(meta.get("type") == "core")
    ))
    db.commit()
    db.close()

    db = SessionLocal()
    reload_modules(app, db)
    db.close()

    return {"message": f"✅ Installed module '{meta['name']}'", "meta": meta}


@router.delete("/uninstall")
def uninstall_module(name: str = Query(..., description="Module name to uninstall")):
    """Uninstall a module by name."""
    db = SessionLocal()
    mod = db.query(Module).filter_by(name=name).first()
    if not mod:
        db.close()
        raise HTTPException(status_code=404, detail="Module not found.")

    if mod.is_core:
        db.close()
        raise HTTPException(status_code=400, detail="Core modules cannot be uninstalled.")

    # Move to backup
    src = os.path.join(MODULES_PATH, name)
    dst = os.path.join(BACKUP_PATH, f"{name}_backup")
    if os.path.exists(src):
        shutil.move(src, dst)

    db.delete(mod)
    db.commit()
    db.close()

    db = SessionLocal()
    reload_modules(app, db)
    db.close()

    return {"message": f"🗑️ Uninstalled module '{name}' successfully (backup saved)."}


@router.post("/upgrade")
async def upgrade_module(file: UploadFile = File(...)):
    """Upgrade an existing module by replacing files."""
    extracted, meta = extract_module(file)
    mod_name = meta["name"]

    db = SessionLocal()
    existing = db.query(Module).filter_by(name=mod_name).first()
    if not existing:
        db.close()
        raise HTTPException(status_code=404, detail="Module not found for upgrade.")

    # Backup old version
    src = os.path.join(MODULES_PATH, mod_name)
    backup = os.path.join(BACKUP_PATH, f"{mod_name}_v{existing.version}")
    if os.path.exists(src):
        shutil.move(src, backup)

    existing.version = meta.get("version", existing.version)
    db.commit()
    db.close()

    db = SessionLocal()
    reload_modules(app, db)
    db.close()

    return {"message": f"🔼 Upgraded module '{mod_name}' to v{existing.version}"}


@router.post("/downgrade")
def downgrade_module(name: str = Query(..., description="Module name to downgrade")):
    """Downgrade a module to a previous version."""
    backup_dir = os.path.join(BACKUP_PATH, f"{name}_backup")
    live_dir = os.path.join(MODULES_PATH, name)

    if not os.path.exists(backup_dir):
        raise HTTPException(status_code=404, detail="No backup version found for downgrade.")

    # Remove current module and restore backup
    if os.path.exists(live_dir):
        shutil.rmtree(live_dir)
    shutil.move(backup_dir, live_dir)

    db = SessionLocal()
    reload_modules(app, db)
    db.close()

    return {"message": f"🔽 Downgraded module '{name}' from backup."}


