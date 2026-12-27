"""The talk box at the bottom of the screen, from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/quests/talk.py, v1.12.0).
Copied and cut down to the bottom box so SLF.Mine needs no extra dependency; edit freely here.

It is drawn on the action bar with font glyphs from the resource pack, so the world and the person stay visible. The game
centers that line by its whole width; every page therefore starts and ends at a known place, with invisible steps back and
forth in between. A page is one picture (panel, frame, portrait) with text on top. tools/gen_dialogs.py makes the pages;
render() draws one the way the game does, for pictures to look at.
"""
from __future__ import annotations

import hashlib, io, json, re
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import ornate

FONT_DIR = Path(__file__).resolve().parent / "talk_fonts"
FONT_FILES = {"text": "Jersey15-Regular.ttf", "fancy": "MedievalSharp.ttf"}
FONT_NOTES = ("Jersey15-OFL.txt", "MedievalSharp-OFL.txt")
STYLES = {"text": ("text", 13), "small": ("text", 11), "name": ("fancy", 15),
          "tiny": ("text", 9), "number": ("text", 16), "big": ("text", 20), "level": ("text", 22)}      # what texts are written in: (font, size)
OVERSAMPLE = 8
SPACE = 4
NBSP = "\u00a0"

LINE_TOP = 72                    # the action bar's text starts this far above the bottom of the screen
ASCENT = 7
TILE = 200                       # widest piece of a picture (the game refuses glyphs over 256 pixels)
ART = 0xE100
AHEAD, BACK = 0xE000, 0xE010     # 13 characters each: 1/8 pixel, 1/4, ... 512
STEPS = [2.0 ** n for n in range(-3, 10)]

BODY, WHITE, SOFT, GREEN, HEAD, GOLD = "#F4ECDA", "#FFFFFF", "#A8B4C4", "#7CFF7C", "#FFE680", "#FFC83C"
PORTRAIT_BOX = (40, 52)
BOX = (340, 94)
BOX_Y = 4                        # from the bottom of the screen
ROW, ROWS = 11, 4


# ---------------------------------------------------------------------------
# Letters
# ---------------------------------------------------------------------------
@lru_cache(maxsize=None)
def letters(name: str) -> frozenset[int]:
    """The characters a font has (its cmap table)."""
    data = (FONT_DIR / FONT_FILES[name]).read_bytes()
    u16 = lambda at: int.from_bytes(data[at:at + 2], "big")
    u32 = lambda at: int.from_bytes(data[at:at + 4], "big")
    table = next(u32(12 + i * 16 + 8) for i in range(u16(4)) if data[12 + i * 16:16 + i * 16] == b"cmap")
    out: set[int] = set()
    for i in range(u16(table + 2)):
        at = table + u32(table + 4 + i * 8 + 4)
        if u16(at) == 4:
            n = u16(at + 6)
            for k in range(0, n, 2):
                end, start = u16(at + 14 + k), u16(at + 16 + n + k)
                delta, offset_at = u16(at + 16 + 2 * n + k), at + 16 + 3 * n + k
                for c in range(start, min(end, 0xFFFE) + 1):
                    glyph = c if not u16(offset_at) else u16(offset_at + u16(offset_at) + 2 * (c - start))
                    if (glyph + delta) & 0xFFFF:
                        out.add(c)
        elif u16(at) == 12:
            for k in range(u32(at + 12)):
                out.update(range(u32(at + 16 + k * 12), u32(at + 20 + k * 12) + 1))
    return frozenset(out)


def missing(text: str) -> str:
    """The characters the box can't show."""
    return "".join(dict.fromkeys(c for c in text if ord(c) not in letters("text") and c not in " \n"))


@lru_cache(maxsize=None)
def face(font: str, size: float, scale: int = OVERSAMPLE) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / FONT_FILES[font]), round(size * scale), layout_engine=ImageFont.Layout.BASIC)


def _face_for(ch: str, style: str, scale: int = OVERSAMPLE) -> ImageFont.FreeTypeFont:
    font, size = STYLES[style]
    return face(font, size, scale) if ord(ch) in letters(font) else face("text", 13 if style == "name" else size, scale)


@lru_cache(maxsize=None)
def _advance(ch: str, style: str) -> float:
    return SPACE if ch in (" ", NBSP) else _face_for(ch, style).getlength(ch) / OVERSAMPLE


def width(text: str, style: str = "text") -> float:
    return sum(_advance(c, style) for c in text)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Run:
    text: str
    color: str = BODY
    style: str = "text"

    @property
    def width(self) -> float:
        return width(self.text, self.style)


Row = list          # of Run


@dataclass
class Page:
    """One picture with text. `keys`: what jump and sneak do, written in the last row."""
    palette: str
    frame: str
    face: Image.Image | None
    texts: list[tuple[int, int, Row]] = field(default_factory=list)      # x, baseline
    size: tuple[int, int] = BOX

    @property
    def x(self) -> int:
        """Where text starts, next to the portrait."""
        return text_x(self.face, self.frame)

    @property
    def left(self) -> int:
        return -self.size[0] // 2

    @property
    def top(self) -> int:
        """From the bottom of the screen."""
        return self.size[1] + BOX_Y

    def with_keys(self, keys: list[tuple[str, str, str]]) -> "Page":
        """A copy with labels in the last row: (key, what it does, its color)."""
        light, y, x, texts = colors(self.palette)[0], self.size[1] - 12, float(self.x), list(self.texts)
        for key, text, color in keys:
            texts += [(round(x), y, [Run(key, light, "small")]), (round(x + width(key, "small") + 5), y, [Run(text, color)])]
            x += max(width(key, "small") + 5 + width(text) + 14, 104)
        return replace(self, texts=texts)


def colors(palette: str) -> tuple[str, str]:
    """(light, dark) of a palette's name or of one own color."""
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", palette):
        r, g, b = (int(palette[i:i + 2], 16) for i in (1, 3, 5))
        return palette, "#%02X%02X%02X" % (r * 45 // 100, g * 45 // 100, b * 45 // 100)
    return ornate.PALETTES[palette]


def _panel_color(palette: str) -> tuple[int, int, int, int]:
    dark = colors(palette)[1]
    return (*(8 + int(dark[i:i + 2], 16) * 14 // 100 for i in (1, 3, 5)), 246)


def text_x(img: Image.Image | None, frame: str) -> int:
    return 18 if img is None else 10 + PORTRAIT_BOX[0] + 2 * (ornate.border_width(frame) + 2) + 11


def room(img: Image.Image | None, frame: str) -> int:
    return BOX[0] - text_x(img, frame) - 16


def wrap(runs: list[Run], space: float) -> list[Row]:
    """Into rows that fit. A no-break space keeps two words together."""
    rows: list[Row] = [[]]
    x = 0.0
    for r in runs:
        for i, word in enumerate(r.text.split(" ")):
            gap = " " if i and x else ""
            if x and x + width(gap + word, r.style) > space:
                rows.append([])
                x, gap = 0.0, ""
            if gap + word:
                rows[-1].append(replace(r, text=gap + word.replace(NBSP, " ")))
                x += width(gap + word, r.style)
    return [_joined(row) for row in rows]


def _joined(row: Row) -> Row:
    out: Row = []
    for r in row:
        if out and (out[-1].color, out[-1].style) == (r.color, r.style):
            out[-1] = replace(r, text=out[-1].text + r.text)
        else:
            out.append(r)
    return out


def pages(img: Image.Image | None, title: str, color: str, rows: list[Row], palette: str, frame: str, tag: str = "") -> list[Page]:
    """The box, as many times as the rows need (four each). `tag`: a small word at the right of the title."""
    out = []
    for i in range(0, max(1, len(rows)), ROWS):
        page, part = Page(palette, frame, img), rows[i:i + ROWS]
        page.texts.append((page.x, 20, [Run(title, color, "name")]))
        if tag:
            page.texts.append((round(BOX[0] - 16 - width(tag, "small")), 19, [Run(tag, SOFT, "small")]))
        page.texts += [(page.x, 35 + n * ROW + (4 if len(part) < 3 else 0), row) for n, row in enumerate(part) if row]
        out.append(page)
    return out


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------
def art(page: Page) -> Image.Image:
    """The picture under the text, in GUI pixels."""
    w, h = page.size
    img = Image.new("RGBA", page.size)
    ImageDraw.Draw(img).rectangle((2, 2, w - 3, h - 3), fill=_panel_color(page.palette))
    img.alpha_composite(ornate.frame(w, h, page.frame, colors(page.palette)))
    if page.face is not None:
        small = ornate.frame_image(page.face, page.frame, colors(page.palette))
        img.alpha_composite(small, (10, (h - small.height) // 2))
    return img


def render(page: Page, scale: int = 3) -> Image.Image:
    """The page as the game shows it, `scale` times as large."""
    img = art(page).resize((page.size[0] * scale, page.size[1] * scale), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(img)
    for x, y, runs in page.texts:
        at = x * scale
        for r in runs:
            for ch in r.text:
                if ch != " ":
                    d.text((at, y * scale), ch, font=_face_for(ch, r.style, scale), fill=r.color, anchor="ls")
                at += _advance(ch, r.style) * scale
    return img


# ---------------------------------------------------------------------------
# For the packs
# ---------------------------------------------------------------------------
def png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def space(n: float) -> str:
    """Characters that move on by n pixels (or back)."""
    eighths, first = round(abs(n) * 8), AHEAD if n >= 0 else BACK
    return "".join(chr(first + i) for i in range(len(STEPS)) if eighths >> i & 1)


class Fonts:
    """Collects the pictures and fonts that the pages need."""

    def __init__(self, namespace: str):
        self.ns = namespace
        self.pictures: dict[str, tuple[str, int, int, Image.Image]] = {}       # hash -> characters, height, ascent, art
        self.rows: set[tuple[str, int]] = set()

    def picture(self, page: Page) -> str:
        """The characters that draw a page's picture."""
        img = art(page)
        ascent = ASCENT - LINE_TOP + page.top
        key = hashlib.sha1(img.tobytes() + repr((page.size, ascent)).encode()).hexdigest()[:12]
        if key not in self.pictures:
            first = ART + sum(len(p[0]) for p in self.pictures.values())
            tiles = -(-page.size[0] // TILE)
            self.pictures[key] = "".join(chr(first + i) for i in range(tiles)), page.size[1], ascent, img
        return self.pictures[key][0]

    def row(self, style: str, down: int) -> str:
        self.rows.add((style, down))
        return f"{self.ns}:talk/{style}_{'up' if down < 0 else 'down'}{abs(down)}"

    def component(self, page: Page) -> list:
        """The whole page as one text component."""
        out: list = [{"text": "", "shadow_color": 0}]
        middle = abs(page.left) + page.size[0] + 20
        at = 0.0

        def to(x: float) -> None:
            nonlocal at
            step = round((x - at) * 8) / 8
            if step:
                out.append({"text": space(step), "font": f"{self.ns}:talk/space"})
                at += step
        for i, ch in enumerate(self.picture(page)):
            to(middle + page.left + i * TILE)
            out.append({"text": ch, "font": f"{self.ns}:talk/art", "color": "white"})
            at += min(TILE, page.size[0] - i * TILE) + 1
        for x, y, runs in page.texts:
            to(middle + page.left + x)
            for r in runs:
                out.append({"text": r.text, "font": self.row(r.style, LINE_TOP - page.top + y - ASCENT), "color": r.color})
                at += r.width
        to(2 * middle)
        return out

    def files(self) -> dict[str, bytes]:
        """{path in the resource pack: bytes}"""
        root, out = f"assets/{self.ns}", {}

        def font(name: str, providers: list) -> None:
            out[f"{root}/font/talk/{name}.json"] = (json.dumps({"providers": providers}, indent=1) + "\n").encode()
        providers = []
        for key, (chars, height, ascent, img) in self.pictures.items():
            for i, ch in enumerate(chars):
                piece = img.crop((i * TILE, 0, min(img.width, (i + 1) * TILE), height))
                out[f"{root}/textures/font/talk/{key}_{i}.png"] = png_bytes(_full_width(piece))
                providers.append({"type": "bitmap", "file": f"{self.ns}:font/talk/{key}_{i}.png", "height": height,
                                  "ascent": ascent, "chars": [ch]})
        font("art", providers)
        font("space", [{"type": "space", "advances": {chr(first + i): sign * n for first, sign in ((AHEAD, 1), (BACK, -1))
                                                      for i, n in enumerate(STEPS)}}])
        for style, down in sorted(self.rows):
            name, size = STYLES[style]
            chain = [(name, size)] + ([("text", 13)] if name != "text" else [])
            font(f"{style}_{'up' if down < 0 else 'down'}{abs(down)}", [
                {"type": "space", "advances": {" ": SPACE}},
                *({"type": "ttf", "file": f"{self.ns}:talk/{n}.ttf", "size": s, "oversample": OVERSAMPLE, "shift": [0, down],
                   "skip": " "} for n, s in chain)])
        for name, file in FONT_FILES.items():
            out[f"{root}/font/talk/{name}.ttf"] = (FONT_DIR / file).read_bytes()
        out["font_licenses.txt"] = b"\n\n----------------------------------------\n\n".join((FONT_DIR / n).read_bytes() for n in FONT_NOTES)
        return out


def _full_width(img: Image.Image) -> Image.Image:
    """The game measures a glyph up to its last visible pixel; this one can't be seen, but it counts."""
    if img.getchannel("A").crop((img.width - 1, 0, img.width, img.height)).getbbox() is None:
        img = img.copy()
        img.putpixel((img.width - 1, img.height // 2), (0, 0, 0, 1))
    return img
