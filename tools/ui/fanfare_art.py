"""Fanfare art: big beveled gold and silver lettering for the level-up, class-change and boss banners, and the boss
intro card.

The letters come from the 5x7 pixel font (font5x7.py), blown up k times with their corners cut, then shaded like
polished metal: light at the top, darker at the bottom, a bright top edge, a dark outline and a soft drop shadow.
Textures are drawn at twice the size they show at (the fonts use height = texture height / 2), so the bevel stays
fine on screen. Everything here is original art.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

from .font5x7 import GLYPHS

# metal palettes: gradient stops top -> bottom, then the edges
GOLD = {"stops": [(255, 250, 214), (255, 222, 110), (236, 168, 44), (178, 104, 22)],
        "hi": (255, 255, 240), "lo": (120, 66, 12), "outline": (58, 30, 6), "glow": (255, 196, 70)}
SILVER = {"stops": [(255, 255, 255), (222, 222, 232), (168, 166, 182), (112, 108, 128)],
          "hi": (255, 255, 255), "lo": (78, 74, 92), "outline": (34, 32, 44), "glow": (220, 230, 255)}
CRIMSON = {"stops": [(255, 214, 214), (255, 120, 120), (214, 40, 52), (140, 14, 30)],
           "hi": (255, 236, 236), "lo": (96, 8, 20), "outline": (40, 4, 10), "glow": (255, 80, 90)}
AMBER = {"stops": [(255, 236, 200), (255, 190, 96), (232, 128, 30), (160, 76, 10)],
         "hi": (255, 248, 230), "lo": (104, 48, 6), "outline": (44, 20, 2), "glow": (255, 160, 60)}
PALETTES = {"gold": GOLD, "silver": SILVER, "crimson": CRIMSON, "amber": AMBER}

OUTLINE = 2          # texels of dark outline round every letter
SHADOW = 2           # drop shadow offset (texels)


def _rows(ch: str) -> list[str]:
    rows = GLYPHS.get(ch)
    if rows is None:
        raise SystemExit(f"fanfare_art: {ch!r} is not in the pixel font")
    return rows


# Letters whose strokes run together when thickened: drawn bold by hand (2 px strokes, 8 wide).
BOLD_ROWS = {
    "M": ["##....##", "###..###", "########", "##.##.##", "##....##", "##....##", "##....##"],
    "W": ["##....##", "##....##", "##....##", "##.##.##", "########", "###..###", "##....##"],
    "G": [".######", "##.....", "##.....", "##..###", "##...##", "##...##", ".#####."],
}


def letter_mask(ch: str, k: int) -> Image.Image:
    """The letter as a 1-bit mask (mode L, 255 = ink), thickened like the bold font and scaled k times, with the
    outer corners cut diagonally so big letters read as chunky rather than blocky."""
    rows = BOLD_ROWS.get(ch) or _rows(ch)
    w = len(rows[0])
    on = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}
    if ch not in BOLD_ROWS:
        on |= {(x + 1, y) for (x, y) in on}                      # bold: thicken vertical strokes
        w += 1
    W, H = w * k, 7 * k
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    cut = max(1, k // 2)
    for (x, y) in on:
        x0, y0, x1, y1 = x * k, y * k, x * k + k - 1, y * k + k - 1
        pts = []
        # walk the square's corners, cutting the ones that stick out (no neighbour on either side)
        tl = (x - 1, y) not in on and (x, y - 1) not in on
        tr = (x + 1, y) not in on and (x, y - 1) not in on
        br = (x + 1, y) not in on and (x, y + 1) not in on
        bl = (x - 1, y) not in on and (x, y + 1) not in on
        pts += [(x0, y0 + cut), (x0 + cut, y0)] if tl else [(x0, y0)]
        pts += [(x1 - cut, y0), (x1, y0 + cut)] if tr else [(x1, y0)]
        pts += [(x1, y1 - cut), (x1 - cut, y1)] if br else [(x1, y1)]
        pts += [(x0 + cut, y1), (x0, y1 - cut)] if bl else [(x0, y1)]
        d.polygon(pts, fill=255)
    return img


def text_mask(text: str, k: int, spacing: int | None = None) -> Image.Image:
    """A whole line as one mask. Spaces are 3 font pixels wide."""
    gap = k if spacing is None else spacing
    parts = []
    for ch in text:
        if ch == " ":
            parts.append(Image.new("L", (3 * k, 7 * k), 0))
        else:
            m = letter_mask(ch, k)
            box = m.getbbox()                                    # proportional: trim to the ink
            parts.append(m.crop((box[0], 0, box[2], m.height)) if box else m)
    w = sum(p.width for p in parts) + gap * max(0, len(parts) - 1)
    out = Image.new("L", (max(1, w), 7 * k), 0)
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width + gap
    return out


def _lerp(stops: list[tuple], t: float) -> tuple:
    t = min(1.0, max(0.0, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    a, b = stops[i], stops[i + 1]
    return tuple(int(a[c] + (b[c] - a[c]) * f) for c in range(3))


def bevel(mask: Image.Image, palette: str | dict, glow: bool = False) -> Image.Image:
    """Shade a mask as polished metal. The result is larger than the mask by the outline, shadow and glow margins;
    the mask's top-left lands at (pad, pad)."""
    pal = PALETTES[palette] if isinstance(palette, str) else palette
    edge = OUTLINE
    pad = edge + (6 if glow else 0)
    W, H = mask.width + 2 * pad + SHADOW, mask.height + 2 * pad + SHADOW
    m = Image.new("L", (W, H), 0)
    m.paste(mask, (pad, pad))
    grown = m.filter(ImageFilter.MaxFilter(2 * edge + 1))             # mask + outline
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if glow:
        halo = grown.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
        g = Image.new("RGBA", (W, H), pal["glow"] + (0,))
        g.putalpha(halo.point(lambda v: int(v * 0.55)))
        out.alpha_composite(g)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("L", (W, H), 0)
    sh.paste(grown, (SHADOW, SHADOW))
    shadow.putalpha(sh.point(lambda v: int(v * 0.55)))
    out.alpha_composite(shadow)
    ol = Image.new("RGBA", (W, H), pal["outline"] + (255,))
    ol.putalpha(grown)
    out.alpha_composite(ol)
    mp, op = m.load(), out.load()
    top, bottom = pad, pad + mask.height - 1
    for y in range(H):
        t = (y - top) / max(1, bottom - top)
        base = _lerp(pal["stops"], t)
        for x in range(W):
            if not mp[x, y]:
                continue
            up = y - 1 < 0 or not mp[x, y - 1]
            up2 = y - 2 < 0 or not mp[x, y - 2]
            down = y + 1 >= H or not mp[x, y + 1]
            left = x - 1 < 0 or not mp[x - 1, y]
            c = base
            if up or (up2 and mask.height >= 28):
                c = pal["hi"]
            elif down:
                c = pal["lo"]
            elif left:
                c = tuple(min(255, v + 18) for v in base)
            op[x, y] = c + (255,)
    # a thin sheen across the middle, like the reference's polished letters
    mid = pad + mask.height * 2 // 5
    for x in range(W):
        if mp[x, mid] and op[x, mid][3]:
            r, g, b, a = op[x, mid]
            op[x, mid] = (min(255, r + 26), min(255, g + 26), min(255, b + 20), a)
    return out


def metal_text(text: str, k: int, palette: str, glow: bool = False, spacing: int | None = None) -> Image.Image:
    return bevel(text_mask(text, k, spacing), palette, glow)


def rule(width: int, palette: str = "gold") -> Image.Image:
    """The gold rule under a header: a bar with pointed, slightly raised ends (like a blade's guard)."""
    pal = PALETTES[palette]
    h = 12
    img = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = h // 2
    tip = 14
    # main bar
    d.rectangle([tip, cy - 1, width - 1 - tip, cy + 1], fill=pal["outline"] + (255,))
    d.line([(tip, cy), (width - 1 - tip, cy)], fill=_lerp(pal["stops"], 0.35) + (255,))
    # end pieces: a long diamond with a notch, on both sides
    for side in (0, 1):
        def X(v: int) -> int:
            return v if side == 0 else width - 1 - v
        outer = [(X(0), cy), (X(tip), cy - 5), (X(tip + 8), cy - 5), (X(tip + 3), cy), (X(tip + 8), cy + 5),
                 (X(tip), cy + 5)]
        d.polygon(outer, fill=pal["outline"] + (255,))
        inner = [(X(3), cy), (X(tip), cy - 3), (X(tip + 5), cy - 3), (X(tip + 1), cy), (X(tip + 5), cy + 3),
                 (X(tip), cy + 3)]
        d.polygon(inner, fill=_lerp(pal["stops"], 0.4) + (255,))
        d.line([(X(4), cy - 1), (X(tip), cy - 3)], fill=pal["hi"] + (255,))
    return img


def arrow(k: int, palette: str = "gold") -> Image.Image:
    """The chevron between the old and new value, as tall as k-scaled letters."""
    h = 7 * k
    w = max(6, h * 5 // 12)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    t = max(3, w * 5 // 12)
    d.polygon([(0, 0), (t, 0), (w - 1, h // 2), (t, h - 1), (0, h - 1), (w - 1 - t, h // 2)], fill=255)
    return bevel(m, palette)


def stack(parts: list[tuple[Image.Image, int]], width: int | None = None) -> Image.Image:
    """Centre images on top of each other: [(image, gap above)]."""
    w = width or max(p.width for p, _ in parts)
    h = sum(p.height + g for p, g in parts)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for p, g in parts:
        y += g
        out.alpha_composite(p, ((w - p.width) // 2, y))
        y += p.height
    return out


def header(text: str, k: int = 3, palette: str = "gold") -> Image.Image:
    """A banner header: metal letters over the gold rule, rule a little wider than the text."""
    letters = metal_text(text, k, palette)
    return stack([(letters, 0), (rule(letters.width + 40, palette), 1)])


# ---------------------------------------------------------------------------
# Boss intro card
# ---------------------------------------------------------------------------
CARD_STYLES = {
    "colossus": {"accent": (226, 38, 56), "stripe": (120, 14, 26), "tag": "crimson", "panel": (26, 6, 12)},
    "area_boss": {"accent": (240, 140, 34), "stripe": (126, 64, 10), "tag": "amber", "panel": (24, 14, 6)},
}


def _plain_text(text: str, k: int, color: tuple) -> Image.Image:
    """Flat pixel letters with a dark outline (for small print on the card)."""
    m = text_mask(text, k)
    grown = m.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", (m.width + 2, m.height + 2), (0, 0, 0, 0))
    ol = Image.new("RGBA", grown.size, (10, 6, 10, 255))
    ol.putalpha(grown)
    out.alpha_composite(ol, (1, 1))
    fg = Image.new("RGBA", m.size, color + (255,))
    fg.putalpha(m)
    out.alpha_composite(fg, (1, 1))
    return out


def boss_card(kind: str, type_label: str, name: str, epithet: str, level: int, max_width: int) -> Image.Image:
    """The card shown when a boss appears: a dark panel with warning stripes at both ends, the boss type on a tag
    with its level beside it, its name in big silver letters and its epithet under it. Names use the biggest
    letters that keep the card within max_width texels."""
    st = CARD_STYLES[kind]
    stripe_w = 20
    margin = 2 * stripe_w + 24
    tag_text = metal_text(type_label, 2, st["tag"])
    lv = metal_text(f"LV. {level}", 2, "gold")
    small = _plain_text(epithet.upper(), 2, (255, 214, 214) if kind == "colossus" else (255, 226, 190))
    big = fit(name.upper(), (4, 3, 2), max_width - margin, "silver")
    top_w = tag_text.width + 20 + 10 + lv.width
    inner_w = max(big.width, small.width, top_w)
    W = inner_w + margin
    H = 8 + max(tag_text.height, lv.height) + 3 + big.height + 1 + small.height + 9
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    acc, panel = st["accent"], st["panel"]
    px = img.load()
    # hazard stripes at both ends, then the panel over the middle
    for x0 in (4, W - 4 - stripe_w):
        stripes = Image.new("RGBA", (stripe_w, H - 6), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stripes)
        for i in range(-H, stripe_w + H, 9):
            sd.polygon([(i, H - 7), (i + 4, H - 7), (i + 4 + H, 0), (i + H, 0)], fill=st["stripe"] + (235,))
        back = Image.new("RGBA", stripes.size, panel + (214,))
        back.alpha_composite(stripes)
        img.alpha_composite(back, (x0, 3))
    for x in range(4 + stripe_w, W - 4 - stripe_w):
        for y in range(3, H - 3):
            px[x, y] = panel + (214,)
    # accent lines, top and bottom
    for y, a in ((1, 255), (2, 150), (H - 3, 150), (H - 2, 255)):
        for x in range(2, W - 2):
            px[x, y] = acc + (a,)
    # top row: the type on a slanted tag, the level beside it
    tx = (W - top_w) // 2 + 10
    ty = 8
    d.polygon([(tx - 10, ty + tag_text.height - 1), (tx - 4, ty - 1), (tx + tag_text.width + 10, ty - 1),
               (tx + tag_text.width + 4, ty + tag_text.height - 1)], fill=(12, 2, 6, 235), outline=acc + (255,))
    img.alpha_composite(tag_text, (tx, ty))
    img.alpha_composite(lv, (tx + tag_text.width + 20, ty + (tag_text.height - lv.height) // 2))
    y = ty + max(tag_text.height, lv.height) + 3
    img.alpha_composite(big, ((W - big.width) // 2, y))
    y += big.height + 1
    img.alpha_composite(small, ((W - small.width) // 2, y))
    return img


def fit(text: str, sizes: tuple[int, ...], max_width: int, palette: str, glow: bool = False) -> Image.Image:
    """Metal letters at the first size in `sizes` whose width fits max_width (texels); the last size otherwise."""
    img = None
    for k in sizes:
        img = metal_text(text, k, palette, glow)
        if img.width <= max_width:
            return img
    return img


def raised(img: Image.Image, rows: int) -> Image.Image:
    """Add transparent rows at the bottom (lets a glyph's ascent grow without passing its height)."""
    if rows <= 0:
        return img
    out = Image.new("RGBA", (img.width, img.height + rows), (0, 0, 0, 0))
    out.paste(img, (0, 0))
    return out
