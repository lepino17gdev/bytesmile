from core.db import Base

def unregister_models(slug: str):
    """
    Cleanly remove SQLAlchemy models registered by a specific module slug.
    Works for both SQLAlchemy 1.x and 2.x declarative systems.
    """
    registry = None

    # ✅ Detect whether this is SQLAlchemy 1.x or 2.x
    if hasattr(Base, "_decl_class_registry"):                     # 1.x style
        registry = Base._decl_class_registry
    elif hasattr(Base, "registry") and hasattr(Base.registry, "_class_registry"):  # 2.x style
        registry = Base.registry._class_registry

    if not registry:
        print("⚠️ Could not find SQLAlchemy model registry on Base.")
        return

    to_delete = []
    for name in list(registry.keys()):
        if isinstance(name, str) and slug.lower() in name.lower():
            to_delete.append(name)

    for name in to_delete:
        del registry[name]

    print(f"🧹 Cleared {len(to_delete)} model(s) from registry for module: {slug}")




def clear_module_models(module_name: str):
    """
    Removes all SQLAlchemy table references for a module before reloading it.
    This prevents 'Table already defined' errors.
    """
    to_remove = [name for name in Base.metadata.tables.keys() if name.startswith(module_name)]
    for table_name in to_remove:
        Base.metadata.remove(Base.metadata.tables[table_name])
    print(f"🧹 Cleared {len(to_remove)} table(s) for module: {module_name}")