"""Status-effect cards: the tall card on the left of the screen when a harmful effect starts (Poison, Paralysis...).

Like the anime's: a dark panel in the effect's colour with warning stripes top and bottom, "STATUS EFFECT" over the
effect's name in big beveled letters, a rule, then what it does. Drawn at 4 texels per subtitle pixel so the small
print stays sharp. Original art.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from . import fanfare_art, fonts

WIDTH = 176                       # texels (shown at a quarter: 44 subtitle px)
PAD = 10


def _rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix(c: tuple, k: float, to=(255, 255, 255)) -> tuple:
    return tuple(int(c[i] + (to[i] - c[i]) * k) for i in range(3))


def palette(color: str) -> dict:
    """A metal palette from one colour: light at the top, the colour, then darker."""
    c = _rgb(color)
    dark = _mix(c, 0.45, (0, 0, 0))
    return {"stops": [_mix(c, 0.75), _mix(c, 0.3), c, dark], "hi": _mix(c, 0.9), "lo": _mix(c, 0.6, (0, 0, 0)),
            "outline": _mix(c, 0.85, (0, 0, 0)), "glow": c}


def small_text(text: str, color: tuple) -> Image.Image:
    """The outlined 5x7 pixel font (not thickened, which keeps small print readable), tinted."""
    w = fonts.text_width(text, "chunky")
    img = Image.new("RGBA", (max(1, w), 9), (0, 0, 0, 0))
    x = 0
    for ch in text:
        if ch != " ":
            g = fonts.glyph(ch, "chunky")
            tinted = Image.new("RGBA", g.size, (0, 0, 0, 0))
            px, gp = tinted.load(), g.load()
            for yy in range(g.height):
                for xx in range(g.width):
                    r, gg, b, a = gp[xx, yy]
                    if a:
                        k = r / 255
                        px[xx, yy] = (int(color[0] * k), int(color[1] * k), int(color[2] * k), a)
            img.alpha_composite(tinted, (x, 0))
        x += fonts.char_advance(ch, "chunky")
    return img


def _wrap_small(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fonts.text_width(trial, "chunky") <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _wrap(text: str, k: int, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fanfare_art.text_mask(trial, k).width <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def card(name: str, text: str, color: str) -> Image.Image:
    c = _rgb(color)
    pal = palette(color)
    inner = WIDTH - 2 * PAD
    head = fanfare_art._plain_text("STATUS EFFECT", 1, _mix(c, 0.55))
    name_lines = []
    for line in _wrap(name.upper(), 3, inner):
        img = fanfare_art.bevel(fanfare_art.text_mask(line, 3), pal)
        if img.width > inner:
            img = fanfare_art.bevel(fanfare_art.text_mask(line, 2), pal)
        name_lines.append(img)
    body = [small_text(line, (236, 236, 240)) for line in _wrap_small(text.upper(), inner)]
    stripe = 9
    h = stripe + 8 + head.height + 3 + sum(i.height + 1 for i in name_lines) + 6 + 2 + 6 + \
        sum(i.height + 2 for i in body) + 6 + stripe
    h += (-h) % 4                                                     # whole subtitle pixels
    img = Image.new("RGBA", (WIDTH, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    panel = _mix(c, 0.86, (8, 4, 10))
    d.rectangle([0, 0, WIDTH - 1, h - 1], fill=panel + (228,))
    # warning stripes, top and bottom, with a bright line on their inner side
    for y0 in (0, h - stripe):
        band = Image.new("RGBA", (WIDTH, stripe), _mix(c, 0.7, (0, 0, 0)) + (240,))
        bd = ImageDraw.Draw(band)
        for x in range(-stripe, WIDTH + stripe, 10):
            bd.polygon([(x, stripe), (x + 5, stripe), (x + 5 + stripe, 0), (x + stripe, 0)], fill=c + (235,))
        img.alpha_composite(band, (0, y0))
    d.line([(0, stripe), (WIDTH - 1, stripe)], fill=_mix(c, 0.5) + (255,))
    d.line([(0, h - stripe - 1), (WIDTH - 1, h - stripe - 1)], fill=_mix(c, 0.5) + (255,))
    d.rectangle([0, 0, WIDTH - 1, h - 1], outline=_mix(c, 0.35) + (255,))
    y = stripe + 8
    img.alpha_composite(head, ((WIDTH - head.width) // 2, y))
    y += head.height + 3
    for line in name_lines:
        img.alpha_composite(line, ((WIDTH - line.width) // 2, y))
        y += line.height + 1
    y += 6
    d.line([(PAD + 10, y), (WIDTH - PAD - 11, y)], fill=c + (220,))
    d.line([(PAD + 10, y + 1), (WIDTH - PAD - 11, y + 1)], fill=_mix(c, 0.6, (0, 0, 0)) + (220,))
    y += 2 + 6
    for line in body:
        img.alpha_composite(line, ((WIDTH - line.width) // 2, y))
        y += line.height + 2
    return img
