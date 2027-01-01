"""The Skills window's pictures, after the SKILL tab in the series: the same chamfered night-blue Holo frame and left
vertical tab strip as tools/ui/status_panel.py, with SKILLS lit by a warm gold bar and full-width alternating dark
rows (plus olive-gold highlight rows for Synthesized skills and Standby evolutions). Original art, drawn pixel by pixel.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from .shop_art import _mix
from . import status_panel as sp

WIDTH, STRIP = sp.WIDTH, sp.STRIP
LEFT, RIGHT = sp.LEFT, sp.RIGHT
HEAD, ROW, ROWS, FOOT = 36, 18, 8, 27
HEIGHT = HEAD + ROW * ROWS + FOOT
CUT = sp.CUT
FRAME, LIGHT, GLOW = sp.FRAME, sp.LIGHT, sp.GLOW
GOLD_BAR = (245, 220, 96, 255)
MINT_LINE = (112, 236, 210, 255)
TABS = sp.TABS

ROW_STYLES = {
    "dark":   ((5, 13, 29, 236), None),
    "alt":    ((10, 24, 48, 236), None),
    "gold":   ((56, 52, 24, 236), (245, 220, 96, 255)),
    "scroll": ((10, 36, 44, 236), (118, 244, 168, 255)),
}


def _base_panel() -> Image.Image:
    """Full 256 x HEIGHT Holo frame with SKILLS active in the left tab strip (no row fills yet)."""
    im = Image.new("RGBA", (WIDTH, HEIGHT))
    px = im.load()
    for y in range(HEIGHT):
        cut = max(0, CUT - y, CUT - (HEIGHT - 1 - y))
        for x in range(cut, WIDTH - cut):
            d = min(x - cut, WIDTH - 1 - cut - x, y, HEIGHT - 1 - y)
            c = _mix((14, 34, 66), (6, 15, 36), y / HEIGHT)
            if x < STRIP:
                c = _mix(c, (4, 10, 26), .55)
            c = _mix((44, 126, 206), c, min(1, (d + 1) / 7) ** .7) if d < 7 else c
            px[x, y] = (*c, 236)
    d = ImageDraw.Draw(im)
    w, h = WIDTH - 1, HEIGHT - 1
    ring = lambda i: [(CUT, i), (w - CUT, i), (w - i, CUT), (w - i, h - CUT), (w - CUT, h - i), (CUT, h - i), (i, h - CUT), (i, CUT), (CUT, i)]
    d.line(ring(1), fill=FRAME)
    d.line(ring(0), fill=FRAME)
    for a, b in (((CUT, 0), (0, CUT)), ((w - CUT, 0), (w, CUT)), ((w, h - CUT), (w - CUT, h)), ((CUT, h), (0, h - CUT))):
        d.line([a, b], fill=LIGHT)
        sx = 1 if a[0] < w / 2 else -1
        sy = 1 if min(a[1], b[1]) < h / 2 else -1
        cx = CUT if sx > 0 else w - CUT
        cy = 0 if sy > 0 else h
        d.line([(cx, cy), (cx + 7 * sx, cy)], fill=LIGHT)
        d.line([(0 if sx > 0 else w, CUT if sy > 0 else h - CUT),
                (0 if sx > 0 else w, (CUT if sy > 0 else h - CUT) + 7 * sy)], fill=LIGHT)
    # Left tab strip divider
    d.line([(STRIP, 2), (STRIP, h - 2)], fill=GLOW)
    d.line([(STRIP + 1, 2), (STRIP + 1, h - 2)], fill=(20, 62, 120, 236))
    # Vertical tab labels: index 1 (SKILLS) is active with the anime's warm gold accent bar
    for i, (word, y0, y1) in enumerate(TABS):
        active = (i == 1)
        t = sp._sideways(word, (186, 238, 255, 255) if active else (78, 112, 150, 255))
        im.alpha_composite(t, (9, (y0 + y1 - t.height) // 2))
        if active:
            d.line([(5, y0), (5, y1)], fill=GOLD_BAR)
            d.line([(6, y0), (6, y1)], fill=GOLD_BAR)
    # Header cyan-mint divider rule (like the anime's sleek horizontal separator)
    y_div = HEAD - 4
    d.line([(LEFT - 2, y_div), (RIGHT + 2, y_div)], fill=MINT_LINE)
    d.line([(LEFT - 2, y_div + 1), (RIGHT + 2, y_div + 1)], fill=GLOW)
    return im


def _paint_row(tile: Image.Image, style: str) -> Image.Image:
    im = tile.copy()
    fill, accent = ROW_STYLES[style]
    d = ImageDraw.Draw(im)
    d.rectangle([STRIP + 4, 1, WIDTH - 6, ROW - 2], fill=fill)
    if accent:
        d.rectangle([STRIP + 4, 1, STRIP + 5, ROW - 2], fill=accent)
    return im


def head() -> Image.Image:
    return _base_panel().crop((0, 0, WIDTH, HEAD))


def foot() -> Image.Image:
    return _base_panel().crop((0, HEIGHT - FOOT, WIDTH, HEIGHT))


def row(idx: int, style: str) -> Image.Image:
    """256 x 18 band for row idx (0..ROWS-1) with exact left tab-strip alignment, or idx=-1 for overflow rows."""
    base = _base_panel()
    if 0 <= idx < ROWS:
        y0 = HEAD + idx * ROW
        tile = base.crop((0, y0, WIDTH, y0 + ROW))
    else:
        # Clean continuation slice below all tab labels (rows 8+)
        y0 = HEAD + (ROWS - 1) * ROW
        tile = base.crop((0, y0, WIDTH, y0 + ROW))
        # Wipe any stray tab pixels in the strip for overflow rows
        d = ImageDraw.Draw(tile)
        d.rectangle([2, 0, STRIP - 1, ROW - 1], fill=(5, 13, 29, 236))
    return _paint_row(tile, style)


def pill(width: int, fill: tuple[int, int, int, int], edge: tuple[int, int, int, int]) -> Image.Image:
    """A crisp anime-style rectangular badge (like the yellow NEW pill in the SKILL tab)."""
    h = 10
    im = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width - 1, h - 1], fill=fill, outline=edge)
    return im
