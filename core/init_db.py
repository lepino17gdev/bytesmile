"""
core/init_db.py
---------------
Database initialization script for ByteSmile.

Creates tables and seeds initial data (core modules, admin user, etc.)
"""

import sys
import os
import glob
from werkzeug.security import generate_password_hash

# Ensure this file can import core.* properly even when run as script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.db import Base, engine, SessionLocal
from core.models.module import Module
from core.models.user import User
from core.utils.safe_import import safe_import
from core.models.role import Role
from datetime import datetime
import json
# from core.models.invites import Invites

permission_based_modules = ["auth", "sidebar"]

def register_all_modules():
    """
    Dynamically register all core and installed modules.
    Scans both 'core/routes' and 'modules/*' for valid modules.
    Uses 'permission_based' from module.json if present.
    """
    print("🔍 Scanning for core and module routes...")

    # --- Register all core modules automatically (core/routes/*.py)

    # for file in glob.glob("core/routes/*.py"):
    #     if "__init__" in file:
    #         continue
    #     mod_name = os.path.splitext(os.path.basename(file))[0]
    #     add_core_module_if_missing(mod_name, permission_based=False)


    # --- Register all external modules (modules/*)
    for mod_dir in glob.glob("modules/*"):
        if not os.path.isdir(mod_dir) or "__pycache__" in mod_dir:
            continue

        mod_name = os.path.basename(mod_dir)
        meta_path = os.path.join(mod_dir, "module.json")

        permission_based = False  # default
        version = "1.0"

        # ✅ Try to read permission_based and version from module.json
        if os.path.exists(meta_path):
            try:
                print(f"🔍 Reading module.json for {mod_name} at {meta_path}...")
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                    print(f"✅ Found module.json for {mod_name}: {meta.get('permission_based')}")
                    permission_based = bool(meta.get("permission_based", False))
                    version = meta.get("version", "1.0")
            except Exception as e:
                print(f"⚠️ Failed to parse {meta_path}: {e}")
        else:
            print(f"ℹ️ No module.json found in {mod_name}, using defaults.")

        add_core_module_if_missing(mod_name, permission_based=permission_based, version=version)

    print("✅ All core and module routes registered dynamically.")

def import_all_models():
    """Dynamically import all models from core and installed modules before table creation."""
    import importlib
    import glob

    # Import all core models
    for file in glob.glob("core/models/*.py"):
        if "__init__" in file:
            continue
        module_name = f"core.models.{os.path.basename(file)[:-3]}"
        try:
            importlib.import_module(module_name)
            print(f"✅ Imported {module_name}")
        except Exception as e:
            print(f"⚠️ Skipped {module_name}: {e}")

    # Import models from modules directory
    for mod_dir in glob.glob("modules/*/models"):
        for file in glob.glob(f"{mod_dir}/*.py"):
            if "__init__" in file:
                continue
            module_name = file.replace("/", ".").replace("\\", ".")[:-3]
            try:
                importlib.import_module(module_name)
                print(f"✅ Imported {module_name}")
            except Exception as e:
                print(f"⚠️ Skipped {module_name}: {e}")


def initialize_access_matrix():
    """Seed default role-based permissions into access_matrix table."""
    db = SessionLocal()
    AccessMatrix = safe_import("model_access_matrix", "models", "AccessMatrix", auto_create=True)
    if not AccessMatrix:
        print("⚠️ AccessMatrix model not found — skipping initialization.")
        db.close()
        return

    existing = db.query(AccessMatrix).first()
    if existing:
        print("✅ Access Matrix already initialized.")
        db.close()
        return

    default_rules = [
        {"role": "superadmin", "module": "*", "permission": "*"},
        {"role": "admin", "module": "*", "permission": "*"},
        {"role": "dentist", "module": "clinic", "permission": "patients.view"},
        {"role": "dentist", "module": "clinic", "permission": "patients.edit"},
        {"role": "dentist", "module": "appointments", "permission": "appointments.manage"},
        {"role": "assistant", "module": "clinic", "permission": "patients.view"},
        {"role": "assistant", "module": "appointments", "permission": "appointments.view"},
        {"role": "receptionist", "module": "appointments", "permission": "appointments.create"},
        {"role": "receptionist", "module": "billing", "permission": "payments.process"},
        {"role": "accountant", "module": "billing", "permission": "billing.view"},
        {"role": "accountant", "module": "reports", "permission": "reports.view"},
        {"role": "manager", "module": "reports", "permission": "reports.view"},
        {"role": "manager", "module": "clinic", "permission": "clinic.view"},
    ]

    for rule in default_rules:
        role = db.query(Role).filter_by(name=rule["role"]).first()
        if role:
            db.add(AccessMatrix(role_id=role.id, module=rule["module"], permission=rule["permission"]))

    db.commit()
    db.close()
    print("✅ Default Access Matrix initialized with base permissions.")

def initialize_roles():
    """Seed base system roles."""
    db = SessionLocal()
    existing_roles = db.query(Role).all()
    if existing_roles:
        print("✅ Roles already initialized.")
        db.close()
        return

    base_roles = [
        {"name": "superadmin", "description": "System administrator with full access"},
        {"name": "admin", "description": "Clinic administrator with full access"},
        {"name": "dentist", "description": "Handles clinical operations"},
        {"name": "assistant", "description": "Dental assistant with limited access"},
        {"name": "receptionist", "description": "Manages appointments"},
        {"name": "accountant", "description": "Manages billing and reports"},
        {"name": "manager", "description": "Oversees clinic operations"},
    ]

    for role in base_roles:
        db.add(Role(**role))

    db.commit()
    db.close()
    print("✅ Base roles initialized successfully.")

    

def create_default_admin():
    """
    Create a default superadmin account if it doesn't exist.
    Compatible with the enhanced User model.
    """
    db = SessionLocal()

    # Check if default admin exists
    admin_user = db.query(User).filter_by(username="superadmin").first()
    if not admin_user:
        # Ensure role exists
        admin_role = db.query(Role).filter_by(name="superadmin").first()
        if not admin_role:
            admin_role = Role(name="superadmin", description="Full system access")
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)

        # Create the admin user
        admin = User(
            username="superadmin",
            email="superadmin@bytesmile.local",
            full_name="System Administrator",
            password_hash=generate_password_hash("superadmin"),
            role_id=admin_role.id,
            position_title="Administrator",
            department="IT",
            is_active=True,
            created_at=datetime.utcnow(),
            last_login_at=None,
            last_login_ip=None
        )

        db.add(admin)
        db.commit()
        print("✅ Default admin (superadmin/superadmin) created successfully.")
    else:
        print("ℹ️  Default admin already exists.")

    db.close()


def initialize_database():
    """Creates all tables and seeds core module data."""
    print("🧱 Importing all models...")
    import_all_models()  # <--- make sure all models are registered first
    print("🧱 Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully.")


def add_core_module_if_missing(name, permission_based=False, version="1.0"):
    """Ensures a specific core module exists in the DB."""
    db = SessionLocal()
    exists = db.query(Module).filter_by(name=name).first()
    if not exists:
        db.add(
            Module(
                name=name,
                version=version,
                permission_based=permission_based,
                enabled=True,
                is_core=True
            )
        )
        db.commit()
        print(f"✅ Added missing core module: {name} (permission_based={permission_based})")
    db.close()


if __name__ == "__main__":
    print("🧩 Running database initialization...")
    initialize_database()
    initialize_roles()
    initialize_access_matrix()
    create_default_admin()
    register_all_modules()
    
    
    print("🎉 ByteSmile core database setup completed successfully.")

