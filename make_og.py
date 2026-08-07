#!/usr/bin/env python3
"""Generate assets/og.png — the 1200x630 social card. Run once; build.py copies it."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BG = (11, 11, 16)
CARD = (22, 22, 31)
TEXT = (230, 230, 239)
MUTED = (154, 154, 176)
A1 = (108, 92, 255)
A2 = (169, 112, 255)


def font(size: int, bold: bool = False):
    for name in (["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# accent gradient bar down the left edge
for y in range(H):
    t = y / H
    d.line(
        [(0, y), (14, y)],
        fill=tuple(int(A1[i] + (A2[i] - A1[i]) * t) for i in range(3)),
    )

# rounded gradient logo tile, composited through a mask so the corners stay clean
SIZE = 112
tile = Image.new("RGB", (SIZE, SIZE))
td = ImageDraw.Draw(tile)
for y in range(SIZE):
    t = y / SIZE
    td.line([(0, y), (SIZE, y)], fill=tuple(int(A1[i] + (A2[i] - A1[i]) * t) for i in range(3)))
mask = Image.new("L", (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=26, fill=255)
img.paste(tile, (70, 70), mask)
d.text((70 + SIZE // 2, 70 + SIZE // 2), "BW", font=font(46, True), fill=(255, 255, 255), anchor="mm")

d.text((70, 240), "Bugs Wiki", font=font(84, True), fill=TEXT)
d.text(
    (70, 352),
    "Known bugs and real fixes for AI coding tools —",
    font=font(36),
    fill=MUTED,
)
d.text(
    (70, 404),
    "Codex, Claude Code, Cursor, OpenCode.",
    font=font(36),
    fill=MUTED,
)

d.line([(70, 500), (1130, 500)], fill=(38, 38, 51), width=2)
d.text((70, 528), "bugswiki.com", font=font(34, True), fill=A2)
d.text(
    (1130, 532),
    "Community reference · not affiliated with any vendor",
    font=font(26),
    fill=(110, 110, 133),
    anchor="ra",
)

out = Path(__file__).parent / "assets" / "og.png"
img.save(out, "PNG", optimize=True)
print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
