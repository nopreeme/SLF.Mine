"""The rarity frames and badges of item tooltips, from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/rpg/art.py).
Copied so SLF.Mine needs no extra dependency; edit freely here.

A tooltip is drawn 12 px outside its text; the visible box starts 8 px inside the 32x32 picture, whose corners (13 px) the
game never stretches.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from .pixel_font import draw_pixel_text, pixel_text_width

SIZE, BOX, BORDER, BADGE_H = 32, 8, 13, 9
END = SIZE - 1 - BOX
SCALING = {"gui": {"scaling": {"type": "nine_slice", "width": SIZE, "height": SIZE, "border": BORDER}}}

# The top left corner, from the box's own corner (negative: outwards). o outer, i inner, h highlight.
ORNAMENTS = {
    "cross-stars": [(0, 0, "h"), (-1, 0, "h"), (-2, 0, "i"), (-3, 0, "o"), (0, -1, "h"), (0, -2, "i"), (0, -3, "o"), (1, 0, "i"), (0, 1, "i"),
                    (-1, -1, "o"), (1, 1, "o"), (-4, 0, "o"), (0, -4, "o")],
    "bevel-gems": [(x, y, "o" if abs(x) + abs(y) == 3 else "h" if x + y < 0 and abs(x) + abs(y) <= 1 else "i")
                   for x in range(-3, 4) for y in range(-3, 4) if abs(x) + abs(y) <= 3],
    "ornate-scroll": [(0, 0, "i"), (-1, -1, "h"), (-2, -2, "h"), (-3, -2, "h"), (-4, -2, "i"), (-4, -3, "i"), (-4, -4, "o"), (-3, -4, "o"),
                      (-2, -4, "i"), (-2, -3, "h"), (1, -1, "i"), (2, -1, "o"), (-1, 1, "i"), (-1, 2, "o"), (1, 1, "h"), (2, 2, "i")],
    "holo-nubs": [(x, y, "h") for x in (-1, 0, 1) for y in (-1, 0, 1)] + [(2, 0, "o"), (3, 0, "o"), (0, 2, "o"), (0, 3, "o"), (-2, -2, "o")],
}
CRESTS = {
    "chevron": ["X.....X", "XX...XX", ".XX.XX.", "..XXX..", "X..X..X", "XX...XX", ".XXXXX."],
    "diamond": ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."],
    "gem": [".XXXXX.", "XX.X.XX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X...", "......."],
    "star": ["...X...", "...X...", ".XXXXX.", "..XXX..", ".XX.XX.", ".X...X.", "......."],
    "crown": [".......", "X..X..X", "X.XXX.X", "XXXXXXX", "XXXXXXX", "XXXXXXX", "......."],
    "flame": ["...X...", "..XX...", "..XXX..", ".XXXX.X", ".XXXXXX", "XXXXXXX", ".XXXXX."],
}

ICONS = {
    "sword": (["......WW", ".....WLW", "....WLW.", "Y..WLW..", ".YWLW...", "..YW....", ".B.YY...", "B......."],
              {"W": "#C8CDDC", "L": "#FFFFFF", "Y": "#D7A03C", "B": "#784B28"}),
    "lightning": (["....YYY.", "...YYY..", "..YYY...", ".YYYYYY.", "...YYY..", "..YYY...", ".YY.....", "Y......."], {"Y": "#FFDC3C"}),
    "shield": (["SSSSSSSS", "SLLLLLLS", "SLLGGLLS", "SLGGGGLS", ".SLGGLS.", ".SLLLLS.", "..SLLS..", "...SS..."],
               {"S": "#506487", "L": "#AABEDC", "G": "#FFD250"}),
    "star": (["...YY...", "...YY...", "YYYYYYYY", ".YYYYYY.", "..YYYY..", ".YY..YY.", "YY....YY", "........"], {"Y": "#FFD746"}),
    "gem": (["..CCCC..", ".CLCCCC.", "CLCCCCCC", "CCCCCCCC", ".CCCCCC.", "..CCCC..", "...CC...", "........"], {"C": "#50DCE6", "L": "#DCFFFF"}),
    "heart": ([".RR..RR.", "RRRRRRRR", "RPRRRRRR", "RRRRRRRR", ".RRRRRR.", "..RRRR..", "...RR...", "........"], {"R": "#E63246", "P": "#FFAFB9"}),
    "drumstick": (["...MMM..", "..MLLMM.", ".MLMMMM.", ".MMMMMM.", ".MMMMM..", "..MMB...", ".WB.....", "WW......"], {"M": "#B4692D", "L": "#E6A55A", "B": "#D7CDB9", "W": "#FFFFFF"}),      # ours
    "anvil": (["........", "LLLLLLLL", "SSLLLLSS", "..SLLS..", "...SS...", "..SLLS..", ".SLLLLS.", ".SSSSSS."], {"S": "#6E7387", "L": "#C8CDDC"}),      # ours
}


def rgba(h: str, a: int = 255): return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a


def frame(t: dict) -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE)); d = ImageDraw.Draw(img); pal = {k[0]: rgba(t[k]) for k in ("outer", "inner", "highlight")}
    layers = "oi" if t["thickness"] <= 2 else "ohi"
    for i, c in enumerate(layers): d.rectangle((BOX + i, BOX + i, END - i, END - i), outline=pal[c])
    n = len(layers); d.line([(BOX + n, BOX + n), (END - n, BOX + n)], fill=rgba(t["highlight"], 70))      # light under the top edge
    for cx, cy, sx, sy in ((BOX, BOX, 1, 1), (END, BOX, -1, 1), (BOX, END, 1, -1), (END, END, -1, -1)):
        for x, y, k in ORNAMENTS[t["ornament"]]: img.putpixel((cx + x * sx, cy + y * sy), pal[k])
    return img


def background(t: dict) -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE)); ImageDraw.Draw(img).rectangle((BOX, BOX, END, END), fill=rgba(t["fill"], 238)); return img



def icon(name: str) -> Image.Image:
    rows, pal = ICONS[name]; img = Image.new("RGBA", (8, 8))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".": img.putpixel((x, y), rgba(pal[c]))
    return img


def badge(t: dict, text: str) -> Image.Image:
    text = text.upper(); img = Image.new("RGBA", (14 + pixel_text_width(text), BADGE_H)); w, hi = img.width, rgba(t["highlight"])
    ImageDraw.Draw(img).rectangle((0, 0, w - 1, BADGE_H - 1), fill=rgba(t["outer"]), outline=rgba(t["inner"]))
    for x in (0, w - 1):
        for y in (0, BADGE_H - 1): img.putpixel((x, y), (0, 0, 0, 0))
    for y, row in enumerate(CRESTS[t["crest"]]):
        for x, c in enumerate(row):
            if c == "X": img.putpixel((2 + x, 1 + y), hi)
    draw_pixel_text(img, text, 11, 2, hi)
    return img
