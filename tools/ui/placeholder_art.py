"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/placeholder_art.py).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from . import vanilla as config
from .vanilla import TextureSpec
from .styles import RGB, RGBA, StylePreset

from .pixel_font import PIXEL_DIGITS, draw_pixel_text, pixel_text_width  # noqa: F401 (re-exported)

# ---------------------------------------------------------------------------
# Drawing primitives
# ---------------------------------------------------------------------------
def _rgba(c: RGB, a: int) -> RGBA:
    return (c[0], c[1], c[2], a)


def _cut_poly(x0: int, y0: int, x1: int, y1: int, c: int) -> list[tuple[int, int]]:
    """Rectangle (inclusive corners) with 45-degree cut corners of size c."""
    if c <= 0:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def _composite(base: Image.Image, painter) -> None:
    """Draw on a transparent layer and alpha-composite it onto base."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    painter(ImageDraw.Draw(layer))
    base.alpha_composite(layer)


def panel(img: Image.Image, box: tuple[int, int, int, int], st: StylePreset,
          cut: int = 4, fill: RGBA | None = None, edge: RGB | None = None, glow: bool = True) -> None:
    """Angled-corner translucent panel with a crisp edge and inner glow."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.polygon(_cut_poly(x0, y0, x1, y1, cut), fill=fill or st.panel)
    if glow and x1 - x0 > 6 and y1 - y0 > 6:
        _composite(img, lambda g: g.polygon(_cut_poly(x0 + 1, y0 + 1, x1 - 1, y1 - 1, max(cut - 1, 0)),
                                             outline=_rgba(st.glow, 90)))
        _composite(img, lambda g: g.polygon(_cut_poly(x0 + 2, y0 + 2, x1 - 2, y1 - 2, max(cut - 1, 0)),
                                             outline=_rgba(st.glow, 35)))
    ImageDraw.Draw(img).polygon(_cut_poly(x0, y0, x1, y1, cut), outline=_rgba(edge or st.edge, 255))
    if st.nubs and cut >= 2 and x1 - x0 > 12 and y1 - y0 > 12:
        corner_nubs(img, box, cut, st.highlight)


def corner_nubs(img: Image.Image, box: tuple[int, int, int, int], cut: int, color: RGB) -> None:
    """Holo corner caps: brighten each cut corner and add a 2x2 cap just outside it."""
    x0, y0, x1, y1 = box
    px = img.load()
    w, h = img.size
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for t in range(cut + 1):                       # the diagonal cut edge, full brightness
            x, y = cx + sx * t, cy + sy * (cut - t)
            if 0 <= x < w and 0 <= y < h:
                px[x, y] = _rgba(color, 255)
        mx, my = cx + sx * (cut // 2), cy + sy * (cut // 2)
        for dx in (0, 1):                              # cap sitting on the diagonal, pointing out
            for dy in (0, 1):
                x, y = mx - sx * (dx + 1), my - sy * (dy + 1)
                if 0 <= x < w and 0 <= y < h:
                    px[x, y] = _rgba(color, 230)


def slot(img: Image.Image, x: int, y: int, st: StylePreset, size: int = 18) -> None:
    d = ImageDraw.Draw(img)
    poly = _cut_poly(x, y, x + size - 1, y + size - 1, 2)
    d.polygon(poly, fill=st.slot_fill)
    d.polygon(poly, outline=st.slot_edge)


def banner(img: Image.Image, x: int, y: int, w: int, st: StylePreset, h: int = 11) -> None:
    """Parallelogram accent banner (game draws dark-gray text over it)."""
    d = ImageDraw.Draw(img)
    d.polygon([(x + 3, y), (x + w - 1, y), (x + w - 4, y + h - 1), (x, y + h - 1)],
              fill=_rgba(st.accent, 235))
    d.line([(x + 3, y), (x + w - 1, y)], fill=_rgba(tuple(min(255, v + 40) for v in st.accent), 255))


def arrow(img: Image.Image, x: int, y: int, st: StylePreset) -> None:
    d = ImageDraw.Draw(img)
    d.polygon([(x, y + 5), (x + 14, y + 5), (x + 14, y), (x + 21, y + 7),
               (x + 14, y + 14), (x + 14, y + 9), (x, y + 9)], outline=st.slot_edge, fill=st.slot_fill)


def flame(img: Image.Image, x: int, y: int, st: StylePreset) -> None:
    d = ImageDraw.Draw(img)
    d.polygon([(x + 7, y), (x + 13, y + 7), (x + 10, y + 13), (x + 3, y + 13), (x, y + 7)],
              outline=st.slot_edge, fill=st.slot_fill)


# ---------------------------------------------------------------------------
# Per-texture generators
# ---------------------------------------------------------------------------
def _container(spec: TextureSpec, st: StylePreset) -> Image.Image:
    layout = config.CONTAINER_LAYOUTS[spec.layout]
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    w, h = layout.region
    panel(img, (0, 0, w - 1, h - 1), st, cut=6)
    # Decorative hex ticks on the top edge.
    d = ImageDraw.Draw(img)
    for tx in (w - 30, w - 22, w - 14):
        d.polygon(_cut_poly(tx, 3, tx + 5, 6, 1), fill=_rgba(st.edge, 200))
    for label in layout.labels:
        bw = len(label.text) * 6 + 10
        bx = (w - bw) // 2 if label.centered else label.x - 4
        banner(img, bx, label.y - 2, bw, st)
    for (bx, by, bw, bh) in layout.dark_boxes:
        panel(img, (bx, by, bx + bw - 1, by + bh - 1), st, cut=3, fill=(0, 0, 0, 200), glow=False)
    for (sx, sy) in layout.slots:
        slot(img, sx, sy, st)
    for (sx, sy) in layout.big_slots:
        slot(img, sx, sy, st, size=26)
    for (ax, ay) in layout.arrows:
        arrow(img, ax, ay, st)
    for (fx, fy) in layout.flames:
        flame(img, fx, fy, st)
    return img


def _hotbar(spec, st):
    """Slots 1-7 on one panel; slot 8 (SLF's Quest Journal) and slot 9 (the Status Crystal) set apart, each in its
    own frame: gold for the journal, crystal cyan for the crystal. The game draws items at fixed places, so only the
    frames move."""
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    panel(img, (0, 0, 139, 21), st, cut=3)
    d = ImageDraw.Draw(img)
    for i in range(7):
        x = 1 + i * 20
        d.polygon(_cut_poly(x + 2, 3, x + 17, 18, 2), fill=st.slot_fill, outline=st.slot_edge)
    glow, bright = _rgba(st.glow, 255), (205, 248, 255, 255)
    gold, gold_hi = (236, 176, 60, 255), (255, 226, 140, 255)
    # slot 8: the journal, gold
    d.polygon(_cut_poly(141, 0, 160, 21, 4), fill=(24, 16, 8, 238), outline=gold_hi)
    d.polygon(_cut_poly(142, 1, 159, 20, 3), outline=gold[:3] + (140,))
    d.polygon(_cut_poly(143, 3, 158, 18, 2), fill=st.slot_fill, outline=gold)
    # slot 9: the crystal, cyan
    d.polygon(_cut_poly(161, 0, 181, 21, 4), fill=(8, 20, 38, 238), outline=bright)
    d.polygon(_cut_poly(162, 1, 180, 20, 3), outline=glow[:3] + (150,))
    d.polygon(_cut_poly(163, 3, 178, 18, 2), fill=st.slot_fill, outline=glow)
    for cx, col in ((150, gold_hi), (171, bright)):                     # small diamonds top and bottom
        for cy, dy in ((0, 1), (21, -1)):
            d.polygon([(cx - 1, cy), (cx, cy - dy), (cx + 1, cy), (cx, cy + dy)], fill=col)
    return img


def _hotbar_selection(spec, st):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon(_cut_poly(0, 0, 23, 22, 4), outline=_rgba(st.highlight, 255))
    d.polygon(_cut_poly(1, 1, 22, 21, 3), outline=_rgba(st.glow, 200))
    d.polygon(_cut_poly(2, 2, 21, 20, 2), outline=_rgba(st.glow, 70))
    return img


def _offhand(spec, st, left: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    x0 = 0 if left else 7
    panel(img, (x0, 1, x0 + 21, 22), st, cut=3)
    ImageDraw.Draw(img).polygon(_cut_poly(x0 + 3, 4, x0 + 18, 19, 2), fill=st.slot_fill, outline=st.slot_edge)
    return img


def _crosshair(spec, st):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = _rgba(st.highlight, 255)
    d.line([(7, 0), (7, 4)], fill=c)
    d.line([(7, 10), (7, 14)], fill=c)
    d.line([(0, 7), (4, 7)], fill=c)
    d.line([(10, 7), (14, 7)], fill=c)
    d.point([(7, 7)], fill=c)
    return img


def _xp(spec, st, fill: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if fill:
        d.rectangle((1, 1, 180, 3), fill=_rgba(st.bar_fill, 255))
        d.line([(1, 1), (180, 1)], fill=_rgba(st.highlight, 255))
    else:
        d.polygon(_cut_poly(0, 0, 181, 4, 1), fill=(0, 0, 0, 170), outline=_rgba(st.edge, 200))
    return img


_HEART =(".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")


def _heart(spec, st, full: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    px = img.load()
    fill_c = (255, 70, 120, 255) if full else (0, 0, 0, 0)
    edge_c = _rgba(st.edge, 255) if not full else (255, 170, 200, 255)
    for y, row in enumerate(_HEART):
        for x, cell in enumerate(row):
            if cell == "#":
                px[x + 1, y + 1] = fill_c if full else (20, 10, 20, 170)
    if not full:
        # Outline only: neon border around the heart shape.
        for y, row in enumerate(_HEART):
            for x, cell in enumerate(row):
                edge = cell == "#" and any(
                    not (0 <= y + dy < len(_HEART) and 0 <= x + dx < len(row)) or _HEART[y + dy][x + dx] != "#"
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if edge:
                    px[x + 1, y + 1] = edge_c
    else:
        px[2, 2] = (255, 200, 220, 255)
    return img


def _food(spec, st, full: bool):
    """A small hexagonal energy cell (original design)."""
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    hexa = [(2, 0), (6, 0), (8, 4), (6, 8), (2, 8), (0, 4)]
    if full:
        d.polygon(hexa, fill=_rgba(st.accent, 255), outline=(255, 245, 210, 255))
        d.point([(3, 2), (4, 2)], fill=(255, 255, 255, 255))
    else:
        d.polygon(hexa, fill=(10, 10, 20, 160), outline=_rgba(st.edge, 230))
    return img


def _button(spec, st, state: str):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    w, h = spec.size
    if state == "disabled":
        panel(img, (0, 0, w - 1, h - 1), st, cut=3, fill=(30, 30, 36, 170), edge=st.disabled, glow=False)
    elif state == "hover":
        panel(img, (0, 0, w - 1, h - 1), st, cut=3, edge=st.highlight)
        ImageDraw.Draw(img).line([(4, h - 3), (w - 5, h - 3)], fill=_rgba(st.accent, 220))
    else:
        panel(img, (0, 0, w - 1, h - 1), st, cut=3)
    return img


def _text_field(spec, st, focused: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    w, h = spec.size
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w - 1, h - 1), fill=(0, 0, 0, 200), outline=_rgba(st.highlight if focused else st.edge, 255))
    return img


def _slider_handle(spec, st, hover: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = st.highlight if hover else st.accent
    d.polygon(_cut_poly(0, 0, 7, 19, 2), fill=_rgba(c, 240), outline=(255, 255, 255, 220))
    return img


def _checkbox(spec, st, checked: bool):
    img = Image.new("RGBA", spec.size, (0, 0, 0, 0))
    panel(img, (0, 0, 16, 16), st, cut=3, glow=False)
    if checked:
        d = ImageDraw.Draw(img)
        c = _rgba(st.highlight, 255)
        d.line([(4, 8), (7, 11), (12, 5)], fill=c, width=2)
    return img


def _menu_bg(spec, st, inworld: bool):
    w, h = spec.size
    base_a = 140 if inworld else 255
    img = Image.new("RGBA", (w, h), (st.panel[0] // 2, st.panel[1] // 2, st.panel[2] // 2, base_a))
    d = ImageDraw.Draw(img)
    # Faint hex lattice that tiles seamlessly at 32x32.
    line = _rgba(st.edge, 28 if inworld else 36)
    for (cx, cy) in ((8, 8), (24, 24)):
        d.polygon([(cx - 4, cy - 7), (cx + 4, cy - 7), (cx + 8, cy), (cx + 4, cy + 7),
                   (cx - 4, cy + 7), (cx - 8, cy)], outline=line)
    return img


def generate(spec: TextureSpec, st: StylePreset) -> Image.Image:
    """Return an RGBA placeholder image at the spec's vanilla size."""
    a = spec.art
    table = {
        "container": lambda: _container(spec, st),
        "hotbar": lambda: _hotbar(spec, st),
        "hotbar_selection": lambda: _hotbar_selection(spec, st),
        "offhand_left": lambda: _offhand(spec, st, True),
        "offhand_right": lambda: _offhand(spec, st, False),
        "crosshair": lambda: _crosshair(spec, st),
        "xp_bg": lambda: _xp(spec, st, False),
        "xp_fill": lambda: _xp(spec, st, True),
        "heart_container": lambda: _heart(spec, st, False),
        "heart_full": lambda: _heart(spec, st, True),
        "food_empty": lambda: _food(spec, st, False),
        "food_full": lambda: _food(spec, st, True),
        "button": lambda: _button(spec, st, "normal"),
        "button_hover": lambda: _button(spec, st, "hover"),
        "button_disabled": lambda: _button(spec, st, "disabled"),
        "text_field": lambda: _text_field(spec, st, False),
        "text_field_hover": lambda: _text_field(spec, st, True),
        "slider": lambda: _button(spec, st, "normal"),
        "slider_hover": lambda: _button(spec, st, "hover"),
        "slider_handle": lambda: _slider_handle(spec, st, False),
        "slider_handle_hover": lambda: _slider_handle(spec, st, True),
        "checkbox": lambda: _checkbox(spec, st, False),
        "checkbox_selected": lambda: _checkbox(spec, st, True),
        "menu_bg": lambda: _menu_bg(spec, st, False),
        "inworld_menu_bg": lambda: _menu_bg(spec, st, True),
    }
    if a not in table:
        raise KeyError(f"No placeholder generator for '{a}'")
    img = table[a]()
    assert img.size == spec.size, (spec.key, img.size)
    return img


def generate_pack_icon(st: StylePreset, size: int = config.PACK_ICON_SIZE) -> Image.Image:
    """Square pack icon: glowing hexagon emblem with an accent banner."""
    s = 32  # draw at 32 px then upscale (keeps a crisp pixel look)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, s - 1, s - 1), fill=(st.panel[0] // 2, st.panel[1] // 2, st.panel[2] // 2, 255))
    hexa = [(10, 3), (21, 3), (28, 15), (21, 27), (10, 27), (3, 15)]
    d.polygon(hexa, fill=(st.panel[0], st.panel[1], st.panel[2], 255), outline=_rgba(st.edge, 255))
    inner = [(11, 5), (20, 5), (26, 15), (20, 25), (11, 25), (5, 15)]
    d.polygon(inner, outline=_rgba(st.glow, 120))
    d.polygon([(6, 19), (27, 19), (25, 24), (4, 24)], fill=_rgba(st.accent, 255))
    draw_pixel_text(img, "26", 12, 9, _rgba(st.highlight, 255))
    return img.resize((size, size), Image.NEAREST)
