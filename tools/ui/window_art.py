"""The Holo panel behind dialog windows (the status window, the launcher, quest-giver dialogs).

Vanilla can't put a background behind a dialog's text, but a font glyph can: the first line of a window's body is
this panel glyph, drawn first and much taller than its line, so the text and buttons that follow sit on it. The game
clips it to the body's area (it ends where the buttons begin, which reads as a card with the buttons as its base).
The game drops glyphs over 256 px, so the 300 px wide panel is two slices drawn edge to edge. Original art.
"""
from __future__ import annotations

import io, json

from PIL import Image, ImageDraw

FONT = "slf:window"
SLICES = ("", "")
BACK_1 = ""                    # a -1 px space: each slice's advance is its width + 1
WIDTH, HEIGHT = 300, 256
ASCENT = 12                          # the panel starts 5 px above its line


def panel_image() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    cut = 5
    for y in range(HEIGHT):
        t = y / HEIGHT
        fill = (int(12 - 6 * t), int(24 - 10 * t), int(44 - 18 * t), 232)
        inset = max(0, cut - y)                                  # cut top corners
        for x in range(inset, WIDTH - inset):
            px[x, y] = fill
    d = ImageDraw.Draw(img)
    edge, faint, bright = (90, 210, 250, 255), (70, 160, 210, 90), (205, 248, 255, 255)
    # outer edge: top with cut corners, then the sides down to the bottom (the game clips the bottom away)
    d.line([(cut, 0), (WIDTH - 1 - cut, 0)], fill=edge)
    d.line([(0, cut), (cut, 0)], fill=edge)
    d.line([(WIDTH - 1 - cut, 0), (WIDTH - 1, cut)], fill=edge)
    d.line([(0, cut), (0, HEIGHT - 1)], fill=edge)
    d.line([(WIDTH - 1, cut), (WIDTH - 1, HEIGHT - 1)], fill=edge)
    # a faint inner line
    d.line([(cut + 2, 2), (WIDTH - 3 - cut, 2)], fill=faint)
    d.line([(2, cut + 2), (2, HEIGHT - 1)], fill=faint)
    d.line([(WIDTH - 3, cut + 2), (WIDTH - 3, HEIGHT - 1)], fill=faint)
    # corner brackets and a bright accent in the middle of the top edge
    for x0, sx in ((0, 1), (WIDTH - 1, -1)):
        d.line([(x0, cut), (x0, cut + 14)], fill=bright)
        d.line([(x0 + sx * cut, 0), (x0 + sx * (cut + 14), 0)], fill=bright)
    d.line([(WIDTH // 2 - 30, 0), (WIDTH // 2 + 30, 0)], fill=bright)
    d.line([(WIDTH // 2 - 22, 1), (WIDTH // 2 + 22, 1)], fill=(140, 232, 255, 200))
    return img


def _png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def resource_files(assets) -> dict:
    """{path: bytes} for the font and its two slices, under resource_pack/assets."""
    img = panel_image()
    half = WIDTH // len(SLICES)
    out, providers = {}, []
    for i, ch in enumerate(SLICES):
        out[assets / "slf" / "textures" / "font" / "window" / f"panel_{i}.png"] = _png(
            img.crop((i * half, 0, (i + 1) * half, HEIGHT)))
        providers.append({"type": "bitmap", "file": f"slf:font/window/panel_{i}.png", "height": HEIGHT,
                          "ascent": ASCENT, "chars": [ch]})
    providers.append({"type": "space", "advances": {BACK_1: -1}})
    out[assets / "slf" / "font" / "window.json"] = (json.dumps({"providers": providers}, indent=2) + "\n").encode()
    return out


def message() -> dict:
    """The body element to put first in a dialog: the panel, as wide as the window."""
    return {"type": "minecraft:plain_message", "width": WIDTH + 20,
            "contents": ["", {"text": SLICES[0] + BACK_1 + SLICES[1], "font": FONT, "color": "white"}]}
