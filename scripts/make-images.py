#!/usr/bin/env python3
"""Draws the site's two raster images from public/favicon.svg's dot-matrix mark, so they can be remade:

  python3 scripts/make-images.py        (needs Pillow: pip install pillow; uses macOS system fonts)

Writes public/og.png (the 1200x630 card link previews show) and public/apple-touch-icon.png (180x180, which iOS
uses for Add to Home Screen and which cannot be an SVG).
"""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent.parent
svg = (root / 'public/favicon.svg').read_text()
circles = [(float(x), float(y), float(r), c) for x, y, r, c in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" fill="(#[0-9a-fA-F]{6})"', svg)]
BG, ACCENT, TEXT, MUTED = '#1e2130', '#34d399', '#f1f5f9', '#94a3b8'
SS = 4  # draw four times larger, then shrink, for smooth edges

# The mark's dots span x 58..438 and y 136..326 of the 512 favicon.
MARK = (58 - 19, 136 - 19, 438 + 19, 326 + 19)


def mark(width):
    """The dot-matrix mark alone, transparent background, `width` pixels wide."""
    scale = width / (MARK[2] - MARK[0])
    height = round((MARK[3] - MARK[1]) * scale)
    img = Image.new('RGBA', (width * SS, height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x, y, r, c in circles:
        cx, cy, rr = (x - MARK[0]) * scale * SS, (y - MARK[1]) * scale * SS, r * scale * SS
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c)
    return img.resize((width, height), Image.LANCZOS)


def font(size, bold=False):
    for path, index in (('/System/Library/Fonts/HelveticaNeue.ttc', 1 if bold else 0), ('/System/Library/Fonts/Helvetica.ttc', 1 if bold else 0), ('/System/Library/Fonts/Supplemental/Arial Bold.ttf' if bold else '/System/Library/Fonts/Supplemental/Arial.ttf', 0)):
        try:
            return ImageFont.truetype(path, size, index=index)
        except OSError:
            continue
    raise SystemExit('No usable system font found.')


def og():
    img = Image.new('RGB', (1200, 630), BG)
    m = mark(300)
    img.paste(m, (90, 78), m)
    d = ImageDraw.Draw(img)
    d.text((90, 258), 'Encrypted backups.', font=font(88, True), fill=TEXT)
    d.text((90, 358), 'Synced everywhere.', font=font(88, True), fill=ACCENT)
    d.text((90, 492), 'A restic wrapper with multi-remote sync, SOPS + age secrets,', font=font(30), fill=MUTED)
    d.text((90, 534), 'and a macOS menu bar app that shows backup health.', font=font(30), fill=MUTED)
    d.text((1110, 578), 'vivo·keep', font=font(30, True), fill=TEXT, anchor='ra')
    img.save(root / 'public/og.png', optimize=True)


def touch_icon():
    # Full bleed: iOS rounds the corners itself.
    img = Image.new('RGB', (180, 180), BG)
    m = mark(150)
    img.paste(m, (15, (180 - m.height) // 2), m)
    img.save(root / 'public/apple-touch-icon.png', optimize=True)


og()
touch_icon()
print('wrote public/og.png and public/apple-touch-icon.png')
