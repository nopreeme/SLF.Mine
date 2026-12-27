"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/ornate.py, v1.12.0).
Copied so SLF.Mine needs no extra dependency; edit freely here.

Ornate fantasy frames: original pixel-art motifs with dithered two-tone gradients.

One painter shared by every tab (tooltips, GUI textures, HUD pills, banners, dialog dividers and portrait
frames). A frame is a double border with a motif in each corner:
  key       square meander hooks (a "Greek key" corner)
  filigree  curled scroll corners with a small leaf
  runic     notched corners with rune ticks and a gem
  gilded    a heavy bevelled border with corner studs
Colors come from a palette: a light and a dark tone (plus two mixes) laid along the frame from the top-left
(light) to the bottom-right (dark) with ordered dithering, so it reads as hand-shaded pixel art.
"""
from __future__ import annotations

from PIL import Image

RGBA = tuple[int, int, int, int]

PALETTES: dict[str, tuple[str, str]] = {
    "Ember": ("#FFD28C", "#D9573F"),
    "Amethyst": ("#BFA8FF", "#5233C9"),
    "Gilded": ("#FFF0A6", "#B77A1C"),
    "Verdant": ("#C8F59A", "#2F7D45"),
    "Frost": ("#E2F8FF", "#3E7FC4"),
    "Bone": ("#F4ECDA", "#9C8566"),
    "Bloodmoon": ("#FFA08C", "#7E1626"),
    "Arcane": ("#9CFFF0", "#2A6FA0"),
}
MOTIFS = ("key", "filigree", "runic", "gilded")

# Top-left corner pixel maps. Rows go down, columns go right, from the frame's outer corner.
# '#' line (gradient shade), '+' light accent, '-' dark accent, '.' empty.
# The last row / column continues as the edge pattern (repeated along the side).
_CORNERS: dict[str, list[str]] = {
    "key": [                     # stepped double line around a small star, like a meander hook
        "-.-.#####",
        ".+..#....",
        "-.-.#.###",
        "....#.#..",
        "#####.#..",
        "#.....#..",
        "#.#####..",
        "#.#......",
        "#.#......",
    ],
    "filigree": [                # a curl at the corner, double line
        "..##.....",
        ".#..#####",
        "#.+.#....",
        "#..#..###",
        ".##..#...",
        ".#..#....",
        ".#.#.....",
        ".#.#.....",
        ".#.#.....",
    ],
    "runic": [                   # cut corner, double line, a gem where the inner lines meet
        "...######",
        "..#......",
        ".#.+#####",
        "#.+-+....",
        "#.#+.....",
        "#.#......",
        "#.#......",
        "#.#......",
        "#.#......",
    ],
    "gilded": [                  # heavy bevelled band with a studded corner
        ".++++++++",
        "+#-#+####",
        "+-+-#####",
        "+#-#-----",
        "++#-.....",
        "+##-.....",
        "+##-.....",
        "+##-.....",
        "+##-.....",
    ],
}
CORNER = 9                     # corner map size (px)
_BAYER4 = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def _hex(h: str) -> RGBA:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255


def _mix(a: RGBA, b: RGBA, t: float) -> RGBA:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def shades(palette: str | tuple[str, str]) -> list[RGBA]:
    """4 tones, light to dark."""
    if isinstance(palette, str):
        palette = PALETTES.get(palette, PALETTES["Ember"])
    light, dark = palette
    lo, hi = _hex(light), _hex(dark)
    return [_mix(lo, hi, t) for t in (0.0, 0.33, 0.66, 1.0)]


def _shade(tones: list[RGBA], x: int, y: int, w: int, h: int, tile: bool) -> RGBA:
    """Gradient light (top-left) -> dark (bottom-right), dithered. tile=True: uniform, 2-px periodic dither
    (for nine-sliced sprites whose edges are repeated by the game)."""
    if tile:
        return tones[1] if (x // 2 + y) % 3 else tones[2]
    t = (x / max(1, w - 1) + y / max(1, h - 1)) / 2 * 3          # 0..3
    base = int(t)
    frac = t - base
    if base >= 3:
        return tones[3]
    return tones[base + 1] if frac * 16 > _BAYER4[y % 4][x % 4] else tones[base]


def frame(w: int, h: int, motif: str = "key", palette: str | tuple[str, str] = "Ember", tile: bool = False,
          fill: RGBA | None = None, inset: int = 0) -> Image.Image:
    """An ornate frame (w x h). The corners are CORNER px; the inside stays transparent (or `fill`).

    tile=True keeps the edges uniform so the game can repeat them (nine-slice sprites).
    """
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tones = shades(palette)
    rows = _CORNERS.get(motif, _CORNERS["key"])
    c = min(CORNER, (w - 2 * inset) // 2, (h - 2 * inset) // 2)
    x0, y0, x1, y1 = inset, inset, w - 1 - inset, h - 1 - inset
    px = img.load()
    if fill is not None:
        inner = _inner_margin(rows)
        for y in range(y0 + inner, y1 - inner + 1):
            for x in range(x0 + inner, x1 - inner + 1):
                px[x, y] = fill

    def put(x, y, ch):
        if not (0 <= x < w and 0 <= y < h) or ch == ".":
            return
        if ch == "+":
            px[x, y] = tones[0]
        elif ch == "-":
            px[x, y] = tones[3]
        else:
            px[x, y] = _shade(tones, x, y, w, h, tile)

    # edges: repeat the corner map's last row (top/bottom) and last column (left/right)
    edge_row = rows[CORNER - 1]
    edge_col = [r[CORNER - 1] for r in rows]
    for x in range(x0 + c, x1 - c + 1):
        for k in range(c):
            put(x, y0 + k, rows[k][CORNER - 1])
            put(x, y1 - k, rows[k][CORNER - 1])
    for y in range(y0 + c, y1 - c + 1):
        for k in range(c):
            put(x0 + k, y, edge_row[k])
            put(x1 - k, y, edge_row[k])
    del edge_col
    # corners, mirrored
    for j in range(c):
        for i in range(c):
            ch = rows[j][i]
            put(x0 + i, y0 + j, ch)
            put(x1 - i, y0 + j, ch)
            put(x0 + i, y1 - j, ch)
            put(x1 - i, y1 - j, ch)
    return img


def _inner_margin(rows: list[str]) -> int:
    """How far in from the edge the frame's lines reach along the sides (where the fill starts)."""
    edge = rows[CORNER - 1]
    last = max((i for i, ch in enumerate(edge) if ch != "."), default=0)
    return last + 1


def border_width(motif: str) -> int:
    return _inner_margin(_CORNERS.get(motif, _CORNERS["key"]))


_DIVIDER_ENDS = {                 # left end cap (mirrored on the right), 7 rows; the line leaves at row 3
    "key": [".........", "-.-.####.", ".+..#..#.", "-.-.#.###", "....#....", "....####.", "........."],
    "filigree": ["..##.....", ".#..#....", ".#.+#....", "..#..####", "...#.....", ".........", "........."],
    "runic": [".........", "..+......", ".+-+.....", "+-.-+####", ".+-+.....", "..+......", "........."],
    "gilded": [".........", ".........", "+++......", "+-+######", "+++------", ".........", "........."],
}


def divider(width: int, motif: str = "key", palette: str | tuple[str, str] = "Ember") -> Image.Image:
    """A horizontal ornament for dialogs: a line with a motif cap at each end and a gem in the middle."""
    ends = _DIVIDER_ENDS.get(motif, _DIVIDER_ENDS["key"])
    h, cap = len(ends), len(ends[0])
    w = max(width, 2 * cap + 9)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tones = shades(palette)
    px = img.load()
    line_y = 3
    dark_y = 4 if ends[4].endswith("-") else None

    def put(x, y, ch):
        if ch == "+":
            px[x, y] = tones[0]
        elif ch == "-":
            px[x, y] = tones[3]
        elif ch == "#":
            px[x, y] = _shade(tones, x, y, w, h, False)

    for x in range(cap, w - cap):
        put(x, line_y, "#")
        if dark_y is not None:
            put(x, dark_y, "-")
    for y, row in enumerate(ends):
        for i, ch in enumerate(row):
            put(i, y, ch)
            put(w - 1 - i, y, ch)
    cx, cy = w // 2, h // 2
    for dy in range(-3, 4):                              # center gem
        r = 3 - abs(dy)
        for dx in range(-r - 2, r + 3):
            if abs(dx) <= r:
                put(cx + dx, cy + dy, "+" if abs(dx) + abs(dy) <= 1 else ("-" if abs(dx) + abs(dy) == 3 else "#"))
            elif abs(dx) == r + 2 and dy == 0:
                put(cx + dx, cy + dy, "+")
    return img


def interior(img: Image.Image) -> Image.Image:
    """Mask ("L") of the inside of a frame: the transparent area reachable from the center."""
    w, h = img.size
    alpha = img.getchannel("A").load()
    mask = Image.new("L", (w, h), 0)
    m = mask.load()
    stack = [(w // 2, h // 2)]
    while stack:
        x, y = stack.pop()
        if not (0 <= x < w and 0 <= y < h) or m[x, y] or alpha[x, y]:
            continue
        m[x, y] = 255
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return mask


def frame_image(art: Image.Image, motif: str = "key", palette: str | tuple[str, str] = "Ember",
                pad: int = 2, fill: RGBA | None = (0, 0, 0, 0)) -> Image.Image:
    """Put a frame around an image (a portrait frame)."""
    b = border_width(motif) + pad
    w, h = art.width + 2 * b, art.height + 2 * b
    out = frame(w, h, motif, palette, fill=fill)
    out.alpha_composite(art.convert("RGBA"), (b, b))
    return out
