"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/hud/art.py).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

from dataclasses import dataclass

from . import vanilla as config
from . import fonts


def hex_rgba(h: str, a: int = 255) -> tuple:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


@dataclass
class PillStyle:
    """How pills look (the fields MCGUI Maker's PillStyle carries)."""
    pill_shape: str = "angled"
    pill_border: str = "glow"
    pill_fill_mode: str = "gradient"
    pill_fill: str = "#0C1A30"
    pill_outline: str = "#5ADCFF"
    pill_opacity: int = 82

# Text glyphs live in fonts.py (several styles); these wrappers keep the old API.
def glyph(ch: str, font: str = fonts.DEFAULT_FONT) -> Image.Image:
    return fonts.glyph(ch, font)


def char_advance(ch: str, font: str = fonts.DEFAULT_FONT) -> int:
    return fonts.char_advance(ch, font)


def text_width(text: str, font: str = fonts.DEFAULT_FONT) -> int:
    return fonts.text_width(text, font)


# ---------------------------------------------------------------------------
# Pills
# ---------------------------------------------------------------------------
# Extra room a shape or decoration needs (layout adds it to the pill width):
SHAPE_PAD = {"hex": 3, "ribbon": 3, "capsule": 1}          # inner padding at both ends
DECO_INSET = {"side wings": 4}                              # pill body inset at both ends (wings go there)
DECO_PAD = {"star badge": (0, 3), "accent stripe": (2, 0)}  # extra inner padding (left, right)


def pill_insets(hud: PillStyle, deco: str) -> tuple[int, int, int]:
    """(body inset, extra left padding, extra right padding) for a pill."""
    sp = SHAPE_PAD.get(hud.pill_shape, 0)
    dl, dr = DECO_PAD.get(deco, (0, 0))
    return DECO_INSET.get(deco, 0), sp + dl, sp + dr


def _shade(c: tuple, f: float, a: int | None = None) -> tuple:
    r, g, b = c[:3]
    if f >= 1:
        k = f - 1
        rgb = tuple(int(v + (255 - v) * k) for v in (r, g, b))
    else:
        rgb = tuple(int(v * f) for v in (r, g, b))
    return rgb + ((c[3] if len(c) > 3 else 255) if a is None else a,)


def _shape_mask(shape: str, w: int, h: int, x0: int) -> Image.Image:
    """'L' mask of the pill body spanning x0..w-1-x0."""
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    x1, y1 = w - 1 - x0, h - 1
    if shape == "rounded":
        d.rounded_rectangle((x0, 0, x1, y1), radius=4, fill=255)
    elif shape == "capsule":
        d.rounded_rectangle((x0, 0, x1, y1), radius=6, fill=255)
    elif shape == "angled":
        c = 3
        d.polygon([(x0 + c, 0), (x1 - c, 0), (x1, c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1),
                   (x0, y1 - c), (x0, c)], fill=255)
    elif shape == "hex":
        mid = y1 // 2
        d.polygon([(x0 + mid, 0), (x1 - mid, 0), (x1, mid), (x1 - mid, y1), (x0 + mid, y1), (x0, mid)], fill=255)
    elif shape == "ribbon":
        mid = y1 // 2
        d.polygon([(x0, 0), (x1, 0), (x1 - 4, mid), (x1, y1), (x0, y1), (x0 + 4, mid)], fill=255)
    elif shape == "tab":
        d.polygon([(x0 + 5, 0), (x1, 0), (x1, y1), (x0, y1), (x0, 5)], fill=255)
    else:
        d.rectangle((x0, 0, x1, y1), fill=255)
    return m


def _ring(mask: Image.Image, depth: int) -> Image.Image:
    """Pixels of the mask exactly `depth` px in from its edge (0 = the outline)."""
    def erode(m, n):
        for _ in range(n):
            m = m.filter(ImageFilter.MinFilter(3))
        return m
    outer, inner = erode(mask, depth), erode(mask, depth + 1)
    return _and(outer, _not(inner))


def _paint(img: Image.Image, mask: Image.Image, color: tuple) -> None:
    layer = Image.new("RGBA", img.size, color)
    clear = Image.new("RGBA", img.size, (0, 0, 0, 0))
    img.alpha_composite(Image.composite(layer, clear, mask))


def pill(width: int, hud: PillStyle, deco: str = "none", accent: str = "#FFFFFF") -> Image.Image:
    """Pill background (width x 13) with the HUD's shape/border/fill and a decoration."""
    h = config.HUD_PILL_HEIGHT
    inset = DECO_INSET.get(deco, 0)
    img = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    mask = _shape_mask(hud.pill_shape, width, h, inset)
    alpha = round(max(0, min(100, hud.pill_opacity)) * 255 / 100)
    base = hex_rgba(hud.pill_fill, alpha)
    edge = hex_rgba(hud.pill_outline, 235)

    # fill
    if hud.pill_fill_mode == "gradient":
        fill = Image.new("RGBA", (width, h))
        for y in range(h):
            f = 1.25 - 0.55 * y / (h - 1)
            ImageDraw.Draw(fill).line([(0, y), (width - 1, y)], fill=_shade(base, f))
        img.alpha_composite(Image.composite(fill, img, mask))
    else:
        _paint(img, mask, base)
        if hud.pill_fill_mode == "glass":
            top = Image.new("L", (width, h), 0)
            ImageDraw.Draw(top).rectangle((0, 0, width - 1, h // 2 - 1), fill=255)
            _paint(img, _and(mask, top), (255, 255, 255, 46))

    # border
    border = hud.pill_border
    if border != "none":
        ring0 = _ring(mask, 0)
        if border == "bevel":
            upper = Image.new("L", (width, h), 0)
            ImageDraw.Draw(upper).polygon([(0, 0), (width - 1, 0), (width - 1 - h, h - 1), (0, h - 1)], fill=255)
            _paint(img, _and(ring0, upper), _shade(edge, 1.45))
            _paint(img, _and(ring0, _not(upper)), _shade(edge, 0.55))
        else:
            _paint(img, ring0, edge)
        if border == "double":
            _paint(img, _ring(mask, 2), _shade(edge, 1.0, 170))
        elif border == "glow":
            _paint(img, _ring(mask, 1), _shade(edge, 1.0, 120))
            _paint(img, _ring(mask, 2), _shade(edge, 1.0, 50))
        elif border == "single":
            hl = Image.new("L", (width, h), 0)
            ImageDraw.Draw(hl).line([(inset + 4, 1), (width - 5 - inset, 1)], fill=255)
            _paint(img, _and(hl, mask), _shade(edge, 1.0, 70))

    _decorate(img, deco, hex_rgba(accent), inset)
    return img


def _and(a: Image.Image, b: Image.Image) -> Image.Image:
    return Image.composite(a, Image.new("L", a.size, 0), b)


def _not(a: Image.Image) -> Image.Image:
    return Image.eval(a, lambda v: 255 - v)


def _decorate(img: Image.Image, deco: str, acc: tuple, inset: int) -> None:
    w, h = img.size
    px = img.load()
    x0, x1 = inset, w - 1 - inset
    white = (255, 255, 255, 255)

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = c

    if deco == "corner gems":
        for cx, cy in ((x0 + 2, 2), (x1 - 2, 2), (x0 + 2, h - 3), (x1 - 2, h - 3)):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                put(cx + dx, cy + dy, acc)
            put(cx, cy, white)
    elif deco == "sparkles":
        for cx, cy, big in ((x1 - 3, 2, True), (x0 + 2, h - 3, False), (x1 - 7, h - 2, False)):
            put(cx, cy, white)
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                put(cx + dx, cy + dy, acc)
            if big:
                put(cx, cy - 2, _shade(acc, 1.0, 150))
                put(cx + 2, cy, _shade(acc, 1.0, 150))
    elif deco == "accent stripe":
        for y in range(2, h - 2):
            put(x0 + 1, y, acc)
            put(x0 + 2, y, acc)
        put(x0 + 1, 2, _shade(acc, 1.5))
    elif deco == "underline":
        for x in range(x0 + 3, x1 - 2):
            put(x, h - 2, acc)
        put(x0 + 3, h - 2, _shade(acc, 1.0, 120))
        put(x1 - 3, h - 2, _shade(acc, 1.0, 120))
    elif deco == "side wings":
        wing = ["...#", "..##", ".###", "####", ".###", "..##", "...#"]
        top = (h - len(wing)) // 2
        for y, row in enumerate(wing):
            for x, c in enumerate(row):
                if c == "#":
                    col = white if x == len(row) - 1 and y == 3 else acc
                    put(x, top + y, col)                       # left wing (points outwards)
                    put(w - 1 - x, top + y, col)               # right wing (mirrored)
    elif deco == "corner nubs":
        cap = (200, 246, 255, 255)                     # holo caps stay pale cyan; accent marks the left edge
        for (cx, cy, sx, sy) in ((x0, 0, 1, 1), (x1, 0, -1, 1), (x0, h - 1, 1, -1), (x1, h - 1, -1, -1)):
            for t in range(3):
                put(cx + sx * t, cy, cap)
                put(cx, cy + sy * t, cap)
            put(cx + sx, cy + sy, cap)
        for y in range(4, h - 4):
            put(x0 + 1, y, acc)
    elif deco == "star badge":
        star = ["..#..", ".###.", "#####", ".###.", ".#.#."]
        for y, row in enumerate(star):
            for x, c in enumerate(row):
                if c == "#":
                    put(x1 - 5 + x, y, white if (x, y) == (2, 2) else acc)


# ---------------------------------------------------------------------------
# Icons (9x9, original designs)
# ---------------------------------------------------------------------------
_ICONS: dict[str, tuple[list[str], dict[str, tuple[int, int, int, int]]]] = {
    "coin": ([".OOOOO...", "OYYYYYO..", "OYWYYYO..", "OYYOYYO..", "OYYOYYO..", "OYYYYYO..", ".OOOOO...",
              ".........", "........."], {"O": (150, 90, 20, 255), "Y": (255, 196, 50, 255), "W": (255, 245, 190, 255)}),
    "gem": (["..GGGGG..", ".GWGLLGG.", "GGLLLLLGG", ".GLLLLLG.", "..GLLLG..", "...GLG...", "....G....",
             ".........", "........."], {"G": (20, 140, 70, 255), "L": (80, 235, 120, 255), "W": (210, 255, 220, 255)}),
    "flask": (["...WWW...", "...W.W...", "...W.W...", "..W...W..", ".W.GGG.W.", "W.GGLGG.W", "W.GGGGG.W",
               ".WWWWWWW.", "........."], {"W": (225, 235, 240, 255), "G": (110, 230, 60, 255), "L": (210, 255, 160, 255)}),
    "potion": (["...BBB...", "....W....", "...W.W...", "..WRRRW..", ".WRRLRRW.", ".WRRRRRW.", "..WRRRW..",
                "...WWW...", "........."], {"B": (140, 90, 50, 255), "W": (230, 230, 240, 255),
                                           "R": (220, 40, 60, 255), "L": (255, 170, 180, 255)}),
    "heart": ([".RR...RR.", "RLRR.RRRR", "RLRRRRRRR", "RRRRRRRRR", ".RRRRRRR.", "..RRRRR..", "...RRR...",
               "....R....", "........."], {"R": (230, 45, 70, 255), "L": (255, 175, 185, 255)}),
    "envelope": (["WWWWWWWWW", "WRW...WRW", "W.RW.WR.W", "W..RRR..W", "W...R...W", "W.......W", "WWWWWWWWW",
                  ".........", "........."], {"W": (240, 240, 245, 255), "R": (210, 50, 60, 255)}),
    "star": (["....Y....", "....Y....", "...YYY...", "YYYYWYYYY", ".YYYYYYY.", "..YYYYY..", ".YYY.YYY.",
              ".YY...YY.", "........."], {"Y": (255, 210, 60, 255), "W": (255, 250, 210, 255)}),
    "sword": (["......SSW", ".....SSWS", "....SSWS.", "B..SSWS..", ".BSSWS...", "..BWS....", ".GB.B....",
               "G........", "........."], {"S": (170, 190, 210, 255), "W": (240, 245, 255, 255),
                                          "B": (215, 165, 60, 255), "G": (120, 75, 40, 255)}),
    "clock": (["..OOOOO..", ".OWWWWWO.", "OWWWKWWWO", "OWWWKWWWO", "OWWWKKKWO", "OWWWWWWWO", ".OWWWWWO.",
               "..OOOOO..", "........."], {"O": (200, 150, 40, 255), "W": (245, 240, 225, 255), "K": (40, 40, 50, 255)}),
}


# SLF status-line icons (original, 9x9).
_ICONS.update({
    "mana": (["....B....", "...BBB...", "..BBLBB..", "..BLBBB..", ".BBBBBBB.", ".BBBBBBB.", "..BBBBB..",
              "...BBB...", "........."], {"B": (70, 150, 255, 255), "L": (190, 225, 255, 255)}),
    "focus": (["...CCC...", "..C...C..", ".C..C..C.", ".C.CWC.C.", ".C..C..C.", "..C...C..", "...CCC...",
               ".........", "........."], {"C": (90, 220, 255, 255), "W": (235, 252, 255, 255)}),
    "points": (["...YY....", "...YY....", ".YYYYYY..", ".YYYYYY..", "...YY....", "...YY....", ".........",
                ".........", "........."], {"Y": (255, 214, 72, 255)}),
})

def builtin_icon(name: str) -> Image.Image:
    rows, pal = _ICONS[name]
    img = Image.new("RGBA", (config.HUD_ICON_SIZE, config.HUD_ICON_SIZE), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in pal:
                px[x, y] = pal[c]
    return _center_vertically(img)


def _center_vertically(img: Image.Image) -> Image.Image:
    """Crop to the drawn pixels and centre them in the 9 px icon height."""
    bbox = img.getchannel("A").getbbox()
    if not bbox:
        return img.crop((0, 0, 1, img.height))
    body = img.crop((0, bbox[1], bbox[2], bbox[3]))
    out = Image.new("RGBA", (body.width, config.HUD_ICON_SIZE), (0, 0, 0, 0))
    out.paste(body, (0, (config.HUD_ICON_SIZE - body.height) // 2))
    return out


def fit_icon(img: Image.Image) -> Image.Image:
    """Scale an imported image into the 9x9 icon box (keeps aspect, crisp when small)."""
    img = img.convert("RGBA")
    bbox = img.getchannel("A").getbbox()
    if bbox:
        img = img.crop(bbox)
    s = config.HUD_ICON_SIZE
    k = min(s / img.width, s / img.height)
    new = (max(1, round(img.width * k)), max(1, round(img.height * k)))
    method = Image.NEAREST if img.width <= 2 * s and img.height <= 2 * s else Image.LANCZOS
    small = img.resize(new, method)
    out = Image.new("RGBA", (new[0], s), (0, 0, 0, 0))
    out.paste(small, (0, (s - new[1]) // 2))
    return out


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def raised(img: Image.Image, raise_px: int) -> Image.Image:
    """Add raise_px transparent rows at the bottom (the glyph's ascent grows by the same)."""
    if raise_px <= 0:
        return img
    out = Image.new("RGBA", (img.width, img.height + raise_px), (0, 0, 0, 0))
    out.paste(img, (0, 0))
    return out


def blank_boss_bar() -> Image.Image:
    return Image.new("RGBA", config.BOSS_BAR_SPRITE_SIZE, (0, 0, 0, 0))
