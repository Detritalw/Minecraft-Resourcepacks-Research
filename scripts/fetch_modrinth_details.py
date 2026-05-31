#!/usr/bin/env python3
"""
Fetch detailed information from the Modrinth API for 36 resource packs.
Outputs modrinth_details.json with project metadata.
"""

import json
import time
import urllib.request
import urllib.error

BASE_URL = "https://api.modrinth.com/v2/project/"
USER_AGENT = "Minecraft-Resourcepacks-Research/1.0"
DELAY = 0.3  # seconds between requests

SLUGS = [
    "vvi", "enhanced-audio", "dungeons-crit-sound", "gentler-weather-sounds",
    "golden-days", "fullbright-ub", "default-dark-mode", "glowing-glints",
    "recolourful-containers-gui", "shrimps-immersive-interfaces",
    "dramatic-skys", "bare-bones", "simple-grass-flowers", "cubic-sun-moon",
    "faithful-32x", "icons", "qraftys-capitalized-font", "ashen",
    "als-dungeons-boss-bars", "default-hd-128x", "even-better-enchants",
    "fancy-crops", "programmer-art-fix", "new-glowing-ores", "low-fire-pack",
    "enchant-icons-countxd", "fresh-waystones-texture",
    "fast-better-grass", "fresh-animations-extensions", "detailed-animations",
    "icon-xaeros", "translations-for-sodium", "ecst", "teddy", "nofog",
    "roman-numerals-for-enchant-icons",
]

OUTPUT_PATH = r"D:\GitProjects\Minecraft-Resourcepacks-Research\scripts\modrinth_details.json"


def fetch_project(slug: str) -> dict:
    """Fetch a single project from the Modrinth API."""
    url = BASE_URL + slug
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code} for slug '{slug}'")
        return {"slug": slug, "error": f"HTTP {e.code}"}
    except urllib.error.URLError as e:
        print(f"  URL error for slug '{slug}': {e.reason}")
        return {"slug": slug, "error": str(e.reason)}


def extract_fields(raw: dict) -> dict:
    """Extract the requested fields from a raw API response."""
    if "error" in raw:
        return raw

    body = raw.get("body", "") or ""
    return {
        "slug": raw.get("slug"),
        "title": raw.get("title"),
        "description_short": raw.get("description"),
        "body": body[:500],
        "license": raw.get("license"),
        "game_versions": raw.get("game_versions", []),
        "downloads": raw.get("downloads"),
        "date_created": raw.get("published"),       # API field is "published"
        "date_modified": raw.get("updated"),         # API field is "updated"
        "source_url": raw.get("source_url"),
        "wiki_url": raw.get("wiki_url"),
        "discord_url": raw.get("discord_url"),
        "client_side": raw.get("client_side"),
        "server_side": raw.get("server_side"),
        "donation_urls": raw.get("donation_urls", []),
    }


def main():
    results = []
    total = len(SLUGS)
    for i, slug in enumerate(SLUGS, 1):
        print(f"[{i}/{total}] Fetching '{slug}'...")
        raw = fetch_project(slug)
        entry = extract_fields(raw)
        results.append(entry)
        if i < total:
            time.sleep(DELAY)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    errors = [r for r in results if "error" in r]
    print(f"\nDone. Saved {len(results)} entries to {OUTPUT_PATH}")
    if errors:
        print(f"  {len(errors)} errors occurred:")
        for e in errors:
            print(f"    - {e['slug']}: {e['error']}")
    else:
        print("  All requests succeeded.")


if __name__ == "__main__":
    main()
