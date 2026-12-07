"""Area banner art: a Holo glass band with diamond ends, a big name over a small caption.

Ported from MCGUI Maker (mcgui_maker/banners/compose.py, the "area" kind); edit freely here. The game shows a
/title subtitle at 2x, so these pixels end up twice as big on screen.
"""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageDraw

from . import fonts
from .pills import hex_rgba

NAME_FONT, CAPTION_FONT = "bold", "slim"
HEIGHT = 30
NAME_Y, CAPTION_Y = 4, 17                 # text tops inside the banner: name on top, caption under it
RULE_Y = 14                               # the short accent line between them


@dataclass
class TextLine:
    text: str
    font: str
    color: str
    x: int
    y: int


def _diamond(img: Image.Image, cx: int, cy: int, r: int) -> None:
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(40, 120, 170, 120),
              outline=(150, 235, 255, 220))
    d.polygon([(cx, cy - r + 3), (cx + r - 3, cy), (cx, cy + r - 3), (cx - r + 3, cy)], outline=(150, 235, 255, 90))
    img.alpha_composite(layer)


def width_for(caption: str, name: str) -> int:
    return max(fonts.text_width(caption, CAPTION_FONT), fonts.text_width(name, NAME_FONT)) + 76


def area_banner(caption: str, name: str, accent: str, name_color: str, caption_color: str,
                width: int = 0) -> tuple[Image.Image, list[TextLine]]:
    w = width or width_for(caption, name)
    img = Image.new("RGBA", (w, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    fade = 34
    for x in range(w):
        k = min(1.0, min(x, w - 1 - x) / fade)       # the glass band fades out towards the ends
        for y in range(3, HEIGHT - 3):
            px[x, y] = (40, 130, 182, int(150 * k))
        for y in (1, HEIGHT - 2):
            px[x, y] = (140, 232, 255, int(230 * k))
    r = HEIGHT // 2 - 2
    _diamond(img, r + 2, HEIGHT // 2, r)
    _diamond(img, w - r - 3, HEIGHT // 2, r)
    acc = hex_rgba(accent)
    ImageDraw.Draw(img).line([(w // 2 - 20, RULE_Y), (w // 2 + 20, RULE_Y)], fill=acc[:3] + (110,))

    def centred(text: str, font: str, color: str, y: int) -> TextLine:
        return TextLine(text, font, color, max(0, (w - fonts.text_width(text, font)) // 2), y)

    return img, [centred(caption, CAPTION_FONT, caption_color, CAPTION_Y), centred(name, NAME_FONT, name_color, NAME_Y)]


def raised(img: Image.Image, raise_px: int) -> Image.Image:
    """Add raise_px transparent rows at the bottom (lets the glyph's ascent grow without passing its height)."""
    if raise_px <= 0:
        return img
    out = Image.new("RGBA", (img.width, img.height + raise_px), (0, 0, 0, 0))
    out.paste(img, (0, 0))
    return out
