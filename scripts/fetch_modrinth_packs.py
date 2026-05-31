"""
从 Modrinth 搜索并下载与现有样本功能互补的 Minecraft 资源包。

用法：
    python scripts/fetch_modrinth_packs.py [--search-only] [--download-dir DIR] [--game-version VER]

参数：
    --search-only     仅搜索并生成报告，不下载
    --download-dir    下载目录，默认 Resourcepacks/
    --game-version    优先匹配的游戏版本，默认 1.21.8
"""

import json
import os
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime

# ── 配置 ──────────────────────────────────────────────

API_BASE = "https://api.modrinth.com/v2"
USER_AGENT = "Minecraft-Resourcepacks-Research/1.0 (github.com/research)"

# 现有样本的 Modrinth slug（用于过滤，避免重复下载）
EXISTING_SLUGS = {
    "better-leaves",              # Better-Leaves-9.5
    "chat-reporting-helper",      # Chat_Reporting_Helper
    "fresh-animations",           # FreshAnimations_v1.10.5
    "mandalas-gui-dark-mode",     # MandalasGUI+Dakmode
    # meme.teahouse.team 在 Modrinth 上可能没有，按名称模糊匹配
}

# 已知的大型综合包（出现在多个类别但只需下载一次）
MEGA_PACK_SLUGS = {
    "bare-bones",
    "faithful-32x",
    "default-hd-128x",
}

# 目标类别：与现有样本功能互补
TARGET_CATEGORIES = [
    {"slug": "audio",           "label": "声音替换",     "limit": 5},
    {"slug": "core-shaders",    "label": "着色器",       "limit": 5},
    {"slug": "environment",     "label": "天空/天气/环境", "limit": 5},
    {"slug": "fonts",           "label": "字体包",       "limit": 5},
    {"slug": "equipment",       "label": "装备模型",     "limit": 5},
    {"slug": "blocks",          "label": "方块材质",     "limit": 8},
    {"slug": "items",           "label": "物品材质",     "limit": 10},
    {"slug": "models",          "label": "模型替换",     "limit": 8},
    {"slug": "locale",          "label": "语言/本地化",   "limit": 8},
]


# ── API 调用 ──────────────────────────────────────────

def api_get(path, params=None):
    """调用 Modrinth API，返回解析后的 JSON。"""
    url = API_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"  [WARN] API 请求失败: {e.code} {e.reason} — {url}")
        return None
    except Exception as e:
        print(f"  [WARN] API 请求异常: {e} — {url}")
        return None


def search_packs(category_slug, limit=5, game_version=None):
    """按类别搜索资源包，按下载量排序。"""
    facets = [
        ["project_type:resourcepack"],
        [f"categories:{category_slug}"],
    ]
    if game_version:
        facets.append([f"versions:{game_version}"])

    params = {
        "facets": json.dumps(facets),
        "limit": limit,
        "index": "downloads",
    }
    data = api_get("/search", params)
    if not data:
        return []
    return data.get("hits", [])


def get_project(project_id):
    """获取项目详情。"""
    return api_get(f"/project/{project_id}")


def get_download_url(project_id, game_version=None):
    """获取项目最新版本的下载链接。"""
    params = {}
    if game_version:
        params["game_versions"] = json.dumps([game_version])
    versions = api_get(f"/project/{project_id}/version", params)
    if not versions:
        # 回退：不限版本
        versions = api_get(f"/project/{project_id}/version")
    if not versions:
        return None, None, None
    # 取第一个（最新）版本
    ver = versions[0]
    files = ver.get("files", [])
    if not files:
        return None, None, None
    primary = next((f for f in files if f.get("primary")), files[0])
    return primary.get("url"), primary.get("filename"), ver.get("game_versions", [])


# ── 下载 ──────────────────────────────────────────────

def download_file(url, dest_path):
    """下载文件到指定路径。"""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            total = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            with open(dest_path, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total > 0:
                        pct = downloaded * 100 // total
                        print(f"\r  下载中: {pct}% ({downloaded // 1024}KB / {total // 1024}KB)", end="", flush=True)
            print()
        return True
    except Exception as e:
        print(f"  [WARN] 下载失败: {e}")
        return False


# ── 报告生成 ──────────────────────────────────────────

def generate_report(results, output_path):
    """生成 Markdown 报告。"""
    lines = [
        "# Modrinth 扩展样本报告",
        "",
        f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"> 搜索条件: 资源包(project_type:resourcepack)，按下载量降序",
        "",
        "---",
        "",
    ]

    total_packs = 0
    for cat in TARGET_CATEGORIES:
        slug = cat["slug"]
        label = cat["label"]
        hits = results.get(slug, [])
        if not hits:
            continue

        lines.append(f"## {label} (`{slug}`)")
        lines.append("")
        lines.append(f"| # | 名称 | 下载量 | 分辨率 | 说明 | 已下载 |")
        lines.append(f"|---|------|--------|--------|------|--------|")

        for i, hit in enumerate(hits, 1):
            title = hit.get("title", "?")
            desc = (hit.get("description") or "")[:80]
            downloads = hit.get("downloads", 0)
            dl_str = f"{downloads:,}"
            cats = hit.get("categories", [])
            res = next((c for c in cats if c.endswith("x") or c.endswith("x+")), "—")
            downloaded = "✅" if hit.get("_downloaded") else "❌"
            # 用 slug 做链接
            slug_name = hit.get("slug", hit.get("project_id", ""))
            link = f"[{title}](https://modrinth.com/resourcepack/{slug_name})"
            lines.append(f"| {i} | {link} | {dl_str} | {res} | {desc} | {downloaded} |")
            total_packs += 1

        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(f"共搜索到 **{total_packs}** 个扩展样本。")
    lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"报告已生成: {output_path}")


# ── 主流程 ────────────────────────────────────────────

def main():
    import argparse
    parser = argparse.ArgumentParser(description="从 Modrinth 搜索并下载资源包")
    parser.add_argument("--search-only", action="store_true", help="仅搜索，不下载")
    parser.add_argument("--download-dir", default="Resourcepacks", help="下载目录")
    parser.add_argument("--game-version", default="1.21.8", help="优先匹配的游戏版本")
    parser.add_argument("--report", default="docs/Modrinth扩展样本.md", help="报告输出路径")
    args = parser.parse_args()

    # 确定项目根目录（脚本在 scripts/ 下）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    download_dir = os.path.join(project_root, args.download_dir)
    report_path = os.path.join(project_root, args.report)

    os.makedirs(download_dir, exist_ok=True)
    os.makedirs(os.path.dirname(report_path), exist_ok=True)

    print(f"目标版本: {args.game_version}（无结果时自动回退）")
    print(f"下载目录: {download_dir}")
    print()

    results = {}
    seen_ids = set()       # 跨类别去重：已出现的 project_id
    mega_seen = set()      # 综合包只在第一个出现的类别中保留

    for cat in TARGET_CATEGORIES:
        slug = cat["slug"]
        label = cat["label"]
        print(f"━━━ 搜索类别: {label} ({slug}) ━━━")

        hits = search_packs(slug, limit=cat["limit"], game_version=args.game_version)

        # 如果指定了版本但没结果，回退到不限版本
        if not hits and args.game_version:
            print(f"  版本 {args.game_version} 无结果，回退到不限版本...")
            hits = search_packs(slug, limit=cat["limit"], game_version=None)

        # 过滤：已有样本 + 跨类别去重 + 综合包去重
        filtered = []
        for h in hits:
            pid = h.get("project_id", "")
            hslug = h.get("slug", "")
            if hslug in EXISTING_SLUGS:
                continue
            if pid in seen_ids:
                continue
            if hslug in MEGA_PACK_SLUGS:
                if hslug in mega_seen:
                    continue
                mega_seen.add(hslug)
            seen_ids.add(pid)
            filtered.append(h)
        hits = filtered

        print(f"  找到 {len(hits)} 个资源包")

        for hit in hits:
            hit["_downloaded"] = False
            title = hit.get("title", "?")
            downloads = hit.get("downloads", 0)
            print(f"  - {title} ({downloads:,} 下载)")

            if not args.search_only:
                # 获取下载链接
                url, filename, ver_list = get_download_url(hit["project_id"], args.game_version)
                if not url:
                    # 回退
                    url, filename, ver_list = get_download_url(hit["project_id"], None)
                if url and filename:
                    dest = os.path.join(download_dir, filename)
                    if os.path.exists(dest):
                        print(f"  已存在，跳过: {filename}")
                        hit["_downloaded"] = True
                    else:
                        print(f"  下载: {filename}")
                        if download_file(url, dest):
                            hit["_downloaded"] = True
                else:
                    print(f"  [WARN] 无法获取下载链接")
                # 避免请求过快
                time.sleep(0.3)

        results[slug] = hits
        print()

    # 生成报告
    generate_report(results, report_path)
    print("完成！")


if __name__ == "__main__":
    main()
