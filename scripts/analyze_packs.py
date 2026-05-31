import zipfile
import json
import os
import re
from pathlib import Path

RESOURCEPACKS_DIR = r"D:\GitProjects\Minecraft-Resourcepacks-Research\Resourcepacks"
OUTPUT_FILE = r"D:\GitProjects\Minecraft-Resourcepacks-Research\scripts\pack_analysis.json"

# Original 5 sample packs to skip
SKIP_FILES = {
    "Better-Leaves-9.5.zip",
    "Chat_Reporting_Helper.zip",
    "FreshAnimations_v1.10.5.zip",
    "MandalasGUI+Dakmode_1.21.6_v2.1.zip",
    "meme.teahouse.team-da0c28.zip"
}

# Resource type detection patterns
RESOURCE_PATTERNS = {
    "textures": ["textures/", "assets/*/textures/"],
    "models": ["models/", "assets/*/models/"],
    "sounds": ["sounds/", "assets/*/sounds/"],
    "lang": ["lang/", "assets/*/lang/", "assets/*/lang.json"],
    "font": ["font/", "assets/*/font/"],
    "shaders": ["shaders/", "assets/*/shaders/"],
    "particles": ["particles/", "assets/*/particles/"],
    "blockstates": ["blockstates/", "assets/*/blockstates/"],
    "texts": ["texts/", "assets/*/texts/"],
    "atlases": ["atlases/", "assets/*/atlases/"],
    "optifine": ["optifine/", "assets/minecraft/optifine/", "mcpatcher/"],
    "entity_models": ["assets/*/geo/", "assets/*/animations/"],
    "citresewn": ["assets/citresewn/"],
    "items": ["items/", "assets/*/items/"],
    "equipment": ["equipment/", "assets/*/equipment/"],
    "realms": ["realms/", "assets/*/realms/"],
}

def get_top_level_structure(namelist):
    """Extract top-level directory structure (first 2 path components)"""
    dirs = set()
    for name in namelist:
        parts = name.split('/')
        if len(parts) >= 2 and parts[1]:
            dirs.add(f"{parts[0]}/{parts[1]}")
        elif parts[0]:
            dirs.add(parts[0])
    return sorted(dirs)

def extract_mcmeta(zf):
    """Extract pack.mcmeta content"""
    mcmeta_files = [f for f in zf.namelist() if f.endswith('pack.mcmeta')]
    for mcmeta_file in mcmeta_files:
        try:
            with zf.open(mcmeta_file) as f:
                content = f.read().decode('utf-8-sig')
                data = json.loads(content)
                pack_info = data.get('pack', {})
                return {
                    "file": mcmeta_file,
                    "pack_format": pack_info.get('pack_format'),
                    "description": pack_info.get('description', '')
                }
        except Exception as e:
            return {"file": mcmeta_file, "error": str(e)}
    return None

def detect_resource_types(namelist):
    """Detect what resource types are present"""
    present = []
    for resource_type, patterns in RESOURCE_PATTERNS.items():
        for pattern in patterns:
            if '*' in pattern:
                # Convert glob-like pattern to check
                prefix, suffix = pattern.split('*', 1)
                if any(name.startswith(prefix) and (suffix == '/' or suffix in name) for name in namelist):
                    present.append(resource_type)
                    break
            else:
                if any(pattern in name for name in namelist):
                    present.append(resource_type)
                    break
    return sorted(present)

def extract_namespaces(namelist):
    """Extract namespaces from asset directories"""
    namespaces = set()
    for name in namelist:
        if name.startswith('assets/'):
            parts = name.split('/')
            if len(parts) >= 3 and parts[1]:
                namespaces.add(parts[1])
    return sorted(namespaces)

def analyze_zip(filepath):
    """Analyze a single zip file"""
    filename = os.path.basename(filepath)
    result = {"filename": filename}

    try:
        with zipfile.ZipFile(filepath, 'r') as zf:
            namelist = zf.namelist()

            # Top-level structure
            result["top_level_structure"] = get_top_level_structure(namelist)

            # Pack.mcmeta
            mcmeta = extract_mcmeta(zf)
            if mcmeta:
                result["pack_mcmeta"] = mcmeta
            else:
                result["pack_mcmeta"] = None

            # Resource types
            result["resource_types"] = detect_resource_types(namelist)

            # Namespaces
            result["namespaces"] = extract_namespaces(namelist)

            # Notable directories (non-standard ones)
            standard = {'assets', 'pack.mcmeta', 'pack.png', 'LICENSE', 'README.md', 'README.txt', '.git', '__MACOSX'}
            notable = set()
            for item in get_top_level_structure(namelist):
                top = item.split('/')[0]
                if top not in standard and not top.startswith('.'):
                    notable.add(item)
            result["notable_directories"] = sorted(list(notable))

            # File count
            result["total_files"] = len(namelist)

    except Exception as e:
        result["error"] = str(e)

    return result

def main():
    results = []

    # Get all zip files, skip originals
    zip_files = sorted([
        f for f in os.listdir(RESOURCEPACKS_DIR)
        if f.endswith('.zip') and f not in SKIP_FILES
    ])

    print(f"Found {len(zip_files)} resource packs to analyze (skipping {len(SKIP_FILES)} originals)")

    for zip_file in zip_files:
        filepath = os.path.join(RESOURCEPACKS_DIR, zip_file)
        print(f"Analyzing: {zip_file}")
        result = analyze_zip(filepath)
        results.append(result)

    # Write output
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nAnalysis complete. Results written to: {OUTPUT_FILE}")
    print(f"Total packs analyzed: {len(results)}")

if __name__ == "__main__":
    main()
