"""Render-time cover overlays: official target-system icons with a reverse halo.

Original cover files are never overwritten. Output lives in images/badged/.
"""

from __future__ import annotations

import colorsys
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import cairosvg
from PIL import Image, ImageFilter

from target_systems import LOGOS, SYS_ORDER

ROOT = Path(__file__).resolve().parent
SYSTEMS = ROOT / "images" / "systems"
OUT = ROOT / "images" / "badged"
ICONS_OUT = OUT / "icons"
COVER_W = 160
ICON_H = 18
MARGIN = 5
GAP = 2
# Display-pixel dual stroke: saturated complement inner ring + B/W outer hook.
# Applied at final thumbnail size so LANCZOS downscale cannot wash the ring out.
INNER_PX = 2
OUTER_PX = 4
UA = (
    "ReverseEngineeringAtlas/1.0 "
    "(https://github.com/jammyfu/reverse-engineering-atlas; catalog overlay)"
)


def slug(name: str) -> str:
    text = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return text[:96] or hashlib.sha1(name.encode()).hexdigest()[:12]


def _dilate(mask: Image.Image, px: int) -> Image.Image:
    if px <= 0:
        return mask
    k = px * 2 + 1
    return mask.filter(ImageFilter.MaxFilter(k))


def _hard_mask(mask: Image.Image, threshold: int = 80) -> Image.Image:
    """Binary alpha: fully on or fully off, no washed-out fringe."""
    if mask.mode != "L":
        mask = mask.split()[-1]
    return mask.point(lambda a: 255 if a >= threshold else 0)


def _luma(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def stroke_colors(icon: Image.Image) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    """Saturated complementary inner stroke and a pure black or white outer hook."""
    avg = _average_opaque(icon)
    r, g, b = [c / 255.0 for c in avg]
    mx, mn = max(r, g, b), min(r, g, b)
    sat = 0.0 if mx < 1e-6 else (mx - mn) / mx
    lum = _luma(avg) / 255.0
    if sat < 0.22:
        invert = (255, 255, 255) if lum <= 0.62 else (0, 0, 0)
    else:
        h, _s, _v = colorsys.rgb_to_hsv(r, g, b)
        ir, ig, ib = colorsys.hsv_to_rgb((h + 0.5) % 1.0, 1.0, 0.95)
        invert = (int(round(ir * 255)), int(round(ig * 255)), int(round(ib * 255)))
    outer = (0, 0, 0) if _luma(invert) >= 128 else (255, 255, 255)
    return invert, outer


def _halo_widths(display_h: int) -> tuple[int, int]:
    inner = max(INNER_PX, round(INNER_PX * display_h / ICON_H))
    outer = max(OUTER_PX, round(OUTER_PX * display_h / ICON_H))
    if outer < inner + 2:
        outer = inner + 2
    return inner, outer


def _average_opaque(im: Image.Image) -> tuple[int, int, int]:
    px = list(im.getdata())
    rs = gs = bs = n = 0
    for r, g, b, a in px:
        if a < 32:
            continue
        rs += r
        gs += g
        bs += b
        n += 1
    if not n:
        return (128, 128, 128)
    return rs // n, gs // n, bs // n


def _fit_height(im: Image.Image, height: int) -> Image.Image:
    if im.height == height:
        return im
    width = max(1, round(im.width * height / im.height))
    return im.resize((width, height), Image.Resampling.LANCZOS)


def raster_logo(key: str, height: int) -> Image.Image:
    path = SYSTEMS / LOGOS[key]["file"]
    png = cairosvg.svg2png(url=str(path), output_height=height)
    im = Image.open(BytesIO(png)).convert("RGBA")
    return _fit_height(im, height)


def outlined_icon(key: str, display_h: int = ICON_H) -> Image.Image:
    """Official mark plus a hard dual stroke: complement inner, B/W outer hook."""
    icon = _fit_height(raster_logo(key, display_h * 3), display_h)
    invert, outer_rgb = stroke_colors(icon)
    inner, outer = _halo_widths(display_h)
    pad = outer + 1
    W, H = icon.width + pad * 2, icon.height + pad * 2
    alpha = Image.new("L", (W, H), 0)
    alpha.paste(_hard_mask(icon.split()[-1]), (pad, pad))
    outer_mask = _hard_mask(_dilate(alpha, outer))
    ring_mask = _hard_mask(_dilate(alpha, inner))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(Image.new("RGBA", (W, H), outer_rgb + (255,)), (0, 0), outer_mask)
    canvas.paste(Image.new("RGBA", (W, H), invert + (255,)), (0, 0), ring_mask)
    canvas.paste(icon, (pad, pad), icon)
    return canvas


def icon_strip(keys: list[str], display_h: int = ICON_H) -> Image.Image:
    icons = [outlined_icon(k, display_h) for k in keys]
    gap = GAP
    width = sum(im.width for im in icons) + gap * max(0, len(icons) - 1)
    height = max(im.height for im in icons)
    strip = Image.new("RGBA", (max(1, width), height), (0, 0, 0, 0))
    x = 0
    for im in icons:
        y = height - im.height
        strip.paste(im, (x, y), im)
        x += im.width + gap
    return strip


def cover_fit_width(im: Image.Image, width: int) -> Image.Image:
    height = max(1, round(im.height * width / im.width))
    return im.resize((width, height), Image.Resampling.LANCZOS)


def overlay_icons(cover: Image.Image, keys: list[str]) -> Image.Image:
    # Composite at the README thumbnail size so the hook stays a hard pixel ring.
    work = cover_fit_width(cover.convert("RGBA"), COVER_W)
    strip = icon_strip(keys)
    x = work.width - strip.width - MARGIN
    y = work.height - strip.height - MARGIN
    work.paste(strip, (max(0, x), max(0, y)), strip)
    return work


def _image_from_bytes(data: bytes, src: str) -> Image.Image:
    if data.lstrip().startswith(b"<") or src.lower().endswith(".svg"):
        png = cairosvg.svg2png(bytestring=data)
        data = png
    im = Image.open(BytesIO(data))
    im.load()
    return im.convert("RGBA")


def fetch_cover(src: str) -> Image.Image:
    path = ROOT / src if not str(src).startswith("http") else None
    if path and path.is_file():
        return _image_from_bytes(path.read_bytes(), src)
    last = None
    for attempt in range(4):
        try:
            req = Request(src, headers={"User-Agent": UA, "Accept": "image/*,*/*"})
            with urlopen(req, timeout=25) as resp:
                data = resp.read()
            return _image_from_bytes(data, src)
        except (HTTPError, URLError, OSError, ValueError) as exc:
            last = exc
            time.sleep(0.4 * (attempt + 1))
    raise RuntimeError(f"cover fetch failed {src}: {last}")


def save_webp(im: Image.Image, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGBA").save(dest, "WEBP", quality=84, method=4)


def combo_name(keys: list[str]) -> str:
    return "-".join(keys) or "none"


def compose_all(entries, image_record, target_keys) -> dict:
    """Return {catalog_name: relative path} for generated overlays."""
    OUT.mkdir(parents=True, exist_ok=True)
    ICONS_OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    combos = {}
    for entry in entries:
        keys = target_keys(entry)
        if not keys:
            continue
        combos[combo_name(keys)] = keys
        record = image_record(entry[2])
        if record:
            jobs.append((entry[2], record[1], keys, True))
        else:
            jobs.append((entry[2], None, keys, False))

    for name, keys in combos.items():
        dest = ICONS_OUT / f"{name}.webp"
        save_webp(icon_strip(keys, display_h=32), dest)

    mapping = {}
    wanted = set()
    fetches = [(n, src, keys) for n, src, keys, has in jobs if has]
    print(f"composing {len(fetches)} cover overlays, {len(combos)} icon strips")

    def one(item):
        name, src, keys = item
        cover = fetch_cover(src)
        return name, overlay_icons(cover, keys)

    failures = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {pool.submit(one, item): item[0] for item in fetches}
        for future in as_completed(future_map):
            name = future_map[future]
            try:
                _, composed = future.result()
                dest = OUT / f"{slug(name)}.webp"
                n = 0
                while dest in wanted:
                    n += 1
                    dest = OUT / f"{slug(name)}-{n}.webp"
                save_webp(composed, dest)
                mapping[name] = dest.relative_to(ROOT).as_posix()
                wanted.add(dest)
            except Exception as exc:
                failures.append((name, str(exc)))

    for name, src, keys, has in jobs:
        if name in mapping:
            continue
        dest = ICONS_OUT / f"{combo_name(keys)}.webp"
        mapping[name] = dest.relative_to(ROOT).as_posix()
        wanted.add(dest)

    for extra in list(OUT.glob("*.webp")) + list(ICONS_OUT.glob("*.webp")):
        if extra not in wanted:
            extra.unlink()

    if failures:
        print(f"overlay fetch failures: {len(failures)}")
        for name, err in failures[:8]:
            print(" ", name, err)
    print(f"wrote {len(mapping)} overlay paths")
    return mapping


if __name__ == "__main__":
    raise SystemExit("Run python3 render.py (it composes overlays).")
