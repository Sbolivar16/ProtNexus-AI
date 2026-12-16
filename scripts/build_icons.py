"""Shared high-resolution icon builder for ProtNexus AI (PNG + Windows ICO)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT / "assets"


def _draw_node(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: tuple, ring: tuple) -> None:
    # Subtle soft drop shadow / halo
    draw.ellipse([cx - r - 12, cy - r - 10, cx + r + 12, cy + r + 14], fill=(15, 23, 42, 22))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=ring, width=9)


def _draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, color: tuple) -> None:
    pts = []
    for i in range(8):
        ang = math.radians(i * 45)
        rad = size if i % 2 == 0 else size * 0.34
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


def build_icon_png(out_png: Path) -> Path:
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Crisp light-editorial macOS/cross-platform squircle (white-to-ice-blue gradient)
    pad = 44
    radius = 220
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg)
    for y in range(pad, size - pad):
        t = (y - pad) / (size - 2 * pad)
        r = int(252 - t * 20)
        g = int(253 - t * 11)
        b = int(255 - t * 1)
        bg_draw.line([(pad, y), (size - pad, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)

    # Subtle outer border
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        outline=(191, 219, 254, 255),
        width=10,
    )

    cx, cy = size // 2, size // 2 - 58

    # Soft editorial concentric orbital rings
    for r_ring, alpha in [(312, 95), (226, 130)]:
        draw.ellipse(
            [cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring],
            outline=(147, 197, 253, alpha),
            width=5,
        )

    # Satellite nodes (cobalt, teal, violet, coral, amber, sky)
    satellites = [
        (cx - 215, cy - 125, 48, (37, 99, 235, 255)),   # Cobalt
        (cx + 215, cy - 125, 48, (13, 148, 136, 255)),  # Teal
        (cx - 225, cy + 108, 44, (124, 58, 237, 255)),  # Violet
        (cx + 225, cy + 108, 46, (225, 29, 72, 255)),   # Coral Rose
        (cx, cy - 235, 40, (217, 119, 6, 255)),         # Amber
        (cx, cy + 205, 40, (2, 132, 199, 255)),         # Sky
    ]

    # Perimeter community links
    links = [(0, 4), (1, 4), (0, 2), (1, 3), (2, 5), (3, 5)]
    for i, j in links:
        draw.line(
            [(satellites[i][0], satellites[i][1]), (satellites[j][0], satellites[j][1])],
            fill=(148, 163, 184, 155),
            width=11,
        )

    # Central hub spokes
    for sx, sy, _, _ in satellites:
        draw.line([(cx, cy), (sx, sy)], fill=(37, 99, 235, 190), width=15)

    for sx, sy, sr, col in satellites:
        _draw_node(draw, sx, sy, sr, col, (255, 255, 255, 255))

    # Central Nexus Hub (Cobalt-to-Teal badge + AI sparkle)
    _draw_node(draw, cx, cy, 92, (37, 99, 235, 255), (255, 255, 255, 255))
    draw.ellipse([cx - 102, cy - 102, cx + 102, cy + 102], outline=(13, 148, 136, 220), width=7)
    _draw_sparkle(draw, cx, cy, 48, (255, 255, 255, 255))
    _draw_sparkle(draw, cx + 128, cy - 196, 24, (245, 158, 11, 255))

    # Editorial Typography at bottom
    font_paths = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    font_main = ImageFont.load_default()
    font_sub = ImageFont.load_default()
    for fp in font_paths:
        if Path(fp).exists():
            font_main = ImageFont.truetype(fp, 78)
            font_sub = ImageFont.truetype(fp, 34)
            break

    label = "ProtNexus"
    bbox = draw.textbbox((0, 0), label, font=font_main)
    tw = bbox[2] - bbox[0]
    draw.text(((size - tw) / 2, size - 216), label, font=font_main, fill=(15, 23, 42, 255))

    sub = "AI · PROTEIN NETWORK STUDIO"
    sbbox = draw.textbbox((0, 0), sub, font=font_sub)
    stw = sbbox[2] - sbbox[0]
    draw.text(((size - stw) / 2, size - 122), sub, font=font_sub, fill=(13, 148, 136, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def build_ico(src_png: Path, out_ico: Path) -> Path:
    img = Image.open(src_png).convert("RGBA")
    img.save(out_ico, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    return out_ico


if __name__ == "__main__":
    png = build_icon_png(ASSETS_DIR / "icon_1024.png")
    ico = build_ico(png, ASSETS_DIR / "ProtNexusAI.ico")
    print(f"Built icons: {png} and {ico}")
