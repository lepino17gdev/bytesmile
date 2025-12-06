import os
import importlib.util
from core.db import SessionLocal
from core.models.module import Module
import json

def register_module_routes(app, module_path: str):
    import importlib.util, sys, os

    for root, _, files in os.walk(module_path):
        for file in files:
            if not file.endswith(".py"):
                continue
            # Skip model files
            if "models" in root or file.startswith("model_"):
                continue

            file_path = os.path.join(root, file)
            module_name = f"{os.path.basename(module_path)}.{file.replace('.py', '')}"

            try:
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                mod = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = mod
                spec.loader.exec_module(mod)

                if hasattr(mod, "router"):
                    app.include_router(mod.router)
                    print(f"✅ Registered router from {file_path}")
            except Exception as e:
                print(f"⚠️ Failed to register routes for {module_path}: {e}, {file_path}")


def load_modules(app, db):
    """Loads all enabled modules at startup."""
    modules_dir = "modules"
    if not os.path.exists(modules_dir):
        return

    enabled_modules = db.query(Module).filter_by(enabled=True).all()

    for mod in enabled_modules:
        module_path = os.path.join(modules_dir, mod.name)
        meta_path = os.path.join(module_path, "module.json")
        if not os.path.exists(meta_path):
            continue

        try:
            import json
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

            entry = meta.get("entry_point")
            if not entry:
                continue

            full_path = os.path.join(module_path, entry)
            if os.path.exists(full_path):
                spec = importlib.util.spec_from_file_location(f"{mod.name}_routes", full_path)
                mod_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod_module)

                if hasattr(mod_module, "router"):
                    app.include_router(mod_module.router)
                    print(f"✅ Loaded routes from module: {mod.name}")

        except Exception as e:
            print(f"⚠️ Failed to load module {mod.name}: {e}")


def reload_modules(app):
    """Reloads all modules after installation without restarting FastAPI."""
    from core.db import SessionLocal
    db = SessionLocal()
    load_modules(app, db)
    db.close()
