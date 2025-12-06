import os
import shutil
import json



def copy_module_assets(module_dir_or_meta, maybe_meta=None):
    """
    Copies module assets (templates, sidebar, static, and page_routes)
    to the main app folders. Accepts either:
      - copy_module_assets(module_dir, module_meta_dict)
      - copy_module_assets(module_dir_path_as_str)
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
        # If only a dict was passed (rare)
        module_dir = os.getcwd()
        module_meta = module_dir_or_meta
    else:
        raise TypeError("Invalid arguments for copy_module_assets()")

    # Normalize all mapping groups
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

    for group_name, mapping in mapping_groups.items():
        if isinstance(mapping, str):  # fallback safety
            print(f"⚠️ Expected dict for {group_name}, got string. Skipping.")
            continue

        for src_rel, dest_rel in mapping.items():
            src = os.path.join(module_dir, src_rel)
            dest = os.path.join(dest_rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.exists(src):
                shutil.copy2(src, dest)
                print(f"📄 Copied {group_name}: {src} → {dest}")
            else:
                print(f"⚠️ Missing {group_name} source: {src}")

def remove_module_assets(module_meta_or_dir):
    """
    Removes module assets from templates, static, sidebar, and page_routes.
    Accepts either dict or string (path to module dir).
    """
    if isinstance(module_meta_or_dir, str):
        meta_path = os.path.join(module_meta_or_dir, "module.json")
        if not os.path.exists(meta_path):
            print(f"⚠️ module.json not found in {module_meta_or_dir}")
            return
        with open(meta_path, "r", encoding="utf-8") as f:
            module_meta = json.load(f)
    elif isinstance(module_meta_or_dir, dict):
        module_meta = module_meta_or_dir
    else:
        raise TypeError("Invalid argument for remove_module_assets()")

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

    for group_name, mapping in mapping_groups.items():
        if isinstance(mapping, str):  # skip invalid type
            continue
        for _, dest_rel in mapping.items():
            if os.path.exists(dest_rel):
                os.remove(dest_rel)
                print(f"🗑️ Removed {group_name}: {dest_rel}")


def _copy_file_or_dir(src: str, dst: str):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(src):
        print(f"⚠️ Skipping missing asset: {src}")
        return
    try:
        shutil.copy2(src, dst)
        print(f"📦 Copied: {src} → {dst}")
    except Exception as e:
        print(f"⚠️ Failed to copy {src}: {e}")


def _safe_remove(path: str):
    try:
        if os.path.exists(path):
            os.remove(path)
            print(f"🗑️ Removed: {path}")
    except Exception as e:
        print(f"⚠️ Failed to remove {path}: {e}")
