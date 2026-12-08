"""Build target_systems.json from catalog evidence (optional GitHub README pass).

Usage:
  python3 build_target_systems.py
  python3 build_target_systems.py --fetch-readmes
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from target_systems import LOGOS, infer_entry

ROOT = Path(__file__).resolve().parent
GITHUB = re.compile(r"^https://github.com/([^/]+)/([^/]+)/?$")


def github_slug(url: str):
    match = GITHUB.fullmatch(url.strip())
    if not match:
        return None
    return match.group(1), match.group(2)


def fetch_readme(owner: str, repo: str) -> str:
    proc = subprocess.run(
        ["gh", "api", f"repos/{owner}/{repo}/readme"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        return ""
    try:
        payload = json.loads(proc.stdout)
        encoded = payload.get("content") or ""
        return base64.b64decode(encoded).decode("utf-8", errors="replace")
    except (json.JSONDecodeError, ValueError):
        return ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fetch-readmes",
        action="store_true",
        help="For still-unbadged playable GitHub rows, read the project README.",
    )
    parser.add_argument(
        "--catalog-only",
        action="store_true",
        help="Ignore previously fetched README evidence.",
    )
    args = parser.parse_args()

    entries = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    descriptions = json.loads((ROOT / "descriptions.json").read_text(encoding="utf-8"))

    previous = {}
    dest = ROOT / "target_systems.json"
    if dest.exists() and not args.catalog_only:
        previous = json.loads(dest.read_text(encoding="utf-8")).get("entries", {})

    extras = {}
    if args.fetch_readmes:
        pending = []
        for entry in entries:
            guess = infer_entry(entry, descriptions)
            if guess["systems"] or guess["kind"] != "playable":
                continue
            slug = github_slug(entry[3])
            if slug:
                pending.append((entry[2], slug))
        print(f"fetching {len(pending)} GitHub READMEs for unbadged playable rows")
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {
                pool.submit(fetch_readme, owner, repo): name
                for name, (owner, repo) in pending
            }
            for future in as_completed(futures):
                name = futures[future]
                try:
                    extras[name] = future.result()
                except Exception:
                    extras[name] = ""
        found = sum(1 for text in extras.values() if text)
        print(f"fetched {found}/{len(pending)} READMEs")

    mapped = {}
    for entry in entries:
        record = infer_entry(entry, descriptions, extras.get(entry[2], ""))
        prior = previous.get(entry[2], {})
        if (
            not extras.get(entry[2])
            and prior.get("source") in {"catalog+readme", "readme"}
            and prior.get("systems")
        ):
            merged = []
            seen = set()
            for key in list(record["systems"]) + list(prior["systems"]):
                if key in LOGOS and key not in seen:
                    merged.append(key)
                    seen.add(key)
            if merged != record["systems"]:
                record = dict(record)
                record["systems"] = merged
                record["source"] = "catalog+readme"
                record["evidence"] = (
                    "Catalog text plus previously fetched project README/support list."
                )
        mapped[entry[2]] = record

    payload = {
        "note": (
            "Target runtimes for Image-cell official logos. Keys are catalog "
            "project names. systems is the ordered list of logos to draw; empty "
            "means no logo. This is not a source-console map. Official logos "
            "are trademarks and are not covered by this repository's CC0 license; "
            "see images/systems/CREDITS.md."
        ),
        "logos": LOGOS,
        "entries": mapped,
    }
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    counts = {key: 0 for key in LOGOS}
    badged = 0
    for record in mapped.values():
        if record["systems"]:
            badged += 1
            for key in record["systems"]:
                counts[key] += 1
    print(f"wrote {dest.name}: {badged}/{len(entries)} badged")
    print(counts)


if __name__ == "__main__":
    main()
