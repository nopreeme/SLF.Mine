"""Art for the HP and STM bars that replace the hearts and the food icons (SLF.Mine, not part of MCGUI Maker).

A bar is drawn from glyphs: a background (the frame and the empty track), then fill pieces 1, 2, 4 ... 64 px wide,
put together to make any fill length (like the space shifts), then the text on top.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

PIECES = (1, 2, 4, 8, 16, 32, 64)      # fill piece widths; any length up to 127 is a sum of some of them
PIECE_CELL = 64                         # cell width in a fill sheet (one cell per piece)
BAR_HEIGHT = 9                          # same height as a row of hearts
FILL_HEIGHT = 7                         # the track inside the 1 px frame


def _rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix(c, k: float, to=(255, 255, 255)) -> tuple:
    return tuple(int(c[i] * (1 - k) + to[i] * k) for i in range(3))


def background(width: int, color: str, edge: str = "#5ADCFF", height: int = BAR_HEIGHT,
               track: bool = True) -> Image.Image:
    """Holo frame: glowing edge (tinted toward the bar's color), dark glass track, faint quarter marks.

    track=False leaves the inside see-through (for text in the world, where the game may draw the frame after the
    fill: a dark track would then cover it; the text_display's own background shows through instead).
    """
    c, e = _rgb(color), _rgb(edge)
    BAR_HEIGHT = height  # noqa: N806 (the drawing below is written for the default name)
    img = Image.new("RGBA", (width, BAR_HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rim = _mix(e, 0.45, c)
    d.rectangle((0, 0, width - 1, BAR_HEIGHT - 1), fill=rim + (235,))
    d.rectangle((1, 1, width - 2, BAR_HEIGHT - 2), fill=(6, 14, 28, 225) if track else (0, 0, 0, 0))
    inner = width - 2
    for q in (1, 2, 3) if track else ():                 # quarter marks in the empty track
        x = 1 + round(inner * q / 4)
        d.line([(x, 2), (x, BAR_HEIGHT - 3)], fill=(40, 70, 105, 200))
    px = img.load()
    for x, y in ((0, 0), (width - 1, 0), (0, BAR_HEIGHT - 1), (width - 1, BAR_HEIGHT - 1)):
        px[x, y] = (0, 0, 0, 0)                           # cut corners
    for x, y in ((1, 0), (0, 1), (width - 2, 0), (width - 1, 1)):
        px[x, y] = (230, 250, 255, 255)                   # bright corner caps (Holo nubs)
    return img


def fill_sheet(color: str, height: int = FILL_HEIGHT) -> Image.Image:
    """One row of fill pieces (1, 2, 4 ... 64 px), each in its own 64 px cell, shaded top to bottom."""
    c = _rgb(color)
    rows = (_mix(c, 0.5), _mix(c, 0.22), c, c, c, _mix(c, 0.2, (0, 0, 0)), _mix(c, 0.42, (0, 0, 0)))
    if height != len(rows):                       # shorter bars keep the light top and the dark bottom
        rows = (rows[0],) + (c,) * max(0, height - 2) + (rows[-1],) if height > 1 else (c,)
    img = Image.new("RGBA", (PIECE_CELL * len(PIECES), height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, w in enumerate(PIECES):
        x0 = i * PIECE_CELL
        for y, rc in enumerate(rows):
            d.line([(x0, y), (x0 + w - 1, y)], fill=rc + (255,))
    return img


def tick() -> Image.Image:
    """A thin mark on the STM bar: below it you can no longer sprint."""
    img = Image.new("RGBA", (1, FILL_HEIGHT), (255, 255, 255, 150))
    return img
