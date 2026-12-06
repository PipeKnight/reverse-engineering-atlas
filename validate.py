"""Offline integrity checks for the atlas and its skill technology map."""

import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse


def check(condition, message):
    if not condition:
        raise ValueError(message)


def https_url(value):
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc)


def main():
    entries = json.loads(Path("data.json").read_text(encoding="utf-8"))
    descriptions = json.loads(Path("descriptions.json").read_text(encoding="utf-8"))
    skill_map = json.loads(Path("skill-map.json").read_text(encoding="utf-8"))
    languages = {"en", "zh-CN", "zh-TW", "ja", "ko"}
    names = [entry[2] for entry in entries]
    check(len(names) == len(set(names)), "Duplicate catalog project names")
    urls = [entry[3].rstrip("/").lower() for entry in entries]
    duplicates = [url for url, count in Counter(urls).items() if count > 1]
    check(not duplicates, f"Duplicate catalog URLs: {duplicates}")
    for entry in entries:
        check(len(entry) == 6, f"Expected six columns: {entry}")
        check(https_url(entry[3]), f"Invalid project URL: {entry[2]}")
        check(entry[4] in {"Yes", "No", "Unverified"}, f"Invalid REA tag: {entry[2]}")
        check(entry[2] in descriptions, f"Missing descriptions: {entry[2]}")
        check(set(descriptions[entry[2]]) == languages, f"Missing language: {entry[2]}")
        check(all(descriptions[entry[2]].values()), f"Empty description: {entry[2]}")
    check(skill_map["schema_version"] == 1, "Unsupported skill-map schema")
    skills = skill_map["skills"]
    check(len(skills) == 10, "The requested map must contain exactly ten skills")
    check(len({skill["id"] for skill in skills}) == 10, "Duplicate skill ids")
    mapped = set()
    for skill in skills:
        check(skill["repo"] in names, f"Skill source absent from catalog: {skill['repo']}")
        check(https_url(skill["source"]), f"Invalid skill source: {skill['id']}")
        check(set(skill["summary"]) == {"en", "zh-CN"}, f"Missing skill summary: {skill['id']}")
        check(set(skill["limitations"]) == {"en", "zh-CN"}, f"Missing limitations: {skill['id']}")
        check(skill["license"]["label"], f"Missing license status: {skill['id']}")
        check(https_url(skill["license"]["source"]), f"Invalid license source: {skill['id']}")
        check(len(skill["related"]) == len(set(skill["related"])), f"Duplicate mapped project: {skill['id']}")
        check(bool(skill["related"]), f"Empty technique mapping: {skill['id']}")
        for name in skill["related"]:
            check(name in names, f"Mapped project absent from catalog: {name}")
            mapped.add(name)
    evidence = skill_map["project_evidence"]
    for name in mapped | {skill["repo"] for skill in skills}:
        check(name in evidence, f"Missing project evidence: {name}")
        check(https_url(evidence[name]["source"]), f"Invalid evidence URL: {name}")
        check(evidence[name]["checked_on"] == skill_map["checked_on"], f"Evidence date mismatch: {name}")
        check(bool(evidence[name]["note"]), f"Empty evidence note: {name}")
    groups = json.loads(Path("game_groups.json").read_text(encoding="utf-8"))
    platforms = {"switch2", "switch", "nes", "snes", "md", "saturn", "gb", "gba", "n64", "gc", "wii", "ds", "3ds", "ps1", "ps2", "xbox", "pc"}
    grouped = []
    for group in groups["groups"]:
        check(group["platform"] in platforms, f"Unknown game-group platform: {group['id']}")
        check(set(group["titles"]) == languages, f"Missing group titles: {group['id']}")
        check(len(group["projects"]) >= 2, f"Group must keep multiple projects: {group['id']}")
        for project in group["projects"]:
            check(project in names, f"Grouped project absent from catalog: {project}")
            grouped.append(project)
    check(len(grouped) == len(set(grouped)), "A project appears in more than one game group")
    check(Path("images/hot-switch2-collage.webp").is_file(), "Missing Switch 2 cover collage")

    targets = json.loads(Path("target_systems.json").read_text(encoding="utf-8"))
    check("CC0" in Path("images/systems/CREDITS.md").read_text(encoding="utf-8"), "Missing systems logo credits")
    credits = Path("images/systems/CREDITS.md").read_text(encoding="utf-8").lower()
    check("does not cover" in credits, "Credits must say CC0 does not cover logos")
    names_set = set(names)
    for key, icon in targets["logos"].items():
        path = Path("images/systems") / icon["file"]
        check(path.is_file() and path.stat().st_size > 64, f"Missing system logo: {key}")
        check(set(icon["alt"]) == languages, f"Missing logo alt language: {key}")
        check(path.read_text(encoding="utf-8").lstrip().startswith("<svg") or path.read_text(encoding="utf-8").lstrip().startswith("<?xml"), f"Logo is not SVG: {key}")
        check("not an official logo" not in path.read_text(encoding="utf-8"), f"Homemade disclaimer left on official logo: {key}")
    check(set(targets["entries"]) == names_set, "target_systems.json must list every catalog entry")
    homemade = Path("images/platforms")
    if homemade.exists():
        leftovers = [p.name for p in homemade.glob("*.svg")]
        check(not leftovers, f"Homemade platform badges still present: {leftovers}")
    for project, record in targets["entries"].items():
        check(project in names_set, f"Target-system row absent from catalog: {project}")
        for key in record.get("systems", []):
            check(key in targets["logos"], f"Unknown target system {key} on {project}")

    for filename in ["README.md", "README.zh-CN.md", "README.zh-TW.md", "README.ja.md", "README.ko.md"]:
        rendered = Path(filename).read_text(encoding="utf-8")
        check("SKILL_MAP" in rendered, f"Missing skill map navigation: {filename}")
        check("REA Atlas" not in rendered and "jammyfu/rea-atlas" not in rendered, f"Old atlas branding: {filename}")
        check("Reverse Engineering Atlas" in rendered, f"Missing atlas brand: {filename}")
        check("images/hot-switch2-collage.webp" in rendered, f"Missing Switch 2 collage: {filename}")
        check(rendered.index("images/atlas-hero.webp") < rendered.index("images/hot-switch2-collage.webp") < rendered.index("## "), f"Collage must sit below the hero and above Contents: {filename}")
        check("images/platforms/" not in rendered, f"Homemade platform badges still rendered in {filename}")
        check('src="images/systems/' not in rendered, f"Raw system SVGs should not appear as images in {filename}")
        check("<br><img" not in rendered, f"Logos must overlay the cover, not sit under it: {filename}")
        for entry in entries:
            check(f'href="{entry[3]}"' in rendered, f"Catalog entry omitted from {filename}: {entry[2]}")
            systems = targets["entries"][entry[2]].get("systems", [])
            if systems:
                check("images/badged/" in rendered, f"Missing overlay directory in {filename}")
        for anchor in ["atlas-start", "atlas-skills", "atlas-policy", "atlas-games", "atlas-app", "atlas-protocol", "atlas-firmware", "atlas-security", "atlas-tooling", "atlas-rea", "atlas-data"]:
            check(f'<a id="{anchor}"></a>' in rendered, f"Missing navigation target in {filename}: {anchor}")
        check(rendered.index('id="atlas-games"') < rendered.index('id="atlas-rea"'), f"REA subset dominates the catalog: {filename}")
        check(rendered.count("<details>") == rendered.count("</details>") and rendered.count("<details>") > 1, f"Invalid optional-view markup: {filename}")
        heading_ids = set(re.findall(r'<a id="([^"]+)"></a>', rendered))
        seen = Counter()
        for heading in re.findall(r'^#{1,6} (.+)$', rendered, re.M):
            slug = re.sub(r'[^\w\- ]', '', heading.strip().lower()).replace(' ', '-')
            heading_ids.add(slug if seen[slug] == 0 else f'{slug}-{seen[slug]}')
            seen[slug] += 1
        for target in re.findall(r'\]\(#([^)]*)\)', rendered):
            check(target in heading_ids, f"Broken in-page link in {filename}: #{target}")
        for skill in skills:
            check(skill["repo"] in rendered, f"Missing skill in {filename}: {skill['repo']}")
    print(f"OK: {len(entries)} catalog entries, 5 languages, 10 skill mappings, {len(mapped)} related projects")


if __name__ == "__main__":
    main()
