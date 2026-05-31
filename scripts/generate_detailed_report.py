"""
合并 pack_analysis.json 和 modrinth_details.json，生成详细报告。
"""
import json
import os
from datetime import datetime

script_dir = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(script_dir)

with open(os.path.join(script_dir, 'pack_analysis.json'), 'r', encoding='utf-8') as f:
    analysis = {item['filename']: item for item in json.load(f)}
with open(os.path.join(script_dir, 'modrinth_details.json'), 'r', encoding='utf-8') as f:
    details = {item['slug']: item for item in json.load(f)}

slug_to_file = {
    'vvi': "§a§lVocal Villagers §r§71.2.zip",
    'enhanced-audio': 'Enhanced Audio r7.zip',
    'dungeons-crit-sound': 'MC_Dungeons_Crit 1.21.7 - 1.21.8.zip',
    'gentler-weather-sounds': 'Gentler Weather Sounds 2.2.0.zip',
    'golden-days': 'golden-days-base-1.21.x-1.15.5.zip',
    'fullbright-ub': 'Fullbright-UB-1.21.zip',
    'default-dark-mode': 'Default-Dark-Mode-1.21.11-2026.4.0.zip',
    'glowing-glints': 'Enchantment Outlines.zip',
    'recolourful-containers-gui': 'Recolourful Containers 3.1.1 (1.19.4+).zip',
    'shrimps-immersive-interfaces': '§6Immersive§8_§6Interfaces§8.zip',
    'dramatic-skys': 'Dramatic Skys Demo 1.5.3.36.4.zip',
    'bare-bones': 'Bare Bones 1.21.11.zip',
    'simple-grass-flowers': 'Simple Grass Flowers v1.9.6.zip',
    'cubic-sun-moon': 'cubic-sun-moon-v1.8.5.zip',
    'faithful-32x': 'Faithful 32x - 1.21.8.zip',
    'icons': 'Icons v.1.13.3.zip',
    'qraftys-capitalized-font': "qrafty's-capitalized-font-3.1.zip",
    'ashen': 'Ashen_16x.zip',
    'als-dungeons-boss-bars': "AL's Dungeons Boss Bars 1.0.2.zip",
    'default-hd-128x': 'Default HD 128x Demo 1.8.2.5.zip',
    'even-better-enchants': 'EvenBetterEnchants_v3_1.21.5+.zip',
    'fancy-crops': 'Fancy Crops v1.3.zip',
    'programmer-art-fix': 'ProgrammerArtFix-26.0.zip',
    'new-glowing-ores': 'NewGlowingOres-§6[Border]§r.zip',
    'low-fire-pack': 'Low Fire.zip',
    'enchant-icons-countxd': 'enchant-icons-1.21.7-1.21.8-v1.3.zip',
    'fresh-waystones-texture': 'waystones_1.21.8.zip',
    'fast-better-grass': 'Fast Better Grass.zip',
    'fresh-animations-extensions': 'FA+All_Extensions-v1.8.1.zip',
    'detailed-animations': 'DetailedAnimationsReworked - V1.15 PATCH.zip',
    'icon-xaeros': "Icon Xaero's 1.22.zip",
    'translations-for-sodium': 'SodiumTranslations.zip',
    'ecst': '探险者指针结构汉化 v3.1.zip',
    'teddy': '§lTeddy Totems.zip',
    'nofog': 'NoFog.zip',
    'roman-numerals-for-enchant-icons': 'Roman Numerals for Enchant Icons (gray).zip',
}

categories = [
    ('audio', '声音替换', ['vvi', 'enhanced-audio', 'dungeons-crit-sound', 'gentler-weather-sounds', 'golden-days']),
    ('core-shaders', '着色器', ['fullbright-ub', 'default-dark-mode', 'glowing-glints', 'recolourful-containers-gui', 'shrimps-immersive-interfaces']),
    ('environment', '天空/天气/环境', ['dramatic-skys', 'bare-bones', 'simple-grass-flowers', 'cubic-sun-moon']),
    ('fonts', '字体包', ['faithful-32x', 'icons', 'qraftys-capitalized-font', 'ashen', 'als-dungeons-boss-bars']),
    ('equipment', '装备模型', ['default-hd-128x', 'even-better-enchants']),
    ('blocks', '方块材质', ['fancy-crops', 'programmer-art-fix', 'new-glowing-ores', 'low-fire-pack']),
    ('items', '物品材质', ['enchant-icons-countxd', 'fresh-waystones-texture']),
    ('models', '模型替换', ['fast-better-grass', 'fresh-animations-extensions', 'detailed-animations', 'icon-xaeros']),
    ('locale', '语言/本地化', ['translations-for-sodium', 'ecst', 'teddy', 'nofog', 'roman-numerals-for-enchant-icons']),
]


def fmt_ver(versions):
    if not versions:
        return '—'
    mc = [v for v in versions if v[0].isdigit() and 'w' not in v]
    if len(mc) > 5:
        return f'{mc[0]} ~ {mc[-1]} ({len(mc)} 个版本)'
    return ', '.join(mc)


def fmt_date(iso_str):
    if not iso_str:
        return '—'
    return iso_str[:10]


def fmt_license(lic):
    if not lic:
        return '—'
    name = lic.get('name', '')
    lid = lic.get('id', '')
    if name:
        return name
    return lid or '—'


lines = [
    '# Modrinth 扩展样本详细报告',
    '',
    f'> 生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
    f'> 数据来源: Modrinth API v2 + 本地 zip 文件分析',
    f'> 共计: 36 个资源包, 8 个功能类别',
    '',
    '---',
    '',
    '## 目录',
    '',
]
for cat_slug, label, _ in categories:
    lines.append(f'- [{label}](#{cat_slug})')
lines.extend(['', '---', ''])

for cat_slug, label, slugs in categories:
    lines.append(f'## {label} {{#{cat_slug}}}')
    lines.append('')

    for slug in slugs:
        d = details.get(slug, {})
        fname = slug_to_file.get(slug, '?')
        a = analysis.get(fname, {})
        title = d.get('title', slug)
        dl = d.get('downloads', 0)
        desc_short = d.get('description_short', '')
        body = (d.get('body') or '').replace('\n', ' ')[:300]
        lic = fmt_license(d.get('license'))
        ver_range = fmt_ver(d.get('game_versions', []))
        created = fmt_date(d.get('date_created'))
        modified = fmt_date(d.get('date_modified'))
        source = d.get('source_url') or ''
        discord = d.get('discord_url') or ''
        wiki = d.get('wiki_url') or ''
        client = d.get('client_side', '?')

        pack_fmt = a.get('pack_mcmeta', {}).get('pack_format', '—')
        pack_desc = a.get('pack_mcmeta', {}).get('description', '')
        if isinstance(pack_desc, list):
            pack_desc = '(富文本 JSON)'
        res_types = ', '.join(a.get('resource_types', [])) or '—'
        ns_list = a.get('namespaces', [])
        ns_str = ', '.join(ns_list) if ns_list else '—'
        total_files = a.get('total_files', '—')
        overlay_dirs = [d2 for d2 in a.get('notable_directories', []) if 'overlay' in d2.lower() or d2.startswith('overlay')]

        lines.append(f'### {title}')
        lines.append('')
        lines.append(f'| 属性 | 值 |')
        lines.append(f'|------|-----|')
        lines.append(f'| **Modrinth slug** | [`{slug}`](https://modrinth.com/resourcepack/{slug}) |')
        lines.append(f'| **下载量** | {dl:,} |')
        lines.append(f'| **许可证** | {lic} |')
        lines.append(f'| **支持版本** | {ver_range} |')
        lines.append(f'| **创建日期** | {created} |')
        lines.append(f'| **最后更新** | {modified} |')
        lines.append(f'| **客户端** | {client} |')
        if source:
            lines.append(f'| **源码** | [{source}]({source}) |')
        if discord:
            lines.append(f'| **Discord** | [链接]({discord}) |')
        if wiki:
            lines.append(f'| **Wiki** | [{wiki}]({wiki}) |')
        lines.append(f'| **pack_format** | {pack_fmt} |')
        lines.append(f'| **文件总数** | {total_files} |')
        lines.append(f'| **资源类型** | {res_types} |')
        lines.append(f'| **命名空间** | {ns_str} |')
        if overlay_dirs:
            lines.append(f'| **overlay 目录** | {len(overlay_dirs)} 个 |')
        lines.append(f'| **本地文件** | `{fname}` |')
        lines.append('')
        lines.append(f'> {desc_short}')
        lines.append('')
        if body and len(body) > 20:
            clean = body.replace('  ', ' ')[:250]
            lines.append(f'**介绍摘要**: {clean}...')
            lines.append('')

lines.extend(['---', '', '*报告由脚本自动生成*', ''])

out_path = os.path.join(root, 'docs', 'Modrinth扩展样本详细报告.md')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print(f'Generated: {len(lines)} lines -> {out_path}')
