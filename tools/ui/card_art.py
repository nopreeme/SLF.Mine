"""Mob card frame: a neon outline with cut corners and a rule under the name (original art).

Used by the mob panels (gen_ui.py). The inside is see-through: in the world the game may draw this glyph after the
name or the bar, so it must never cover them; the text_display's own background (tinted per hostility tier) is the
card's fill.
"""
from __future__ import annotations

from PIL import Image, ImageDraw


def _rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix(c, k: float, to=(255, 255, 255)) -> tuple:
    return tuple(int(c[i] * (1 - k) + to[i] * k) for i in range(3))


def frame(width: int, height: int, color: str, rule_y: int, elite: bool = False) -> Image.Image:
    c = _rgb(color)
    bright, dim = _mix(c, 0.45), _mix(c, 0.35, (0, 0, 0))
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cut = 3
    w, h = width - 1, height - 1
    outline = [(cut, 0), (w - cut, 0), (w, cut), (w, h - cut), (w - cut, h), (cut, h), (0, h - cut), (0, cut), (cut, 0)]
    d.line(outline, fill=c + (255,), width=1)
    inner = [(cut + 1, 1), (w - cut - 1, 1), (w - 1, cut + 1), (w - 1, h - cut - 1), (w - cut - 1, h - 1),
             (cut + 1, h - 1), (1, h - cut - 1), (1, cut + 1), (cut + 1, 1)]
    if elite:                                   # elite: a doubled, solid edge (nothing inset over the text)
        d.line(inner, fill=c + (255,), width=1)
    else:
        d.line(inner, fill=c + (70,), width=1)                                   # soft inner glow
    # bright corner brackets (the anime card's corner caps)
    for (x, y, sx, sy) in ((0, cut, 1, -1), (w, cut, -1, -1), (0, h - cut, 1, 1), (w, h - cut, -1, 1)):
        d.line([(x, y), (x + sx * cut, y + sy * cut)], fill=bright + (255,), width=1)
        d.point((x, y + (-sy) * 2), fill=bright + (255,))
        if elite:                                                               # elite: longer, brighter brackets
            d.line([(x, y), (x, y + (-sy) * 5)], fill=bright + (255,), width=1)
    # the rule under the name, fading out towards its ends
    x0, x1 = 6, w - 6
    for x in range(x0, x1 + 1):
        k = min(1.0, min(x - x0, x1 - x) / 14)
        img.putpixel((x, rule_y), c + (int(60 + 170 * k),))
    return img
