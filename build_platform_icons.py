"""Generate original CC0 platform badges used in catalog Image cells.

Run: python build_platform_icons.py
Does not modify cover art. Output SVGs are geometric labels, not official logos.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
BADGES = json.loads((ROOT / "platform_badges.json").read_text(encoding="utf-8"))
OUT = ROOT / "images" / "platforms"


def glyph(mark, fg):
    """Tiny original marks. Intentionally not manufacturer lockups."""
    if mark == "wide-slate":
        return f'<rect x="18" y="10" width="28" height="14" rx="3" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "slate":
        return f'<rect x="22" y="10" width="20" height="14" rx="3" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "cart":
        return f'<rect x="20" y="10" width="24" height="14" rx="1" fill="none" stroke="{fg}" stroke-width="2"/><path d="M24 14h16" stroke="{fg}" stroke-width="2"/>'
    if mark == "snes-body":
        return f'<rect x="16" y="12" width="32" height="10" rx="4" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "diamond":
        return f'<path d="M32 8l10 10-10 10-10-10z" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "ring":
        return f'<ellipse cx="32" cy="16" rx="12" ry="6" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "portrait":
        return f'<rect x="24" y="8" width="16" height="20" rx="3" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "wide-portrait":
        return f'<rect x="20" y="10" width="24" height="16" rx="4" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "plus":
        return f'<path d="M32 8v16M24 16h16" stroke="{fg}" stroke-width="3" stroke-linecap="round"/>'
    if mark == "cube":
        return (
            f'<path d="M32 8l12 7v14l-12 7-12-7V15z" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<path d="M20 15l12 7 12-7M32 22v14" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "twin-bars":
        return f'<rect x="22" y="8" width="6" height="18" rx="2" fill="{fg}"/><rect x="36" y="8" width="6" height="18" rx="2" fill="{fg}"/>'
    if mark == "dual-screen":
        return (
            f'<rect x="22" y="8" width="20" height="8" rx="1" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<rect x="22" y="18" width="20" height="8" rx="1" fill="none" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "dual-screen-3":
        return (
            f'<rect x="20" y="8" width="20" height="8" rx="1" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<rect x="20" y="18" width="20" height="8" rx="1" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<text x="46" y="20" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="10" font-weight="700" fill="{fg}">3</text>'
        )
    if mark == "disc":
        return f'<circle cx="32" cy="16" r="8" fill="none" stroke="{fg}" stroke-width="2"/><circle cx="32" cy="16" r="2" fill="{fg}"/>'
    if mark == "two-discs":
        return (
            f'<circle cx="27" cy="16" r="7" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<circle cx="37" cy="16" r="7" fill="none" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "slim-slate":
        return f'<rect x="14" y="12" width="36" height="10" rx="4" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "three-bars":
        return (
            f'<rect x="20" y="14" width="6" height="12" rx="1" fill="{fg}"/>'
            f'<rect x="29" y="10" width="6" height="16" rx="1" fill="{fg}"/>'
            f'<rect x="38" y="8" width="6" height="18" rx="1" fill="{fg}"/>'
        )
    if mark == "round-square":
        return f'<rect x="20" y="8" width="24" height="18" rx="8" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "monitor":
        return (
            f'<rect x="18" y="8" width="28" height="16" rx="2" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<path d="M28 24h8v4h-8z" fill="{fg}"/>'
        )
    if mark == "crescent":
        return f'<path d="M38 8a10 10 0 1 0 0 16 8 8 0 1 1 0-16z" fill="{fg}"/>'
    if mark == "stick":
        return (
            f'<circle cx="32" cy="20" r="6" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<path d="M32 8v8" stroke="{fg}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="32" cy="7" r="3" fill="{fg}"/>'
        )
    if mark == "hucard":
        return f'<rect x="22" y="8" width="20" height="18" rx="1" fill="none" stroke="{fg}" stroke-width="2"/><path d="M26 12h12" stroke="{fg}" stroke-width="2"/>'
    if mark == "addon":
        return f'<rect x="16" y="14" width="32" height="10" rx="1" fill="none" stroke="{fg}" stroke-width="2"/><rect x="24" y="8" width="16" height="8" rx="1" fill="{fg}"/>'
    if mark == "hex":
        return f'<path d="M32 8l10 6v12l-10 6-10-6V14z" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "play":
        return f'<path d="M26 8l16 10-16 10z" fill="{fg}"/>'
    if mark == "window":
        return (
            f'<rect x="18" y="10" width="20" height="14" rx="2" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<rect x="26" y="14" width="20" height="14" rx="2" fill="none" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "nodes":
        return (
            f'<circle cx="20" cy="16" r="4" fill="{fg}"/>'
            f'<circle cx="44" cy="16" r="4" fill="{fg}"/>'
            f'<path d="M24 16h16" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "chip":
        return (
            f'<rect x="22" y="10" width="20" height="14" rx="1" fill="none" stroke="{fg}" stroke-width="2"/>'
            f'<path d="M22 13h-4M22 17h-4M22 21h-4M42 13h4M42 17h4M42 21h4" stroke="{fg}" stroke-width="2"/>'
        )
    if mark == "shield":
        return f'<path d="M32 8l12 4v8c0 8-8 12-12 14-4-2-12-6-12-14v-8z" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "nut":
        return f'<path d="M32 8l10 6v12l-10 6-10-6V14z" fill="none" stroke="{fg}" stroke-width="2"/><circle cx="32" cy="20" r="4" fill="none" stroke="{fg}" stroke-width="2"/>'
    if mark == "star":
        return f'<path d="M32 7l3 8h9l-7 5 3 9-8-5-8 5 3-9-7-5h9z" fill="{fg}"/>'
    raise ValueError(f"Unknown mark {mark}")


def svg_for(icon):
    bg, fg, mark, text = icon["bg"], icon["fg"], icon["mark"], icon["text"]
    title = icon["alt"]["en"]
    size = 18 if len(text) <= 3 else 15
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img">
  <title>{title} — original catalog badge, not an official logo</title>
  <rect width="64" height="64" rx="14" fill="{bg}"/>
  {glyph(mark, fg)}
  <text x="32" y="54" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="700" fill="{fg}">{text}</text>
</svg>
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, icon in BADGES["icons"].items():
        path = OUT / icon["file"]
        if path.stem != key:
            raise ValueError(f"Icon key {key} must match file stem {path.stem}")
        path.write_text(svg_for(icon), encoding="utf-8")
        print("wrote", path)
    print("ok", len(BADGES["icons"]))


if __name__ == "__main__":
    main()
