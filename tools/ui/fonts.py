"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/hud/fonts.py).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from PIL import Image

from . import vanilla as config
from .pixel_font import PIXEL_GLYPHS
from .font5x7 import CHARSET, GLYPHS, _small_caps

FILL = (255, 255, 255, 255)          # tinted by the text color in game
OUTLINE = (40, 30, 34, 255)          # stays dark (multiplied by the color)
SHADOW = (30, 24, 28, 255)
SHEET_COLS = 16


def _pixels(rows: list[str]) -> set[tuple[int, int]]:
    return {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}


def _outlined(on: set[tuple[int, int]], w: int, h: int) -> Image.Image:
    """Shape with a 1 px dark outline all round -> (w+2) x (h+2)."""
    img = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    px = img.load()
    for (x, y) in on:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                px[x + 1 + dx, y + 1 + dy] = OUTLINE
    for (x, y) in on:
        px[x + 1, y + 1] = FILL
    return img


def _chunky(ch: str) -> Image.Image:
    rows = GLYPHS[ch]
    return _outlined(_pixels(rows), len(rows[0]), 7)


def _bold(ch: str) -> Image.Image:
    rows = GLYPHS[ch]
    on = _pixels(rows)
    on |= {(x + 1, y) for (x, y) in on}               # thicken vertical strokes
    return _outlined(on, len(rows[0]) + 1, 7)


def _shadow(ch: str) -> Image.Image:
    rows = GLYPHS[ch]
    w = len(rows[0])
    on = _pixels(rows)
    img = Image.new("RGBA", (w + 1, 8), (0, 0, 0, 0))
    px = img.load()
    for (x, y) in on:
        px[x + 1, y + 1] = SHADOW
    for (x, y) in on:
        px[x, y] = FILL
    return img


# 3x5 symbols missing from pixel_font (original shapes).
_SLIM_EXTRA = {
    "%": ["#.#", "..#", ".#.", "#..", "#.#"], ",": ["...", "...", "...", ".#.", "#.."],
    "(": [".#", "#.", "#.", "#.", ".#"], ")": ["#.", ".#", ".#", ".#", "#."],
    "$": [".##", "##.", ".#.", ".##", "##."], "#": ["#.#", "###", "#.#", "###", "#.#"],
    "?": ["##.", "..#", ".#.", "...", ".#."], "<": ["..#", ".#.", "#..", ".#.", "..#"],
    ">": ["#..", ".#.", "..#", ".#.", "#.."], "=": ["...", "###", "...", "###", "..."],
    "&": [".#.", "#.#", ".#.", "#.#", ".##"],
}


def _slim_rows(ch: str) -> list[str]:
    up = ch.upper()
    if ch in _SLIM_EXTRA:
        return _SLIM_EXTRA[ch]
    if up in PIXEL_GLYPHS and up != " ":
        return list(PIXEL_GLYPHS[up])
    return _small_caps(GLYPHS[ch])[2:]                 # fallback: 5-row small caps of the 5x7 shape


def _slim(ch: str) -> Image.Image:
    rows = _slim_rows(ch)
    return _outlined(_pixels(rows), len(rows[0]), 5)


def _filled(rows: list[str]) -> Image.Image:
    """No outline, no shadow: readable when tinted dark on a bright tag."""
    img = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    px = img.load()
    for (x, y) in _pixels(rows):
        px[x, y] = FILL
    return img


def _plain(ch: str) -> Image.Image:
    return _filled(GLYPHS[ch])


def _tiny(ch: str) -> Image.Image:
    return _filled(_slim_rows(ch))


@dataclass(frozen=True)
class FontStyle:
    key: str
    label: str
    build: Callable[[str], Image.Image]
    height: int          # glyph PNG height (cell height)
    ascent: int          # vertical placement (top = title y + 7 - ascent)

    @property
    def ghost_font(self) -> str:
        return f"hud_ghost_{self.key}"


FONTS: dict[str, FontStyle] = {f.key: f for f in (
    FontStyle("chunky", "Chunky (outlined)", _chunky, 9, config.HUD_TEXT_ASCENT),
    FontStyle("bold", "Bold (thick outlined)", _bold, 9, config.HUD_TEXT_ASCENT),
    FontStyle("shadow", "Shadow (no outline)", _shadow, 8, 7),
    FontStyle("slim", "Slim (small outlined)", _slim, 7, 7),
    FontStyle("plain", "Plain (no outline)", _plain, 7, 7),
    FontStyle("tiny", "Tiny (no outline)", _tiny, 5, 5),
)}
# Minecraft rejects bitmap providers whose ascent is above their height.
assert all(f.ascent <= f.height for f in FONTS.values()), "font ascent must be <= height"
DEFAULT_FONT = "chunky"

_CACHE: dict[tuple[str, str], Image.Image] = {}


def style(key: str) -> FontStyle:
    return FONTS.get(key) or FONTS[DEFAULT_FONT]


def glyph(ch: str, font: str = DEFAULT_FONT) -> Image.Image:
    k = (style(font).key, ch)
    if k not in _CACHE:
        _CACHE[k] = style(font).build(ch)
    return _CACHE[k]


def has_glyph(ch: str) -> bool:
    return ch in GLYPHS


def char_advance(ch: str, font: str = DEFAULT_FONT) -> int:
    """Pixels the game advances for one character (bitmap glyphs: width + 1)."""
    if ch == " ":
        return config.HUD_SPACE_ADVANCE
    if ch in GLYPHS:
        return glyph(ch, font).width + 1
    return 6                                           # not in the font: missing-glyph box


def text_width(text: str, font: str = DEFAULT_FONT) -> int:
    return sum(char_advance(c, font) for c in text)


def sheet_rows() -> list[str]:
    """Character rows of a sheet ('\\0' = empty cell, skipped by the game)."""
    rows = [CHARSET[i:i + SHEET_COLS] for i in range(0, len(CHARSET), SHEET_COLS)]
    return [r.ljust(SHEET_COLS, "\0") for r in rows]


def cell_width(font: str) -> int:
    return max(glyph(c, font).width for c in CHARSET)


def text_sheet(font: str = DEFAULT_FONT, raise_px: int = 0, ghost: bool = False) -> Image.Image:
    """Font sheet. ghost = same widths but invisible (alpha 1) for the centring trick."""
    fs = style(font)
    rows = sheet_rows()
    cw, ch_h = cell_width(font), fs.height + raise_px
    img = Image.new("RGBA", (SHEET_COLS * cw, len(rows) * ch_h), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "\0":
                continue
            g = glyph(ch, font)
            if ghost:
                g = g.copy()
                g.putalpha(g.getchannel("A").point(lambda v: 1 if v else 0))
            img.paste(g, (c * cw, r * ch_h))
    return img


def sample_image(font: str, text: str = "123 Ab") -> Image.Image:
    """Small white preview of a font (used by the editor's combo boxes)."""
    img = Image.new("RGBA", (max(1, text_width(text, font)), style(font).height), (0, 0, 0, 0))
    x = 0
    for ch in text:
        if ch != " ":
            img.alpha_composite(glyph(ch, font), (x, 0))
        x += char_advance(ch, font)
    return img
