import os
import json
from core.utils.file_utils import copy_module_assets

def load_all_module_assets():
    """
    Ensures all installed modules are synced into the main app folders
    at startup. This maintains module integrity and overwrites outdated
    copies with the originals from modules/{slug}.
    """
    modules_dir = "modules"
    if not os.path.exists(modules_dir):
        print("⚠️ No modules directory found.")
        return

    print("\n🔁 Syncing all module assets to maintain integrity...\n")
    for slug in os.listdir(modules_dir):
        module_path = os.path.join(modules_dir, slug)
        module_json = os.path.join(module_path, "module.json")

        if not os.path.isdir(module_path) or not os.path.exists(module_json):
            continue

        try:
            with open(module_json, "r", encoding="utf-8") as f:
                meta = json.load(f)
            copy_module_assets(module_path, meta)
        except Exception as e:
            print(f"❌ Failed to sync module '{slug}': {e}")
    print("\n✅ All module assets have been synced.\n")

# Run before app = FastAPI()
load_all_module_assets()


import importlib
import pkgutil
from fastapi import FastAPI
from core.db import SessionLocal
from core.utils.module_loader import load_modules
from fastapi.staticfiles import StaticFiles


APP_NAME = os.getenv("APP_NAME", "ByteSmile")

app = FastAPI(title=APP_NAME)
app.mount("/static", StaticFiles(directory="static"), name="static")
os.makedirs("exports", exist_ok=True)
app.mount("/exports", StaticFiles(directory="exports"), name="exports")

# 🔍 Helper function to dynamically load all routers from a directory
def include_routers_from(package_name: str):
    """Automatically import all router modules from a package (e.g., page_routes/ or core/routes/)."""
    package = importlib.import_module(package_name)
    package_path = os.path.dirname(package.__file__)

    for _, module_name, is_pkg in pkgutil.iter_modules([package_path]):
        if not is_pkg:
            module = importlib.import_module(f"{package_name}.{module_name}")
            if hasattr(module, "router"):
                app.include_router(module.router)
                print(f"✅ Loaded router from: {package_name}.{module_name}")

# 🌐 Auto-load all frontend page routers
include_routers_from("page_routes")

# ⚙️ Auto-load all backend API routers
include_routers_from("core.routes")

# 🧩 Dynamically load modular add-ons
db = SessionLocal()
# load_modules(app, db)
db.close()
