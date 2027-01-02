"""The player HUD at the bottom right: name, level, HP on an arc, MP, stamina, armour and EXP.

Vendored from MCGUI Maker's Player HUD tab (github.com/nopreeme/MCGUI-Maker, mcgui_maker/player: art.py, layout.py, shader.py),
cut down to what we use (arcade letters, pixel bars, absorption on the same arc, bottom right) and with our additions: armour, and
more colours for HP and stamina. Edit freely here.

One pixel here is one pixel of a 1920 x 1080 screen. Every letter and every step of a bar is a glyph of a font. Its four corner
pixels tell the text shader (files() below) where on the screen those corners go; the game's own text layout only has to get the
glyphs into the right order. A marked corner pixel has alpha 3 and holds: red = which corner of the screen (SIDES), green = its
height, blue = 128 plus how far to move it sideways.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFont

from .font5x7 import GLYPHS
from .talk import FONT_DIR

STEPS = 40                               # a bar has this many steps, plus empty
FIRST = 0xE100                           # the glyph of an empty bar; every further colour of a bar starts 64 later
SIDES = {"left": 73, "right": 74}
SCREEN = (1920, 1080)
ASCII = "".join(chr(c) for c in range(33, 127))
DIGITS = "0123456789"
SHIELD = "f"
SHIELD_ROWS = ("#########", "#########", "#########", "#########", "#########", ".#######.", ".#######.", "..#####..", "...###...", "....#....")
_SS, _PAD = 4, 3                         # the arc is drawn 4x bigger, then made smaller; empty pixels around pixel shapes


@dataclass(frozen=True)
class Glyph:
    image: Image.Image
    top: int                             # px from the bottom of the screen to its upper edge
    over: int                            # px of its picture left of where the letter starts
    advance: int                         # px from here to the next letter
    side: str


@dataclass(frozen=True)
class Text:
    chars: str
    middle: int                          # px from the bottom to the middle of a capital letter
    side: str
    color: str                           # which of the config's colours
    arcade: int                          # size of one pixel; 0: small blocky letters instead
    blocky: int = 3


@dataclass(frozen=True)
class Bar:
    middle: int
    side: str
    width: int
    thick: int
    tints: tuple[str, ...]               # its colours; the first is the usual one


TEXTS = {"name": Text(ASCII, 193, "right", "name", 2), "level": Text(DIGITS, 193, "right", "label", 2), "health": Text(DIGITS + "/", 109, "right", "number", 3),
         "absorb": Text(DIGITS + "+", 107, "right", "absorb", 2), "armor": Text(DIGITS, 107, "right", "label", 2), "percent": Text(DIGITS + "%", 41, "left", "number", 2)}
WORDS = {"level": Text("a", 193, "right", "label", 2), "health": Text("b", 102, "right", "label", 2), "mana": Text("c", 38, "right", "label", 0),
         "stamina": Text("d", 38, "right", "label", 0), "exp": Text("e", 41, "left", "label", 0)}       # the labels are one glyph each
BARS = {"mana": Bar(38, "right", 117, 16, ("mana",)), "stamina": Bar(38, "right", 117, 16, ("stamina", "winded", "fed")), "exp": Bar(41, "left", 189, 18, ("exp",))}
ARCS = {"arc": ("absorb",), "over": ("health", "poisoned", "withered", "frozen")}      # "arc": the frame and absorption; "over": HP on it
RADIUS, THICK = 86, 15
_ARC = dict(w=120, h=213, cx=114, cy=105, a0=106, a1=254)
_ARC_TOP = 217


def rgb(color: str) -> tuple[int, ...]: return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
def _lighter(color: str, by: int) -> tuple[int, ...]: return tuple(min(255, v + by) for v in rgb(color)) + (255,)


# ---- shapes
@lru_cache(maxsize=1)
def _arcade_font(): return ImageFont.truetype(str(FONT_DIR / "Jersey15-Regular.ttf"), 27, layout_engine=ImageFont.Layout.BASIC)       # one font pixel = one pixel


@lru_cache(maxsize=512)
def _letter(ch: str, arcade: bool) -> Image.Image:
    """The plain letter. Capital letters are 15 (arcade) or 7 (blocky) pixels high."""
    if arcade:
        font = _arcade_font(); top, box = font.getbbox("H")[1], font.getbbox(ch)
        m = Image.new("L", (max(1, box[2] - box[0]), 20), 0); d = ImageDraw.Draw(m); d.fontmode = "1"
        d.text((-box[0], -top), ch, 255, font=font)
        return m
    dots = [(x, y) for y, row in enumerate(GLYPHS[ch]) for x, c in enumerate(row) if c == "#"]; left = min(x for x, _y in dots)
    m = Image.new("L", (max(x for x, _y in dots) - left + 1, 7), 0)
    for x, y in dots: m.putpixel((x - left, y), 255)
    return m


def _around(m: Image.Image) -> Image.Image:
    out = m
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): out = ImageChops.lighter(out, ImageChops.offset(m, dx, dy))
    return out


def _pixel_layers(m: Image.Image, fill: Image.Image, dark: str, unit: int, line: str = "") -> Image.Image:
    """fill inside the shape m, a light edge if there's a line color, a dark edge that is thicker below."""
    light = _around(m); edge = _around(light) if line else light
    im = Image.new("RGBA", m.size, rgb(dark) + (0,))
    im.paste(rgb(dark) + (255,), (0, 0), ImageChops.lighter(edge, ImageChops.offset(edge, 0, 1)))
    if line: im.paste(rgb(line) + (255,), (0, 0), light)
    im.paste(fill, (0, 0), m)
    return im.resize((im.width * unit, im.height * unit), Image.NEAREST)


def _placed(im: Image.Image, top: int, over: int, advance: int, side: str) -> Glyph:
    if im.height > top: im = im.crop((0, 0, im.width, top))              # nothing below the edge of the screen
    return Glyph(im, top, over, advance, side)


@lru_cache(maxsize=1024)
def _text(text: str, t: Text, color: str, dark: str) -> Glyph:
    arcade = t.arcade > 0; unit = t.arcade or t.blocky; letters = [_letter(c, arcade) for c in text]; cap = 15 if arcade else 7
    lean = (cap - 1) // 4 if arcade else 0; wide = sum(m.width for m in letters) + 2 * (len(letters) - 1)
    full = Image.new("L", (wide + lean + 2 * _PAD, letters[0].height + 2 * _PAD), 0); x = _PAD
    for m in letters:
        for y in range(m.height): full.paste(m.crop((0, y, m.width, y + 1)), (x + max(0, lean - y // 4), _PAD + y))
        x += m.width + 2
    fill = Image.new("RGBA", full.size, rgb(color) + (255,)); fill.paste(_lighter(color, 50), (0, 0, full.width, _PAD + cap // 2))
    return _placed(_pixel_layers(full, fill, dark, unit), t.middle + round((cap / 2 + _PAD) * unit), _PAD * unit, (wide + 2) * unit + 1, t.side)


@lru_cache(maxsize=2)
def _shield(color: str, dark: str) -> Glyph:
    m = Image.new("L", (len(SHIELD_ROWS[0]) + 2 * _PAD, len(SHIELD_ROWS) + 2 * _PAD), 0); unit = 3
    for y, row in enumerate(SHIELD_ROWS):
        for x, c in enumerate(row): m.putpixel((_PAD + x, _PAD + y), 255 * (c == "#"))
    fill = Image.new("RGBA", m.size, rgb(color) + (255,)); fill.paste(_lighter(color, 50), (0, 0, m.width // 2, m.height))
    im = _pixel_layers(m, fill, dark, unit)
    return _placed(im, 107 + im.height // 2, _PAD * unit, len(SHIELD_ROWS[0]) * unit + 1, "right")


@lru_cache(maxsize=512)
def _bar(b: Bar, step: int, color: str, track: str, line: str, dark: str) -> Glyph:
    w, h = round(b.width / 3), round(b.thick / 3); m = Image.new("L", (w + 2 * _PAD, h + 2 * _PAD), 0); d = ImageDraw.Draw(m)
    d.rectangle((_PAD + 1, _PAD, _PAD + w - 2, _PAD + h - 1), fill=255); d.rectangle((_PAD, _PAD + 1, _PAD + w - 1, _PAD + h - 2), fill=255)
    fill = Image.new("RGBA", m.size, rgb(track) + (255,))
    if step:
        end = _PAD + max(1, round(w * step / STEPS)); fill.paste(rgb(color) + (255,), (0, 0, end, m.height)); fill.paste(_lighter(color, 42), (0, 0, end, _PAD + b.thick // 9))
    im = _pixel_layers(m, fill, dark, 3, line)
    return _placed(im, round(b.middle + im.height / 2), _PAD * 3, im.width + 1, b.side)


@lru_cache(maxsize=1)
def _arc_shape() -> Image.Image:
    a = _ARC; m = Image.new("L", (a["w"] * _SS, a["h"] * _SS), 0); d, q = ImageDraw.Draw(m), THICK * _SS / 2
    for k in range(301):
        t = math.radians(a["a0"] + (a["a1"] - a["a0"]) * k / 300); x, y = (a["cx"] + RADIUS * math.cos(t)) * _SS, (a["cy"] - RADIUS * math.sin(t)) * _SS
        d.ellipse((x - q, y - q, x + q, y + q), fill=255)
    return m


def _arc_part(step: int) -> Image.Image:
    """Which part of the arc is filled, from its lower end."""
    a = _ARC; m = Image.new("L", (a["w"] * _SS, a["h"] * _SS), 255 if step == STEPS else 0)
    if 0 < step < STEPS:
        cut, end = a["a1"] - (a["a1"] - a["a0"]) * step / STEPS, a["a1"] + 14; points = [(a["cx"] * _SS, a["cy"] * _SS)]
        for k in range(61):
            t = math.radians(cut + (end - cut) * k / 60); points.append(((a["cx"] + 200 * math.cos(t)) * _SS, (a["cy"] - 200 * math.sin(t)) * _SS))
        ImageDraw.Draw(m).polygon(points, fill=255)
    return m


@lru_cache(maxsize=512)
def _arc(step: int, framed: bool, color: str, track: str, line: str, dark: str) -> Glyph:
    size = _ARC["w"] // 3, _ARC["h"] // 3; part = _arc_part(step)
    fill = Image.new("RGBA", part.size, rgb(track) + (255,)); fill.paste(rgb(color) + (255,), (0, 0), part); fill = fill.resize(size, Image.NEAREST)
    shape = _arc_shape().resize(size, Image.BOX).point(lambda v: 255 * (v > 127))
    if framed: im = _pixel_layers(shape, fill, dark, 3, line)
    else: fill.putalpha(ImageChops.multiply(shape, part.resize(size, Image.NEAREST))); im = fill.resize((size[0] * 3, size[1] * 3), Image.NEAREST)
    return _placed(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), _ARC_TOP, 0, im.width + 1, "right")       # open towards the middle of the screen


# ---- fonts: what the game needs to know about the glyphs
def bar_char(font: str, tint: str, step: int) -> str: return chr(FIRST + 64 * (ARCS[font] if font in ARCS else BARS[font].tints).index(tint) + step)


def glyphs(cfg: dict, font: str) -> dict[str, Glyph]:
    c = cfg["colors"]
    if font == "shield": return {SHIELD: _shield(c["label"], c["dark"])}
    if font.startswith("word_"): t = WORDS[font[5:]]; return {t.chars: _text(cfg["labels"][font[5:]], t, c[t.color], c["dark"])}
    if font in TEXTS: t = TEXTS[font]; return {ch: _text(ch, t, c[t.color], c["dark"]) for ch in t.chars}
    if font in ARCS: return {bar_char(font, t, i): _arc(i, font == "arc", c[t], c["track"], c["line"], c["dark"]) for t in ARCS[font] for i in range(STEPS + 1)}
    return {bar_char(font, t, i): _bar(BARS[font], i, c[t], c["track"], c["line"], c["dark"]) for t in BARS[font].tints for i in range(STEPS + 1)}


FONTS = (*ARCS, *TEXTS, *BARS, *(f"word_{k}" for k in WORDS), "shield")


@dataclass(frozen=True)
class Sheet:
    """Glyphs of one height, in equal cells. Each has its own drawn height, which sets how far the text moves on."""
    image: Image.Image
    rows: list[str]
    heights: dict[str, int]


@dataclass(frozen=True)
class Font:
    sheets: list[Sheet]
    advances: dict[str, int]                 # as the game works them out


def make_font(cfg: dict, font: str) -> Font:
    by_height: dict[int, dict[str, Glyph]] = {}
    for ch, g in glyphs(cfg, font).items(): by_height.setdefault(g.image.height, {})[ch] = g
    sheets, advances = [], {}
    for h, group in sorted(by_height.items()):
        w = max(g.image.width for g in group.values()); cols = max(1, min(len(group), 2048 // w, 16)); chars = list(group)
        rows = ["".join(chars[i:i + cols]).ljust(cols, "\0") for i in range(0, len(chars), cols)]; image, heights = Image.new("RGBA", (w * cols, h * len(rows))), {}
        for i, ch in enumerate(chars):
            g = group[ch]; cell = Image.new("RGBA", (w, h)); cell.paste(g.image, (0, 0))
            drawn = heights[ch] = max(1, min(h, round((g.advance - 1) / w * h))); advances[ch] = int(0.5 + w * drawn / h) + 1        # the game: scaled width + 1
            right = w - w * drawn / h - g.over
            for x, y, down, across in ((0, 0, 0, -g.over), (0, h - 1, h, -g.over), (w - 1, 0, 0, right), (w - 1, h - 1, h, right)):
                cell.putpixel((x, y), (SIDES[g.side], g.top - down, 128 + round(across), 3))
            image.paste(cell, (i % cols * w, i // cols * h))
        sheets.append(Sheet(image, rows, heights))
    return Font(sheets, advances)


# ---- where everything goes
@dataclass(frozen=True)
class Part:
    font: str
    kind: str                 # text: value is the text; name; number: value is a scoreboard objective; bar: value is a key of storage slf:hud f; space: its width
    value: str | int = ""


@dataclass(frozen=True)
class Run:
    """Things next to each other. x: px from the left edge of the screen, or (negative) from its right edge."""
    x: int
    parts: tuple[Part, ...]
    ends: bool = False                       # x is where they end, however long they are


def runs() -> dict[str, Run]:
    """What can be on the screen; the data pack picks from these. "hp" plus "_a" (absorption) and "_d" (armour); "_new" is for players without a class."""
    def word(k): return Part(f"word_{k}", "text", WORDS[k].chars)
    def space(n): return Part("", "space", n)
    def end(x, *parts): return Run(-x, parts, True)
    out = {"arc": end(14, Part("arc", "bar", "gold")), "over": end(14, Part("over", "bar", "hp")), "name_new": end(132, Part("name", "name")),
           "name": end(132, Part("name", "name"), space(14), word("level"), space(6), Part("level", "number", "slf.level"))}
    for a in (False, True):
        for d in (False, True):
            out["hp" + "_a" * a + "_d" * d] = end(92, *((Part("shield", "text", SHIELD), space(6), Part("armor", "number", "slf.ui.armor"), space(14)) if d else ()), word("health"), space(8),
                Part("health", "number", "slf.ui.hp"), Part("health", "text", "/"), Part("health", "number", "slf.ui.hp_max"), *((space(8), Part("absorb", "text", "+"), Part("absorb", "number", "slf.ui.abs")) if a else ()))
    stm = word("stamina"), space(12), Part("stamina", "bar", "stm")
    out |= {"small_new": end(122, *stm), "small": end(122, word("mana"), space(12), Part("mana", "bar", "mp"), space(22), *stm)}
    return out | {"exp_word": Run(36, (word("exp"),)), "exp_bar": Run(36 + 70, (Part("exp", "bar", "exp"),)), "exp_number": Run(36 + 70 + 189 + 16, (Part("percent", "number", "slf.ui.exp"), Part("percent", "text", "%")))}


def component(fonts: dict[str, Font], run: Run, shift) -> dict:
    """One run as text whose total width is 0. Everything of a changing width is repeated in a font that goes back by the same amount."""
    out, at = [], 0

    def go(px: int) -> None:
        nonlocal at
        if px: out.append({"text": shift(px), "font": "slf:hud"}); at += px

    def live(p: Part) -> dict: return {"selector": "@s"} if p.kind == "name" else {"score": {"name": "@s", "objective": p.value}}
    back = [{**live(p), "font": f"slf:player_hud/{p.font}_back"} for p in run.parts if p.kind in ("name", "number")]
    width = lambda p: p.value if p.kind == "space" else fonts[p.font].advances[chr(FIRST)] if p.kind == "bar" else sum(fonts[p.font].advances[c] for c in p.value) if p.kind == "text" else 0  # noqa: E731
    go(run.x - (sum(map(width, run.parts)) if run.ends else 0)); out += back if run.ends else []
    for p in run.parts:
        if p.kind == "space": go(p.value); continue
        out.append({**({"text": p.value} if p.kind == "text" else {"nbt": f"f.{p.value}", "storage": "slf:hud"} if p.kind == "bar" else live(p)), "font": f"slf:player_hud/{p.font}"}); at += width(p)
    out += [] if run.ends else back; go(-at)
    return {"text": "", "extra": out}


# ---- a picture of it, as the shader draws it
def render(cfg: dict, show: list[str], values: dict, name: str = "Steve") -> Image.Image:
    """The HUD on an empty 1920 x 1080 screen. values: objective -> number, and for a bar its key -> (tint, step)."""
    out, table, k = Image.new("RGBA", SCREEN), runs(), cfg["size"] / 100
    for key in show:
        run = table[key]; x, drawn = run.x, []
        for p in run.parts:
            if p.kind == "space": x += p.value; continue
            g = glyphs(cfg, p.font)
            for ch in name if p.kind == "name" else str(values[p.value]) if p.kind == "number" else bar_char(p.font, *values[p.value]) if p.kind == "bar" else p.value:
                drawn.append((g[ch], x - g[ch].over)); x += g[ch].advance
        for g, left in drawn:
            left = (left - (x - run.x if run.ends else 0)) * k + (SCREEN[0] if g.side == "right" else 0); im = g.image if k == 1 else g.image.resize((round(g.image.width * k), round(g.image.height * k)), Image.LANCZOS)
            layer = Image.new("RGBA", SCREEN); layer.paste(im, (round(left), round(SCREEN[1] - g.top * k))); out.alpha_composite(layer)
    return out


# ---- the shader: Minecraft's own text drawing, plus "a glyph with marked corners goes where its corners say"
_VERTEX = """#version 330

// Made with MCGUI Maker. In the world this is Minecraft's normal text; on the screen, glyphs with marked corners are
// moved to their place in the player HUD, and Minecraft's own level number (green with a black edge, above the hotbar) is left out.
#if defined(IS_GUI) || defined(IS_SEE_THROUGH)
#define FLAT_TEXT
#endif

#ifndef FLAT_TEXT
#moj_import <minecraft:fog.glsl>
#moj_import <minecraft:sample_lightmap.glsl>
#endif
#moj_import <minecraft:dynamictransforms.glsl>
#moj_import <minecraft:projection.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;

#ifndef FLAT_TEXT
in ivec2 UV2;
uniform sampler2D Sampler2;
out float sphericalVertexDistance;
out float cylindricalVertexDistance;
#endif

#ifdef IS_GUI
uniform sampler2D Sampler0;
flat out int hudGlyph;
#endif

out vec4 vertexColor;
out vec2 texCoord0;

void main() {
    texCoord0 = UV0;
    vertexColor = Color;
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);

#ifndef FLAT_TEXT
    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);
    vertexColor *= sample_lightmap(Sampler2, UV2);
#endif

#ifdef IS_GUI
    hudGlyph = 0;
    ivec4 mark = ivec4(round(texelFetch(Sampler0, ivec2(floor(UV0 * vec2(textureSize(Sampler0, 0)))), 0) * 255.0));
    vec2 gui = vec2(2.0 / ProjMat[0][0], abs(2.0 / ProjMat[1][1]));
    float middle = floor(ceil(gui.x - 0.01) / 2.0);
    if (mark.a == 3 && (mark.r == @LEFT@ || mark.r == @RIGHT@)) {
        hudGlyph = 1;
        float size = min(gui.y / 1080.0, gui.x / 1500.0) * @SIZE@;
        float x = (Position.x - middle + float(mark.b - 128)) * size + (mark.r == @RIGHT@ ? gui.x : 0.0);
        float y = gui.y - float(mark.g) * size;
        gl_Position = ProjMat * ModelViewMat * vec4(x, y, Position.z, 1.0);
        vertexColor = vec4(1.0, 1.0, 1.0, Color.a);
    } else if (abs(Position.x - middle) < 24.0 && Position.y > gui.y - 38.0 && Position.y < gui.y - 22.0
               && (distance(Color.rgb, vec3(128.0, 255.0, 32.0) / 255.0) < 0.01 || Color.rgb == vec3(0.0))) {
        gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    }
#endif
}
"""
_FRAGMENT = """#version 330

// Made with MCGUI Maker: Minecraft's normal text, but the letters of the Player HUD are smoothed when they are scaled.
#if defined(IS_GUI) || defined(IS_SEE_THROUGH)
#define FLAT_TEXT
#endif

#ifndef FLAT_TEXT
#moj_import <minecraft:fog.glsl>
#endif
#moj_import <minecraft:dynamictransforms.glsl>

uniform sampler2D Sampler0;

#ifndef FLAT_TEXT
in float sphericalVertexDistance;
in float cylindricalVertexDistance;
#endif

in vec4 vertexColor;
in vec2 texCoord0;

out vec4 fragColor;

#ifdef IS_GUI
flat in int hudGlyph;

vec4 between(vec2 uv) {
    vec2 at = uv * vec2(textureSize(Sampler0, 0)) - 0.5;
    ivec2 i = ivec2(floor(at));
    vec2 k = at - floor(at);
    vec4 a = texelFetch(Sampler0, i, 0), b = texelFetch(Sampler0, i + ivec2(1, 0), 0);
    vec4 c = texelFetch(Sampler0, i + ivec2(0, 1), 0), d = texelFetch(Sampler0, i + ivec2(1, 1), 0);
    a.rgb *= a.a; b.rgb *= b.a; c.rgb *= c.a; d.rgb *= d.a;
    return mix(mix(a, b, k.x), mix(c, d, k.x), k.y);
}

vec4 hudColor() {
    vec2 dx = dFdx(texCoord0) * 0.25, dy = dFdy(texCoord0) * 0.25;
    vec4 c = 4.0 * length(dx * vec2(textureSize(Sampler0, 0))) < 1.3 ? between(texCoord0)
        : 0.25 * (between(texCoord0 + dx + dy) + between(texCoord0 - dx + dy) + between(texCoord0 + dx - dy)
                  + between(texCoord0 - dx - dy));
    return c.a > 0.0 ? vec4(c.rgb / c.a, c.a) : vec4(0.0);
}
#endif

void main() {
    vec4 color = texture(Sampler0, texCoord0);
#ifdef IS_GRAYSCALE
    color = color.rrrr;
#endif
#ifdef IS_GUI
    if (hudGlyph == 1) {
        color = hudColor();
    }
#endif
    color *= vertexColor;
#ifndef IS_SEE_THROUGH
    color *= ColorModulator;
#endif
    if (color.a < 0.1) {
        discard;
    }
#ifdef IS_SEE_THROUGH
    color *= ColorModulator;
#endif
#ifndef FLAT_TEXT
    color = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart,
                      FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
#endif
    fragColor = color;
}
"""


def shader_files(cfg: dict) -> dict[str, bytes]:
    vertex = _VERTEX
    for key, value in (("LEFT", SIDES["left"]), ("RIGHT", SIDES["right"]), ("SIZE", f"{cfg['size'] / 100:.2f}")): vertex = vertex.replace(f"@{key}@", str(value))
    return {"assets/minecraft/shaders/core/text.vsh": vertex.encode(), "assets/minecraft/shaders/core/text.fsh": _FRAGMENT.encode()}
