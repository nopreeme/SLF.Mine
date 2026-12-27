"""The status window's pictures, after the status screen in the series: a see-through night-blue panel in a bright frame with cut
corners, a strip of page names down its left side, two columns of dark cells for the stats, and round gold arrows for spending
points. Original art, drawn here pixel by pixel. The window is text, so the panel is cut into bands that sit one under the other.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from .shop_art import _mix

WIDTH, STRIP = 256, 24                             # the whole panel, and the strip of page names in it
LEFT, RIGHT = 32, 247                              # where words start and end
HEAD, MONEY, ROW, ROWS, FOOT = 36, 36, 18, 5, 27   # heights of the bands; a line of text is 9 px
HEIGHT = HEAD + MONEY + ROW * ROWS + FOOT
COLUMNS = (30, 142)                                # left edge of each column of stats
LABEL, CELL = 50, 106                              # a stat's name cell ends here, and its number cell here (from the column)
BAR, SEGMENTS = 52, 30                             # where the EXP bar starts; each of its segments is 4 px wide
CUT = 6
FRAME, LIGHT, GLOW = (112, 204, 250, 255), (226, 250, 255, 255), (38, 112, 188, 255)
TABS = (("STATUS", 7, 45), ("SKILLS", 51, 87), ("CLASS", 93, 124), ("QUESTS", 130, 170))      # page name, top and bottom
EXP_Y = HEAD + 7


LETTERS = {"A": "0110100111111001", "C": "0111100010000111", "E": "1111111010001111", "I": "111010010111", "K": "1001111010101001", "L": "1000100010001111", "Q": "0110100110110111", "S": "0111110000111110",
           "T": "111010010010", "U": "1001100110010110"}


def _sideways(word: str, color) -> Image.Image:
    """The word in block letters, read from top to bottom. Letters are 4 high, drawn twice as tall as wide."""
    im = Image.new("RGBA", (200, 8)); x = 0
    for c in word:
        w = len(LETTERS[c]) // 4
        for i, bit in enumerate(LETTERS[c]):
            if bit == "1": im.paste(color, (x + i % w, i // w * 2, x + i % w + 1, i // w * 2 + 2))
        x += w + 2
    return im.crop(im.getbbox()).rotate(-90, expand=True)


def panel() -> Image.Image:
    im = Image.new("RGBA", (WIDTH, HEIGHT)); px = im.load()
    for y in range(HEIGHT):
        cut = max(0, CUT - y, CUT - (HEIGHT - 1 - y))
        for x in range(cut, WIDTH - cut):
            d = min(x - cut, WIDTH - 1 - cut - x, y, HEIGHT - 1 - y); c = _mix((14, 34, 66), (6, 15, 36), y / HEIGHT)
            if x < STRIP: c = _mix(c, (4, 10, 26), .55)
            c = _mix((44, 126, 206), c, min(1, (d + 1) / 7) ** .7) if d < 7 else c
            px[x, y] = (*c, 236)
    d = ImageDraw.Draw(im); w, h = WIDTH - 1, HEIGHT - 1
    ring = lambda i: [(CUT, i), (w - CUT, i), (w - i, CUT), (w - i, h - CUT), (w - CUT, h - i), (CUT, h - i), (i, h - CUT), (i, CUT), (CUT, i)]
    d.line(ring(1), fill=FRAME); d.line(ring(0), fill=FRAME)
    for a, b in (((CUT, 0), (0, CUT)), ((w - CUT, 0), (w, CUT)), ((w, h - CUT), (w - CUT, h)), ((CUT, h), (0, h - CUT))):          # the corners catch the light
        d.line([a, b], fill=LIGHT)
        sx, sy = (1 if a[0] < w / 2 else -1), (1 if min(a[1], b[1]) < h / 2 else -1); cx, cy = (CUT if sx > 0 else w - CUT), (0 if sy > 0 else h)
        d.line([(cx, cy), (cx + 7 * sx, cy)], fill=LIGHT); d.line([(0 if sx > 0 else w, CUT if sy > 0 else h - CUT), (0 if sx > 0 else w, (CUT if sy > 0 else h - CUT) + 7 * sy)], fill=LIGHT)
    d.line([(STRIP, 2), (STRIP, h - 2)], fill=GLOW); d.line([(STRIP + 1, 2), (STRIP + 1, h - 2)], fill=(20, 62, 120, 236))
    for i, (word, y0, y1) in enumerate(TABS):
        t = _sideways(word, (180, 232, 255, 255) if i == 0 else (78, 112, 150, 255)); im.alpha_composite(t, (9, (y0 + y1 - t.height) // 2))
        if i == 0: d.line([(6, y0), (6, y1)], fill=FRAME)
    d.rectangle([BAR - 2, EXP_Y - 2, BAR + SEGMENTS * 4, EXP_Y + 5], fill=(4, 12, 26, 255), outline=(62, 116, 150, 255))
    y = HEAD + 31; d.line([(104, y), (RIGHT, y)], fill=(190, 240, 250, 255)); d.line([(104, y + 1), (RIGHT, y + 1)], fill=GLOW)          # the line the money stands on
    top = HEAD + MONEY; mid = (COLUMNS[0] + CELL + COLUMNS[1]) // 2 + 1
    for r in range(ROWS):
        for c0 in COLUMNS:
            for a, b in ((0, LABEL), (LABEL + 2, CELL)): d.rectangle([c0 + a, top + r * ROW + 1, c0 + b, top + r * ROW + ROW - 2], fill=(4, 10, 24, 236) if a else (5, 14, 32, 236))
    d.line([(mid, top - 1), (mid, top + ROWS * ROW)], fill=(58, 140, 206, 255))
    return im


def bands() -> list[Image.Image]:
    im, y, out = panel(), 0, []
    for h in (HEAD, MONEY, *[ROW] * ROWS, FOOT): out.append(im.crop((0, y, WIDTH, y + h))); y += h
    return out


def arrow(up: int) -> Image.Image:
    """A round gold button, 11 x 11: 1 up, 2 up twice, -1 down."""
    im = Image.new("RGBA", (11, 11)); px = im.load()
    for y in range(11):
        for x in range(11):
            r = ((x - 5) ** 2 + (y - 5) ** 2) ** .5
            if r < 5.6: px[x, y] = (244, 186, 74, 255) if r > 4.4 else (*_mix((92, 60, 20), (44, 28, 14), y / 10), 255)
    def tip(y0):
        for i in range(3):
            for x in range(5 - i, 6 + i): px[x, y0 + i] = (255, 226, 140, 255) if i < 2 else (250, 196, 84, 255)
    if up == 2: tip(2); tip(6)
    else: tip(4)
    return im.transpose(Image.FLIP_TOP_BOTTOM) if up < 0 else im


def segment(full: bool) -> Image.Image:
    return Image.new("RGBA", (3, 4), (150, 236, 168, 255) if full else (24, 44, 62, 255))


def purse() -> Image.Image:
    """A small bag of money."""
    rows = ("...##.##..", "....###...", "...#####..", "..#######.", ".####.####", ".###...###", ".####.####", ".#########", "..#######.")
    im = Image.new("RGBA", (10, 9))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "#": im.putpixel((x, y), (176, 230, 250, 255) if x + y < 11 else (118, 186, 222, 255))
    return im


def button(rim, top, low) -> Image.Image:
    w, h = 46, 15; im = Image.new("RGBA", (w, h)); px = im.load()
    for y in range(h):
        cut = max(0, 2 - y, 2 - (h - 1 - y))
        for x in range(cut, w - cut): px[x, y] = (*rim, 255) if x in (cut, w - 1 - cut) or y in (0, h - 1) else (*_mix(top, low, y / h), 255)
    return im


def confirm() -> Image.Image: return button((255, 214, 110), (150, 100, 30), (92, 56, 20))
def reset() -> Image.Image: return button((92, 128, 168), (30, 46, 74), (18, 30, 52))


if __name__ == "__main__":                                       # python -m ui.status_panel out.png, from tools/
    import sys; im = Image.new("RGBA", (WIDTH + 80, HEIGHT + 10), (88, 120, 84, 255)); im.alpha_composite(panel(), (4, 4))
    for i, a in enumerate((arrow(1), arrow(2), arrow(-1), purse(), confirm(), reset())): im.alpha_composite(a, (WIDTH + 12, 6 + i * 20))
    im.resize((im.width * 4, im.height * 4), 0).save(sys.argv[1])
