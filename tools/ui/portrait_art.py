"""Anime-style pixel portraits of SLF's quest givers, 48 x 48, in the Holo frame. Original art.

Each portrait is built from layers (back hair, shoulders and clothes, neck, face, eyes, front hair, accessories).
Every layer gets the same treatment: cel shading lit from the upper left (a darker rim on its lower right, a light
rim on its upper left) and a 1 px outline in a darker tone of its own colour, so the parts read as clean pixel art.
tools/gen_portraits.py draws the nine characters with these helpers and saves them to tools/portraits/, which
tools/gen_dialogs.py puts in the dialog windows.
"""
from __future__ import annotations

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from . import placeholder_art, styles

SIZE = 48
CX = 24                                   # the face's centre line


def rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c: tuple, k: float, to=(0, 0, 0)) -> tuple:
    return tuple(int(c[i] + (to[i] - c[i]) * k) for i in range(3))


class _Filled:
    """ImageDraw on a mask, every shape filled solid unless told otherwise."""

    def __init__(self, d):
        self._d = d

    def __getattr__(self, name):
        fn = getattr(self._d, name)

        def call(*args, **kw):
            if name in ("ellipse", "polygon", "rectangle", "chord", "pieslice", "rounded_rectangle"):
                kw.setdefault("fill", 255)
            elif name in ("line", "point", "arc"):
                kw.setdefault("fill", 255)
            return fn(*args, **kw)
        return call


class Canvas:
    """Draw shapes into layers with ImageDraw-like calls; finish() shades and outlines each layer and stacks them."""

    def __init__(self):
        self.img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))

    def layer(self, color, draw, shade=0.28, light=0.22, outline=0.6, flat=False) -> None:
        """draw(d) paints the shape (any colour) into a mask; the layer is filled with `color` and shaded."""
        mask = Image.new("L", (SIZE, SIZE), 0)
        draw(_Filled(ImageDraw.Draw(mask)))
        c = rgb(color) if isinstance(color, str) else color
        lay = Image.new("RGBA", (SIZE, SIZE), c + (0,))
        lay.putalpha(mask)
        if not flat:
            # shade: inside the shape, but the pixel 2 right / 1 down is outside
            shifted = ImageChops.offset(mask, -2, -1)
            dark = ImageChops.subtract(mask, shifted)
            lay.paste(Image.new("RGBA", (SIZE, SIZE), mix(c, shade) + (255,)), (0, 0), dark)
            shifted = ImageChops.offset(mask, 1, 1)
            lit = ImageChops.subtract(mask, shifted)
            lay.paste(Image.new("RGBA", (SIZE, SIZE), mix(c, light, (255, 255, 255)) + (255,)), (0, 0), lit)
        if outline:
            grown = mask.filter(ImageFilter.MaxFilter(3))
            edge = ImageChops.subtract(grown, mask)
            ol = Image.new("RGBA", (SIZE, SIZE), mix(c, outline) + (0,))
            ol.putalpha(edge)
            self.img.alpha_composite(ol)
        self.img.alpha_composite(lay)

    def px(self, xy, color) -> None:
        self.img.putpixel(xy, (rgb(color) if isinstance(color, str) else color) + (255,))

    def line(self, pts, color, width=1) -> None:
        ImageDraw.Draw(self.img).line(pts, fill=(rgb(color) if isinstance(color, str) else color) + (255,),
                                      width=width)


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------
def shoulders(cv: Canvas, color: str, wide: int = 0) -> None:
    cv.layer(color, lambda d: d.ellipse((4 - wide, 35, 43 + wide, 62)))


def neck(cv: Canvas, skin: str) -> None:
    cv.layer(mix(rgb(skin), 0.18), lambda d: d.rectangle((20, 28, 27, 37)), outline=0.5)


def face(cv: Canvas, skin: str, jaw: int = 0) -> None:
    """jaw 0 = slender anime chin; 1-3 = broader, older or burlier."""
    def draw(d):
        d.ellipse((15 - jaw // 2, 9, 32 + jaw // 2, 28))
        d.polygon([(16 - jaw, 22), (31 + jaw, 22), (27 + jaw // 2, 30 + (jaw > 1)), (CX, 32 - jaw // 2),
                   (20 - jaw // 2, 30 + (jaw > 1))])
    cv.layer(skin, draw, shade=0.18, light=0.12, outline=0.55)
    # ears
    cv.layer(skin, lambda d: (d.rectangle((14 - jaw // 2, 18, 15 - jaw // 2, 22)),
                              d.rectangle((32 + jaw // 2, 18, 33 + jaw // 2, 22))), outline=0.55)


def eyes(cv: Canvas, iris: str, kind: str = "anime", y: int = 18) -> None:
    """anime: tall eyes with a highlight; narrow: older or stern; closed: a curved line (happy, sleepy)."""
    dark, ir, hl = (34, 24, 30), rgb(iris), (255, 255, 255)
    for x0 in (18, 26):
        if kind == "closed":
            cv.line([(x0, y + 2), (x0 + 1, y + 1), (x0 + 3, y + 1), (x0 + 4, y + 2)], dark)
            continue
        if kind == "narrow":
            cv.line([(x0, y + 1), (x0 + 4, y + 1)], dark)
            cv.px((x0 + 1, y + 2), ir)
            cv.px((x0 + 2, y + 2), dark)
            cv.px((x0 + 3, y + 2), ir)
            continue
        cv.line([(x0, y), (x0 + 4, y)], dark)                     # upper lash
        cv.px((x0 + 4, y + 1), dark)
        for yy in range(y + 1, y + 4):
            cv.px((x0 + 1, yy), ir)
            cv.px((x0 + 2, yy), mix(ir, 0.45) if yy > y + 1 else ir)
            cv.px((x0 + 3, yy), ir)
        cv.px((x0 + 2, y + 2), dark)                              # pupil
        cv.px((x0 + 1, y + 1), hl)                                # highlight
        cv.px((x0 + 3, y + 3), mix(ir, 0.5, (255, 255, 255)))


def brows(cv: Canvas, color: str, mood: str = "calm", y: int = 15) -> None:
    c = rgb(color)
    left = {"calm": [(18, y + 1), (21, y)], "worried": [(18, y), (21, y + 2)], "stern": [(18, y), (22, y + 2)],
            "raised": [(18, y), (21, y - 1)]}[mood]
    right = {"calm": [(26, y), (29, y + 1)], "worried": [(26, y + 2), (29, y)], "stern": [(25, y + 2), (29, y)],
             "raised": [(26, y - 1), (29, y)]}[mood]
    cv.line(left, mix(c, 0.35), 1)
    cv.line(right, mix(c, 0.35), 1)


def mouth(cv: Canvas, kind: str = "smile", y: int = 27) -> None:
    dark, red = (90, 40, 40), (200, 90, 90)
    if kind == "smile":
        cv.line([(22, y), (23, y + 1), (25, y + 1), (26, y)], dark)
    elif kind == "grin":
        cv.line([(21, y), (27, y)], dark)
        cv.line([(22, y + 1), (26, y + 1)], (255, 255, 255))
        cv.line([(23, y + 2), (25, y + 2)], dark)
    elif kind == "open":                                          # worried / speaking
        cv.line([(23, y), (25, y)], dark)
        cv.line([(23, y + 1), (25, y + 1)], red)
        cv.line([(23, y + 2), (25, y + 2)], dark)
    elif kind == "flat":
        cv.line([(22, y + 1), (26, y + 1)], dark)
    elif kind == "frown":
        cv.line([(22, y + 1), (23, y), (25, y), (26, y + 1)], dark)


def blush(cv: Canvas, skin: str) -> None:
    c = mix(rgb(skin), 0.25, (230, 110, 110))
    for x in (17, 18, 29, 30):
        cv.px((x, 24), c)


def nose(cv: Canvas, skin: str, big: bool = False) -> None:
    c = mix(rgb(skin), 0.3)
    cv.px((CX, 23), c)
    if big:
        cv.px((CX - 1, 24), c)
        cv.px((CX, 24), mix(rgb(skin), 0.4))
        cv.px((CX + 1, 24), c)


# ---------------------------------------------------------------------------
# The frame
# ---------------------------------------------------------------------------
def framed(cv: Canvas, accent: str) -> Image.Image:
    """The portrait on a dark Holo panel tinted with the NPC's colour, clipped to the frame, nubs on the corners."""
    st = styles.PRESETS["Holo"]
    back = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    placeholder_art.panel(back, (0, 0, SIZE - 1, SIZE - 1), st)
    a = rgb(accent)
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, alpha in ((22, 40), (16, 55), (10, 70)):                  # a soft light behind the head
        gd.ellipse((CX - r, 20 - r, CX + r, 20 + r), fill=mix(a, 0.35, (12, 24, 44)) + (alpha,))
    back.alpha_composite(glow)
    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rectangle((2, 2, SIZE - 3, SIZE - 3), fill=255)
    back.paste(cv.img, (0, 0), ImageChops.multiply(mask, cv.img.getchannel("A")))
    frame = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    placeholder_art.panel(frame, (0, 0, SIZE - 1, SIZE - 1), st)
    frame.paste(back, (0, 0), mask)
    placeholder_art.corner_nubs(frame, (0, 0, SIZE - 1, SIZE - 1), 4, st.highlight)
    return frame
