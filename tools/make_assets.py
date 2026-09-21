#!/usr/bin/env python3
"""Generate every brand asset for the Fullers Renovations & Contracting site.

Everything is derived from the two source images the owner supplied
(brand-source/) plus the Archivo typeface, so the whole asset set is
reproducible:

    python3 tools/make_assets.py

Requires: Pillow, numpy, opencv-python-headless, fonttools, cairosvg.
Only needed when regenerating art. The generated files are committed, so a
normal build (tools/build.py) does not need any of it.
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "brand-source")
IMG = os.path.join(ROOT, "site", "assets", "img")
SITE = os.path.join(ROOT, "site")

BLUE = "#0263B0"
BLUE_DEEP = "#024E8C"
GRAY_D = "#6E6F71"
GRAY_L = "#A8A9AE"
INK = "#111111"
NAVY = "#0E1A2B"


# --------------------------------------------------------------------------
# 1. Vector trace of the house mark
# --------------------------------------------------------------------------
def trace_mark() -> str:
    import cv2
    import numpy as np
    from PIL import Image

    scale = 3
    im = Image.open(os.path.join(SRC, "logo-mark-original.jpg")).convert("RGB")
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    arr = np.array(im).astype(int)

    palette = {
        "blue": (2, 99, 176),
        "black": (17, 17, 17),
        "dgray": (110, 111, 113),
        "lgray": (168, 169, 174),
        "white": (255, 255, 255),
    }
    names = list(palette)
    pal = np.array([palette[n] for n in names])
    idx = ((arr[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(axis=3).argmin(axis=2)

    ink = idx != names.index("white")
    ys, xs = np.nonzero(ink)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()

    hexes = {"blue": BLUE, "black": INK, "dgray": GRAY_D, "lgray": GRAY_L}
    classes = {"blue": "m-blue", "black": "m-dark", "dgray": "m-gray", "lgray": "m-gray-light"}

    paths = []
    for name in ("lgray", "dgray", "blue", "black"):  # back to front
        mask = (idx == names.index(name)).astype(np.uint8) * 255
        kernel = np.ones((7, 7), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        parts = []
        for contour in contours:
            if cv2.contourArea(contour) < 1500:
                continue
            pts = cv2.approxPolyDP(contour, 3.5, True).reshape(-1, 2)
            if len(pts) < 3:
                continue
            parts.append(
                "M" + " L".join(f"{(p[0]-x0)/scale:.1f},{(p[1]-y0)/scale:.1f}" for p in pts) + "Z"
            )
        if parts:
            paths.append((classes[name], hexes[name], " ".join(parts)))

    width, height = (x1 - x0) / scale, (y1 - y0) / scale
    body = "\n".join(
        f'  <path class="{cls}" fill="{color}" d="{d}"/>' for cls, color, d in paths
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.1f} {height:.1f}" '
        f'fill="none">\n{body}\n</svg>\n'
    )


# --------------------------------------------------------------------------
# 2. Text outlines, so the lockup needs no webfont
# --------------------------------------------------------------------------
def text_path(text: str, font_file: str, size: float, tracking: float = 0.0):
    """Return (svg path data, advance width) for `text` set at `size` px."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.misc.transform import Transform
    from fontTools.ttLib import TTFont

    font = TTFont(os.path.join(SRC, font_file))
    upem = font["head"].unitsPerEm
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]

    k = size / upem
    pen = SVGPathPen(glyph_set)
    x = 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            x += size * 0.5
            continue
        tpen = TransformPen(pen, Transform(k, 0, 0, -k, x, 0))
        glyph_set[name].draw(tpen)
        x += hmtx[name][0] * k + tracking
    if text:
        x -= tracking
    return pen.getCommands(), x


def build_lockup(mark_svg: str, *, dark_text: str = INK, sub_text: str = GRAY_D) -> str:
    """Horizontal lockup: house mark on the left, wordmark on the right."""
    import re

    inner = "\n".join(
        line for line in mark_svg.splitlines() if line.strip().startswith("<path")
    )
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', mark_svg)
    mw, mh = float(vb.group(1)), float(vb.group(2))

    mark_h = 74.0
    s = mark_h / mh
    mark_w = mw * s

    word_size = 56.0
    word_d, word_w = text_path("FULLERS", "Archivo-Black.ttf", word_size, tracking=-1.2)
    tag_size = 14.6
    tag_d, tag_w = text_path(
        "RENOVATIONS & CONTRACTING", "Archivo-Bold.ttf", tag_size, tracking=2.35
    )

    gap = 18.0
    text_w = max(word_w, tag_w)
    total_w = mark_w + gap + text_w
    total_h = mark_h

    word_baseline = 44.0
    tag_baseline = 70.0
    tx = mark_w + gap

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w:.1f} {total_h:.1f}" fill="none">
  <g transform="scale({s:.4f})">
{inner}
  </g>
  <g transform="translate({tx:.1f} 0)">
    <path class="lockup-word" fill="{dark_text}" transform="translate(0 {word_baseline})" d="{word_d}"/>
    <path class="lockup-tag" fill="{sub_text}" transform="translate(1.5 {tag_baseline})" d="{tag_d}"/>
  </g>
</svg>
"""


# --------------------------------------------------------------------------
# 3. Favicons / app icons / social card
# --------------------------------------------------------------------------
def favicon_svg(mark_svg: str) -> str:
    """Square, padded version of the mark for tiny sizes."""
    import re

    inner = "\n".join(
        line for line in mark_svg.splitlines() if line.strip().startswith("<path")
    )
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', mark_svg)
    mw, mh = float(vb.group(1)), float(vb.group(2))
    box, pad = 512.0, 56.0
    s = min((box - pad * 2) / mw, (box - pad * 2) / mh)
    tx = (box - mw * s) / 2
    ty = (box - mh * s) / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box:.0f} {box:.0f}">
  <rect width="{box:.0f}" height="{box:.0f}" rx="96" fill="#FFFFFF"/>
  <g transform="translate({tx:.1f} {ty:.1f}) scale({s:.4f})">
{inner}
  </g>
</svg>
"""


def rasterize(svg_text: str, out_png: str, size: int, background=None) -> None:
    import cairosvg

    cairosvg.svg2png(
        bytestring=svg_text.encode(),
        write_to=out_png,
        output_width=size,
        output_height=size,
        background_color=background,
    )


def build_og_image(mark_svg: str, out_path: str) -> None:
    """1200x630 social card."""
    import cairosvg
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1200, 630
    card = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(card)

    # Diagonal brand wash in the corner, echoing the roof slashes in the logo.
    for i, (color, off) in enumerate(
        [(BLUE_DEEP, 0), (BLUE, 150), (GRAY_D, 300)]
    ):
        draw.polygon(
            [(W - 520 + off, H), (W + 260 + off, H), (W + 260 + off, 0), (W - 180 + off, 0)],
            fill=color,
        )

    draw.rectangle([(0, H - 14), (W, H)], fill=BLUE)

    mark_px = 190
    mark_png = cairosvg.svg2png(
        bytestring=mark_svg.replace(f'fill="{INK}"', 'fill="#FFFFFF"').encode(),
        output_height=mark_px,
    )
    import io

    mark = Image.open(io.BytesIO(mark_png)).convert("RGBA")
    card.paste(mark, (88, 78), mark)

    black = ImageFont.truetype(os.path.join(SRC, "Archivo-Black.ttf"), 92)
    bold = ImageFont.truetype(os.path.join(SRC, "Archivo-Bold.ttf"), 27)
    reg = ImageFont.truetype(os.path.join(SRC, "Archivo-Regular.ttf"), 31)

    draw.text((84, 316), "FULLERS", font=black, fill="#FFFFFF")

    def tracked(xy, text, font, fill, tracking):
        x, y = xy
        for ch in text:
            draw.text((x, y), ch, font=font, fill=fill)
            x += draw.textlength(ch, font=font) + tracking

    tracked((88, 424), "RENOVATIONS & CONTRACTING", bold, "#9FC4E4", 4.2)
    draw.text((88, 492), "Kitchens · Baths · Tile · Decks · Patios", font=reg, fill="#D7DEE7")
    draw.text(
        (88, 538),
        "Pittsburgh, PA  ·  (352) 587-1376",
        font=reg,
        fill="#FFFFFF",
    )

    card.save(out_path, "JPEG", quality=88, optimize=True)


# --------------------------------------------------------------------------
def main() -> int:
    os.makedirs(IMG, exist_ok=True)
    mark = trace_mark()

    write(os.path.join(IMG, "logo-mark.svg"), mark)
    write(
        os.path.join(IMG, "logo-mark-light.svg"),
        mark.replace(f'fill="{INK}"', 'fill="#FFFFFF"').replace(
            f'fill="{GRAY_D}"', 'fill="#B9C2CC"'
        ),
    )
    write(os.path.join(IMG, "logo-lockup.svg"), build_lockup(mark))
    write(
        os.path.join(IMG, "logo-lockup-light.svg"),
        build_lockup(mark, dark_text="#FFFFFF", sub_text="#9FC4E4")
        .replace(f'fill="{INK}"', 'fill="#FFFFFF"')
        .replace(f'fill="{GRAY_D}"', 'fill="#B9C2CC"'),
    )

    fav = favicon_svg(mark)
    write(os.path.join(SITE, "favicon.svg"), fav)
    rasterize(fav, os.path.join(IMG, "icon-192.png"), 192)
    rasterize(fav, os.path.join(IMG, "icon-512.png"), 512)
    rasterize(fav, os.path.join(IMG, "apple-touch-icon.png"), 180, background="#FFFFFF")

    from PIL import Image

    tmp = os.path.join(IMG, "_fav.png")
    rasterize(fav, tmp, 256, background="#FFFFFF")
    Image.open(tmp).save(
        os.path.join(SITE, "favicon.ico"),
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
    )
    os.remove(tmp)

    build_og_image(mark, os.path.join(IMG, "og-image.jpg"))
    print("brand assets regenerated")
    return 0


def write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("  wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    sys.exit(main())
