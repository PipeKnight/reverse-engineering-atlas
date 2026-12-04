#!/usr/bin/env python3
"""Compose the Switch 2 cover collage used above Contents in the READMEs."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "images" / "hot-switch2-collage.webp"
UA = (
    "ReverseEngineeringAtlas/1.0 "
    "(https://github.com/jammyfu/reverse-engineering-atlas; catalog collage)"
)

# Official covers already recorded in images.json and verified 2026-12-04 (Beijing).
COVERS = [
    {
        "id": "mario-kart-world",
        "url": "https://upload.wikimedia.org/wikipedia/en/6/65/Mario_Kart_World_Cover_Artwork.png",
        "source": "https://en.wikipedia.org/wiki/File:Mario_Kart_World_Cover_Artwork.png",
    },
    {
        "id": "donkey-kong-bananza",
        "url": "https://upload.wikimedia.org/wikipedia/en/0/01/Donkey_Kong_Bananza_updated_box_art.png",
        "source": "https://en.wikipedia.org/wiki/File:Donkey_Kong_Bananza_updated_box_art.png",
    },
    {
        "id": "pokemon-pokopia",
        "url": "https://upload.wikimedia.org/wikipedia/en/6/6a/Pok%C3%A9mon_Pokopia_box_art.png",
        "source": "https://en.wikipedia.org/wiki/File:Pok%C3%A9mon_Pokopia_box_art.png",
    },
    {
        "id": "oot-2026",
        "url": "https://upload.wikimedia.org/wikipedia/en/7/7a/OcarinaofTime2026.jpeg",
        "source": "https://en.wikipedia.org/wiki/File:OcarinaofTime2026.jpeg",
    },
    {
        "id": "star-fox-2026",
        "url": "https://upload.wikimedia.org/wikipedia/en/0/03/StarFox2026Cover.jpg",
        "source": "https://en.wikipedia.org/wiki/File:StarFox2026Cover.jpg",
    },
    {
        "id": "fortunes-weave",
        "url": "https://upload.wikimedia.org/wikipedia/en/a/af/Fire_Emblem_Fortune%27s_Weave_cover.jpg",
        "source": "https://en.wikipedia.org/wiki/File:Fire_Emblem_Fortune%27s_Weave_cover.jpg",
    },
    {
        "id": "kirby-switch2",
        "url": "https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000096829/0a06bf277f1eb585fcbb7ddeb4f70014fd1c860d326eb33c8accf4d4827ade72",
        "source": "https://www.nintendo.com/us/store/products/kirby-and-the-forgotten-land-nintendo-switch-2-edition-plus-star-crossed-world-switch-2/",
    },
]

BG = (13, 17, 23, 255)          # GitHub dark README
CARD = (22, 27, 34, 255)
BORDER = (48, 54, 61, 255)
INNER = 220, 310
PAD = 8
GAP = 18
MARGIN = 28
RADIUS = 10


def fetch(url: str) -> Image.Image:
    req = Request(url, headers={"User-Agent": UA, "Accept": "image/*,*/*"})
    with urlopen(req, timeout=30) as resp:
        data = resp.read()
    im = Image.open(BytesIO(data))
    im.load()
    return im.convert("RGBA")


def cover_fit(im: Image.Image, w: int, h: int) -> Image.Image:
    scale = max(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = max(0, (nw - w) // 2)
    top = max(0, (nh - h) // 2)
    return im.crop((left, top, left + w, top + h))


def rounded_card(photo: Image.Image) -> Image.Image:
    tw, th = INNER[0] + PAD * 2, INNER[1] + PAD * 2
    card = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), RADIUS, fill=255)
    body = Image.new("RGBA", (tw, th), CARD)
    body.paste(photo, (PAD, PAD))
    border = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        (0.5, 0.5, tw - 1.5, th - 1.5), RADIUS, outline=BORDER, width=2
    )
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(body, (0, 0), mask)
    out.alpha_composite(border)
    return out


def layout(cards: list[Image.Image]) -> Image.Image:
    cw, ch = cards[0].size
    row1, row2 = cards[:4], cards[4:]
    width = MARGIN * 2 + 4 * cw + 3 * GAP
    height = MARGIN * 2 + 2 * ch + GAP
    canvas = Image.new("RGBA", (width, height), BG)
    # faint vignette so covers sit on the dark README
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.rounded_rectangle(
        (MARGIN // 2, MARGIN // 2, width - MARGIN // 2, height - MARGIN // 2),
        18,
        fill=(1, 4, 9, 40),
    )
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))

    def paste_row(row, y):
        row_w = len(row) * cw + (len(row) - 1) * GAP
        x = (width - row_w) // 2
        for card in row:
            shadow = Image.new("RGBA", (cw + 12, ch + 12), (0, 0, 0, 0))
            ImageDraw.Draw(shadow).rounded_rectangle(
                (4, 6, cw + 8, ch + 10), RADIUS + 2, fill=(0, 0, 0, 90)
            )
            canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)), (x - 6, y - 4))
            canvas.alpha_composite(card, (x, y))
            x += cw + GAP

    paste_row(row1, MARGIN)
    paste_row(row2, MARGIN + ch + GAP)
    return canvas


def main() -> None:
    cards = []
    for item in COVERS:
        photo = cover_fit(fetch(item["url"]), *INNER)
        cards.append(rounded_card(photo))
        print("ok", item["id"], item["url"])
    collage = layout(cards).convert("RGB")
    OUT.parent.mkdir(exist_ok=True)
    collage.save(OUT, "WEBP", quality=88, method=6)
    print("wrote", OUT, OUT.stat().st_size, collage.size)


if __name__ == "__main__":
    main()
