import os
import importlib
from core.db import Base, engine

def safe_import(slug: str, category: str, class_name: str = None, auto_create: bool = False):
    """
    Safely import a Python module or class from either:
      1️⃣ core/{category}/
      2️⃣ modules/{slug}/{category}/
    Optionally auto-create the table if SQLAlchemy model.

    Args:
        slug (str): Module slug (e.g., "access_matrix", "invites")
        category (str): "models", "routes", or "utils"
        class_name (str, optional): Specific class to import
        auto_create (bool): If True, will run Base.metadata.create_all for the model

    Returns:
        module | object | None
    """
    candidates = [
        (f"core.{category}.", f"core/{category}/"),
        (f"modules.{slug}.{category}.", f"modules/{slug}/{category}/")
    ]

    for prefix, path in candidates:
        filename = f"{slug}.py"
        full_path = os.path.join(path, filename)
        module_name = f"{prefix}{os.path.splitext(filename)[0]}"
        if os.path.exists(full_path):
            try:
                mod = importlib.import_module(module_name)
                obj = getattr(mod, class_name) if class_name else mod

                # ✅ Optionally ensure table exists
                if auto_create and hasattr(obj, "__table__"):
                    table = obj.__table__
                    if not engine.dialect.has_table(engine.connect(), table.name):
                        print(f"🛠️ Creating table: {table.name}")
                        Base.metadata.create_all(bind=engine, tables=[table])

                return obj
            except Exception as e:
                print(f"⚠️ Failed to import {class_name or module_name}: {e}")
                return None

    print(f"⚠️ {class_name or slug} not found in core or modules/{slug}.")
    return None
