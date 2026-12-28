"""The shop window's pictures, after the shop in the series: a tall dark panel between two bright blue edges, and for every
item a blue tile with a teal glow, its name over a green line, and a Buy button. Original art, drawn here pixel by pixel.

The window is text, so it is cut into bands that sit one under the other: a header, a row for each item, and a foot.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

WIDTH = 300
HEADER, ROW, FOOT = 36, 36, 12                     # heights; a line of text is 9 px
TILE = (12, 1, 46, 35)                             # the blue tile in a row (left, top, right, bottom)
TEXT_X, RIGHT = 54, 286                            # where a row's words start, and where they end
BUTTON = (46, 15)
TAB, TABS = (96, 16), 18                          # a shop with more than one window: the tabs under its title, and their band
EDGE, BRIGHT, DEEP = (84, 178, 240, 255), (200, 244, 255, 255), (24, 74, 160, 255)
GREEN, NAVY = (92, 214, 128, 255), (36, 58, 130, 255)
CUT = 7


def _mix(a, b, t: float) -> tuple:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _body(height: int, top: int = 0, bottom: int = 0) -> Image.Image:
    """A band of the panel with its two edges; top / bottom: how far its corners are cut."""
    im = Image.new("RGBA", (WIDTH, height)); px = im.load()
    cols = [BRIGHT, EDGE, EDGE, DEEP, (16, 40, 96, 250), (11, 24, 58, 246), (8, 16, 40, 243)]
    for y in range(height):
        cut = max(0, top - y, bottom - (height - 1 - y))
        for x in range(cut, WIDTH - cut):
            d = min(x, WIDTH - 1 - x) - cut
            px[x, y] = cols[d] if d < len(cols) else (6, 11, 27, 240)
    d = ImageDraw.Draw(im)
    for cut, y, step in ((top, 0, 1), (bottom, height - 1, -1)):
        if not cut: continue
        d.line([(cut, y), (WIDTH - 1 - cut, y)], fill=BRIGHT); d.line([(cut + 1, y + step), (WIDTH - 2 - cut, y + step)], fill=EDGE)
        d.line([(cut + 2, y + 2 * step), (WIDTH - 3 - cut, y + 2 * step)], fill=DEEP)
    return im


def header() -> Image.Image:
    """The shop's sign: a see-through blue band with a chevron at both ends, like the name of the shop in the series."""
    im = _body(HEADER, top=CUT); over = Image.new("RGBA", im.size); px = over.load(); mid = WIDTH / 2
    for y in range(4, 23):
        for x in range(8, WIDTH - 8):
            far = abs(x + .5 - mid) / (mid - 8); chevron = 62 + abs(y - 13) * .8 < abs(x + .5 - mid) < 74 + abs(y - 13) * .8
            px[x, y] = (62, 158, 214, round(150 * max(0, 1 - far ** 1.6)) + (45 if chevron else 0))
    im = Image.alpha_composite(im, over); d = ImageDraw.Draw(im)
    for y in (4, 22): d.line([(60, y), (WIDTH - 61, y)], fill=(130, 216, 255, 170))
    return im


def row() -> Image.Image:
    im = _body(ROW); px = im.load(); x0, y0, x1, y1 = TILE; mx, my = (x0 + x1 - 1) / 2 + 1, y1 - 1
    glow = [(120, 240, 214), (86, 214, 204), (54, 166, 192), (38, 118, 176), (30, 84, 154)]
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = _mix((20, 34, 84), (24, 58, 128), (y - y0) / (y1 - y0)); far = (((x - mx) / 13) ** 2 + ((y - my) / 12) ** 2) ** .5
            if far < 1.7: c = glow[min(4, int(far / .34))] if far < 1.36 else _mix(glow[4], c, .5)
            px[x, y] = tuple(c[:3]) + (255,)
    d = ImageDraw.Draw(im)
    for y, c in ((12, GREEN), (34, NAVY)):
        d.line([(TEXT_X - 2, y), (RIGHT, y)], fill=c)
    return im


def tabs(n: int, lit: int) -> Image.Image:
    """The band with n tabs in it; the one that is open is lit."""
    w = tab_w(n); im = _body(TABS); d = ImageDraw.Draw(im)
    for i in range(n):
        x = tab_x(n, i); on = i == lit; top, low, rim = ((34, 96, 160), (20, 52, 112), EDGE) if on else ((18, 28, 58), (12, 20, 44), (46, 74, 128, 255))
        for y in range(TAB[1]): d.line([(x, y), (x + w - 1, y)], fill=(*_mix(top, low, y / TAB[1]), 255))
        d.line([(x, 0), (x + w - 1, 0)], fill=BRIGHT if on else rim); d.line([(x, 0), (x, TAB[1] - 1)], fill=rim); d.line([(x + w - 1, 0), (x + w - 1, TAB[1] - 1)], fill=rim)
        if on: d.rectangle([x + 8, TAB[1] - 2, x + w - 9, TAB[1] - 1], fill=GREEN)
    if n: d.line([(TILE[0], TAB[1]), (WIDTH - 1 - TILE[0], TAB[1])], fill=NAVY)
    return im


def tab_w(n: int) -> int: return {3: 84, 4: 64}.get(n, TAB[0])                 # they all have to fit


def tab_x(n: int, i: int) -> int:
    w = tab_w(n); return (WIDTH - n * w - (n - 1) * 6) // 2 + i * (w + 6)


def foot() -> Image.Image:
    return _body(FOOT, bottom=CUT)


def button(lit: bool) -> Image.Image:
    """The Buy button, without its word. Unlit: they can't pay for it."""
    w, h = BUTTON; im = Image.new("RGBA", (w, h)); px = im.load()
    rim, top, low = ((150, 255, 190, 255), (40, 136, 92, 255), (22, 88, 70, 255)) if lit else ((74, 90, 112, 255), (30, 40, 56, 255), (22, 30, 44, 255))
    for y in range(h):
        cut = max(0, 2 - y, 2 - (h - 1 - y))
        for x in range(cut, w - cut):
            px[x, y] = rim if x in (cut, w - 1 - cut) or y in (0, h - 1) else _mix(top, low, y / h)
    return im
