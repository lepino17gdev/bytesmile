import os
import json
import shutil
import zipfile
from datetime import datetime


def export_module_assets(module_dir_or_meta, maybe_meta=None, zip_output=True):
    """
    Reverse of copy_module_assets:
    Copies module assets from app folders back into modules/{slug}/
    based on module.json mappings, then optionally zips the module.

    Accepts:
      - export_module_assets(module_dir, module_meta_dict)
      - export_module_assets(module_dir_path_as_str)
    """

    # Determine arguments
    if isinstance(module_dir_or_meta, str) and isinstance(maybe_meta, dict):
        module_dir = module_dir_or_meta
        module_meta = maybe_meta
    elif isinstance(module_dir_or_meta, str) and maybe_meta is None:
        module_dir = module_dir_or_meta
        meta_path = os.path.join(module_dir, "module.json")
        if not os.path.exists(meta_path):
            print(f"⚠️ module.json not found in {module_dir}")
            return
        with open(meta_path, "r", encoding="utf-8") as f:
            module_meta = json.load(f)
    elif isinstance(module_dir_or_meta, dict):
        module_dir = os.getcwd()
        module_meta = module_dir_or_meta
    else:
        raise TypeError("Invalid arguments for export_module_assets()")

    slug = module_meta.get("slug", os.path.basename(module_dir))
    export_dir = os.path.abspath(module_dir)

    print(f"📦 Exporting module '{slug}' from application directories...")

    # Normalize all mapping groups (same keys as copy_module_assets)
    mapping_groups = {
        "routes": module_meta.get("routes", {}),
        "models": module_meta.get("models", {}),
        "utils": module_meta.get("utils", {}),
        "templates": module_meta.get("templates", {}),
        "sidebar_template": module_meta.get("sidebar_template", {}),
        "static_css": module_meta.get("static", {}).get("css", {}),
        "static_js": module_meta.get("static", {}).get("js", {}),
        "page_routes": module_meta.get("page_routes", {}),
    }

    exported_count = 0
    for group_name, mapping in mapping_groups.items():
        if isinstance(mapping, str):  # fallback safety
            print(f"⚠️ Expected dict for {group_name}, got string. Skipping.")
            continue

        for src_rel, dest_rel in mapping.items():
            src = os.path.join(dest_rel)
            dest = os.path.join(export_dir, src_rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)

            if os.path.exists(src):
                shutil.copy2(src, dest)
                print(f"✅ Exported {group_name}: {src} → {dest}")
                exported_count += 1
            else:
                print(f"⚠️ Missing {group_name} source: {src}")

    print(f"📁 {exported_count} files exported into {export_dir}")

    # --- Zip the module directory ---
    if zip_output:
        # Create exports directory if missing
        exports_dir = os.path.join(os.getcwd(), "exports")
        os.makedirs(exports_dir, exist_ok=True)

        zip_name = f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        zip_path = os.path.join(exports_dir, zip_name)
        print(f"🗜️ Creating archive: {zip_path}")

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(export_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, start=export_dir)
                    zipf.write(file_path, arcname)

        print(f"🎉 Module '{slug}' successfully zipped → {zip_path}")

    return {"exported_files": exported_count, "zip_path": zip_path if zip_output else None}
