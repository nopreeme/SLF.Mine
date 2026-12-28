"""Doors, wall lamps, signs, awnings and flower crates for the house fronts of Thirdrema (tools/world/townhouse.py puts them up).

    python tools/gen_town.py

The two doors are the looks of the waxed oxidized and the waxed exposed copper door, which in the game look just like the ones without wax: they open by hand. In the same way the waxed exposed and
waxed weathered cut copper (with stairs and slab) are orange and blue roof tiles, and the plain waxed exposed and weathered copper the rock of the cliffs.
The rest are models an item display shows (slf:town/<name>), 16 units to a block: the block in front of the wall, with the wall at z = 0.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import block_art as A  # noqa: E402
from png_out import save_png  # noqa: E402

RP = ROOT / "resource_pack" / "assets"; N = 32
DOORS = {"waxed_oxidized_copper_door": ("green_door", "Green Town Door"), "waxed_exposed_copper_door": ("arched_door", "Arched Town Door")}
ROOFS = {"waxed_exposed_cut_copper": ("orange_tiles", "Orange Tile", A.ORANGE), "waxed_weathered_cut_copper": ("blue_tiles", "Blue Tile", A.pal("#2c4a72", "#3d6394", "#5480b2", "#739ecb", "#9abfdf"))}
ROCKS = {"waxed_exposed_copper": ("tan_cliff", "Tan Cliff Rock", A.pal("#7d6a58", "#9b8671", "#b5a189", "#c8b69d", "#d8c9b2")), "waxed_weathered_copper": ("pale_cliff", "Pale Cliff Rock", A.pal("#6b7378", "#879094", "#a0a9ab", "#b6bebd", "#cbd1ce"))}
BLOOMS = {"waxed_oxidized_copper": ("violet_bark", "Violet Blossom Bark", ("#7a4be0", "#5a32c0", "#9a6cf0", "#4a58d8")), "waxed_chiseled_copper": ("teal_bark", "Teal Blossom Bark", ("#2fd0c0", "#1fa8a8", "#58e8c8", "#3a9ae0")),
          "waxed_exposed_chiseled_copper": ("pink_bark", "Pink Blossom Bark", ("#f0508c", "#e83a5a", "#ff86b4", "#d0409c")), "waxed_weathered_chiseled_copper": ("gold_bark", "Golden Blossom Bark", ("#f4d23c", "#f0a030", "#c8e040", "#ffe880"))}          # the Prismatic Forest Grotto
CAP = A.pal("#a8648e", "#cf86ae", "#eaa8c8", "#f8c8dc", "#ffe6f0")
IRON = A.pal("#15161b", "#24262d", "#363a43", "#4d525d", "#6a707c"); LAMP = A.pal("#9ab4b8", "#bcd6d6", "#d9ecea", "#f0faf6", "#ffffff"); CRATE = A.pal("#33230f", "#4c3619", "#694c26", "#866336", "#a17c49"); LEAF = A.pal("#1d4a2a", "#2c6a3a", "#3d8a4a", "#58a85c", "#83c874")
RIM = A.pal("#6f6a62", "#8b867c", "#a5a095", "#bdb8ac", "#d2cdc0"); CLOTH = {"red": A.pal("#7a2230", "#9c3040", "#bd4553", "#d46a70", "#e59290"), "green": A.pal("#1f4a38", "#2d6a4f", "#418a69", "#64a987", "#92c8aa")}
INK = {".": None, "k": "#33343c", "r": "#a83238", "g": "#3a8a58", "b": "#3f6ea8", "y": "#d9a93c", "w": "#8a94a4", "n": "#7a5230", "p": "#8a5bb0"}
ICONS = {                                                      # eleven dots a side
    "petal": "rrr.....www|rrrrr.wwwww|rrrrr.wwwww|.rrrr.wwww.|.rrrr.wwww.|...........|.wwww.rrrr.|.wwww.rrrr.|wwwww.rrrrr|wwwww.rrrrr|www.....rrr",
    "bed": "...........|...........|n..........|n..........|nwww.......|nwwwrrrrrr.|nrrrrrrrrrn|nrrrrrrrrrn|nnnnnnnnnnn|n.........n|n.........n",
    "map": "nnn.....nnn|nyynnnnnyyn|nyyyyyyyyyn|nyygyyyyryn|nyggyyyyyyn|nygyyybbyyn|nyyyybbbyyn|nyyyyybyyyn|nyyyyyyyyyn|nyynnnnnyyn|nnn.....nnn",
    "potion": "....nnn....|....nnn....|....w.w....|....w.w....|...w...w...|..w.....w..|.wpppppppw.|.wpppppppw.|.wpppppppw.|..wpppppw..|...wwwww...",
    "shield": "kkkkkkkkkkk|kbbbbybbbbk|kbbbbybbbbk|kbbbbybbbbk|kyyyyyyyyyk|kbbbbybbbbk|kbbbbybbbbk|.kbbbybbbk.|..kbbybbk..|...kbybk...|....kkk....",
    "apple": "......gg...|.....ggg...|.....n.....|..rrrnrrr..|.rrrrrrrrr.|.r.rrrrrrr.|.r.rrrrrrr.|.rrrrrrrrr.|.rrrrrrrrr.|..rrrrrrr..|...rr.rr...",
    "sword": ".........ww|........www|.......www.|......www..|.....www...|.n..www....|.nnwww.....|..nnw......|..nnn......|.nn.nn.....|nn.........",
    "helmet": "....rrr....|...rrrrr...|..wwwrwww..|.wwwwwwwww.|.wwwwwwwww.|.wkkkwkkkw.|.wwwwwwwww.|.wwwkwkwww.|.www...www.|.ww.....ww.|...........",
    "flower": "....ppp....|...ppppp...|.pp.pyp.pp.|ppppyyypppp|.pp.pyp.pp.|...ppppp...|....pgp....|.gg..g..gg.|..gg.g.gg..|...ggggg...|.....g.....",
    "cup": "...w..w....|....w..w...|...w..w....|...........|.kkkkkkkk..|.knnnnnnkkk|.kwwwwwwk.k|.kwwwwwwkkk|..kwwwwk...|...kkkk....|.kkkkkkkk..",
    "gem": "...........|...........|..bbbbbbb..|.bwbwwwbwb.|bbbbbbbbbbb|.bbwbbbwbb.|..bbwbwbb..|...bbwbb...|....bbb....|.....b.....|...........",
    "notice": "wwwwwwwwww.|...........|wwwwwwwwwww|...........|www...r.r..|w.w..rrrrr.|www...rrr..|.......r...|...........|..gggggggg.|..........."}


def planks(p, seed=1):
    y, x = np.mgrid[0:N, 0:N]; r = np.random.default_rng(seed); k = np.full((N, N), 2.0); k[:, x[0] % 8 == 0] = 0.4; k[:, x[0] % 8 == 1] = 3
    for _ in range(12): a, b, c = r.integers(N), r.integers(4, 12), r.integers(N); k[(a + np.arange(b)) % N, c] -= 0.9
    return A.paint(p, k)


def green_door(top):
    y, x = np.mgrid[0:N, 0:N]; k = np.full((N, N), 2.0); k[:, :1] = k[:, -1:] = 0; k[:, 1] = 3.4; k[:, 30] = 1; out = A.paint(A.GREEN, k)
    if top:
        g = np.where((x + y) % 24 < 5, 3.4, 2.2); glass = A.paint(A.pal("#3c4a2a", "#58683a", "#7c8a4c", "#a3ac66", "#c9cf90"), g); m = (x > 5) & (x < 26) & (y > 4) & (y < 29); out[m] = glass[m]
        for v in (12, 19): out[5:29, v] = A.CHALK[3]
        for v in (12, 20): out[v, 6:26] = A.CHALK[3]
        out[4, 5:27] = out[29, 5:27] = A.GREEN[0]; out[4:30, 5] = out[4:30, 26] = A.GREEN[0]; out[0] = A.GREEN[4]
    else:
        for a, b in ((3, 14), (17, 28)):
            out[a:b, 5:27] = A.GREEN[1]; out[a, 5:27] = A.GREEN[0]; out[b, 5:27] = A.GREEN[4]; out[a + 2:b - 1, 7:25] = A.GREEN[3]; out[a + 2, 7:25] = A.GREEN[4]
        out[1:4, 26:30] = A.OCHRE[3]; out[31] = A.GREEN[0]
    return out


def arched_door(top):
    y, x = np.mgrid[0:N, 0:N]; out = planks(A.OAK, 4)
    for v in ((22, 25) if top else (8, 11)): out[v:v + 3, 2:30] = IRON[2]; out[v, 2:30] = IRON[4]
    if not top: out[2:6, 25:28] = A.OCHRE[3]; out[3:5, 26] = A.OCHRE[0]
    if top:
        q = np.hypot(x - 15.5, y - 16); out[(q > 13.5) & (y < 16)] = A.OAK[0]; out[(q > 15.5) & (y < 16)] = RIM[2]; out[(q > 15.5) & (q < 16.8) & (y < 16)] = RIM[3]
    out[:, 0] = out[:, 31] = A.OAK[0]; return out


def rgba(a, m=None): return Image.fromarray(np.dstack([a, np.full((N, N), 255, np.uint8) if m is None else m.astype(np.uint8) * 255]), "RGBA")


def greens(colours, seed):
    """Dense leaves with flowers, ragged along the top."""
    r = np.random.default_rng(seed); k = np.full((N, N), 1.0); hole = np.zeros((N, N), bool)
    for _ in range(150): x, y, v = r.integers(N), r.integers(N), r.choice((0, 1.6, 2.4, 3, 4)); k[y, x] = v; k[y, (x + 1) % N] = v; k[(y + 1) % N, x] = max(v - 1, 0)
    out = A.paint(LEAF, k)
    for x in range(N): hole[:r.integers(0, 5), x] = True
    for i in range(16):
        c = np.array([int(colours[i % len(colours)][j:j + 2], 16) for j in (1, 3, 5)]); x, y = r.integers(1, N - 3), r.integers(3, N - 6); out[y:y + 3, x:x + 3] = np.clip(c * 0.85, 0, 255); out[y:y + 2, x:x + 2] = c; hole[y:y + 3, x:x + 3] = False
    return rgba(out, ~hole)


def board(icon):
    out = np.zeros((N, N, 3), np.uint8); out[:] = (232, 233, 230); out[:2] = out[-2:] = out[:, :2] = out[:, -2:] = A.CHALK[0]; out[2, 2:-2] = out[2:-2, 2] = (196, 199, 200)
    for y, row in enumerate(ICONS[icon].split("|")):
        for x, c in enumerate(row):
            if INK[c]: out[5 + 2 * y:7 + 2 * y, 5 + 2 * x:7 + 2 * x] = [int(INK[c][i:i + 2], 16) for i in (1, 3, 5)]
    return rgba(out)


def awning(p):
    y, x = np.mgrid[0:N, 0:N]; k = np.where(x % 16 < 8, 2.0, 3.4) - (y % 16 == 15) * 0.4; return rgba(A.paint(p, k))
def scallop(p): y, x = np.mgrid[0:N, 0:N]; return rgba(A.paint(p, np.where(x % 16 < 8, 1.4, 3.0)), y < 7 + 4 * np.sin(np.pi * ((x % 8) + 0.5) / 8))


def box(a, b, tex, uv=None, turn=None, faces="north east south west up down"):
    """One cuboid; its picture goes on by place, so that what lies side by side fits together."""
    a, b = list(map(float, a)), list(map(float, b)); clip = lambda *q: [min(16, max(0, v)) for v in q]
    own = {"north": clip(16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]), "south": clip(a[0], 16 - b[1], b[0], 16 - a[1]), "west": clip(a[2], 16 - b[1], b[2], 16 - a[1]), "east": clip(16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]), "up": clip(a[0], a[2], b[0], b[2]), "down": clip(a[0], 16 - b[2], b[0], 16 - a[2])}
    e = {"from": a, "to": b, "faces": {s: {"texture": f"#{tex}", "uv": (uv or {}).get(s, own[s])} for s in faces.split()}}
    if turn: e["rotation"] = turn
    return e


ALL = "north east south west up".split(); FULL = {s: [0, 0, 16, 16] for s in ALL}
def crate(x0, x1, y0, y1, z1, tex): return [box((x0, y0, 0.5), (x1, y1, z1), "crate", {s: [0, 0, 16, 2 * (y1 - y0)] for s in ("north", "south", "east", "west")})] + [box(a, b, tex, FULL) for a, b in (((x0 + 0.3, y1 - 1, 0.8), (x1 - 0.3, y1 + 5, z1 - 0.3)), ((x0 + 2, y1 + 2, 2), (x1 - 2, y1 + 7.5, z1 - 1.5)))]
def slope(): return {"origin": [8, 15, 0], "axis": "x", "angle": 22.5}


def giant(c):
    """A flower as wide as a door is high, when it is shown four times as large: five petals round a cup."""
    P = [box((5, 1, 0), (11, 1.6, 7), "petal", FULL, {"origin": [8, 1, 8], "axis": "x", "angle": -45}), box((5, 1, 9), (11, 1.6, 16), "petal", FULL, {"origin": [8, 1, 8], "axis": "x", "angle": 45}), box((0, 1, 5), (7, 1.6, 11), "petal", FULL, {"origin": [8, 1, 8], "axis": "z", "angle": 45}), box((9, 1, 5), (16, 1.6, 11), "petal", FULL, {"origin": [8, 1, 8], "axis": "z", "angle": -45}),
         box((3, 0.6, 3), (13, 1, 13), "petal", FULL, {"origin": [8, 1, 8], "axis": "y", "angle": 45}), box((7.2, 1, 7.2), (8.8, 1.9, 8.8), "heart", FULL)]
    return ({"petal": f"petal_{c}", "heart": "heart"}, [{**e, "light_emission": 12} for e in P])


def shelf(c):
    """A round mushroom that grows out of a trunk, lying flat; shown up to five times as large."""
    return ({"cap": f"shelf_{c}", "rim": "shelf_rim"}, [{**e, "light_emission": 9} for e in (box((4, 7, 0), (12, 8.6, 16), "cap", FULL), box((0, 7, 4), (16, 8.6, 12), "cap", FULL), box((1.8, 7.02, 1.8), (14.2, 8.62, 14.2), "cap", FULL), box((4, 8.6, 3), (12, 9.4, 13), "cap", FULL), box((3, 8.58, 4), (13, 9.38, 12), "cap", FULL), box((4.5, 6.2, 4.5), (11.5, 7, 11.5), "rim", FULL))])


def moon():
    """The moon over the Hidden Garden, seen from both sides."""
    y, x = np.mgrid[0:64, 0:64]; dark = 30 * sum(np.exp(-((x - a) ** 2 + (y - b) ** 2) / s) for a, b, s in ((20, 22, 60), (40, 30, 110), (28, 44, 80), (46, 48, 30), (34, 14, 24)))
    return Image.fromarray(np.dstack([*(np.clip(q - np.round(dark / 8) * 8, 0, 255) for q in (236, 240, 252)), np.where(np.hypot(x - 31.5, y - 31.5) < 31.5, 255, 0)]).astype(np.uint8), "RGBA")


PETALS = {"pink": A.pal("#c05088", "#e0709f", "#f49abc", "#fbc0d4", "#ffe4ec"), "magenta": A.pal("#8a1c78", "#b02c98", "#d048b4", "#e878cc", "#f8b0e4"), "orange": A.pal("#c05a18", "#e07c24", "#f49c3c", "#fcc068", "#ffe2a0")}
MODELS = {
    **{f"giant_flower_{c}": giant(c) for c in PETALS}, "moon": ({"moon": "moon"}, [{"from": [0, 0, 8], "to": [16, 16, 8], "shade": False, "light_emission": 15, "faces": {s: {"texture": "#moon", "uv": [0, 0, 16, 16]} for s in ("north", "south")}}]), "shelf_mushroom": shelf("pink"), "shelf_mushroom_pale": shelf("pale"),
    "wall_lamp": ({"iron": "lamp_iron", "glass": "lamp_glass"}, [box((7, 5, 0), (9, 14, 0.8), "iron"), box((7.5, 12.4, 0.8), (8.5, 13.4, 6), "iron"), box((5.4, 10, 3.4), (10.6, 11.2, 8.6), "iron"), box((6.4, 11.2, 4.4), (9.6, 12.4, 7.6), "iron"), box((7.4, 12.4, 5.4), (8.6, 14.6, 6.6), "iron"), box((6, 4, 4), (10, 10, 8), "glass", FULL), box((5.6, 3, 3.6), (10.4, 4, 8.4), "iron"), box((7.2, 1.8, 5.2), (8.8, 3, 6.8), "iron")]),
    "planter": ({"crate": "crate", "leaf": "greens_violet"}, crate(0.5, 15.5, 0, 7, 12, "leaf")), "planter_white": ({"crate": "crate", "leaf": "greens_white"}, crate(0.5, 15.5, 0, 7, 12, "leaf")), "window_box": ({"crate": "crate", "leaf": "greens_red"}, crate(-1, 17, 9, 13, 5.5, "leaf")),
    **{f"awning_{c}": ({"cloth": f"awning_{c}", "edge": f"scallop_{c}"}, [box((0, 14.4, 0), (16, 15, 16), "cloth", FULL, slope()), box((0, 10, 15.9), (16, 14.5, 16), "edge", {"south": [0, 0, 16, 6], "north": [0, 0, 16, 6]}, slope(), "north south")]) for c in CLOTH},
    **{f"sign_{i}": ({"iron": "lamp_iron", "icon": f"sign_{i}"}, [box((7.5, 14.2, 0), (8.5, 15.2, 15), "iron"), box((7.6, 12.5, 4), (8.4, 14.2, 4.6), "iron"), box((7.6, 12.5, 11.4), (8.4, 14.2, 12), "iron"), box((7.4, 0.5, 2), (8.6, 12.5, 14), "icon", {"east": [0, 0, 16, 16], "west": [0, 0, 16, 16], **{s: [0, 0, 1, 16] for s in ("north", "south")}, "up": [0, 0, 1, 16], "down": [0, 0, 1, 16]})]) for i in ICONS}}


def dump(path, obj): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(obj) + "\n", encoding="utf-8", newline="\n")


def main():
    T = RP / "slf" / "textures" / "block" / "town"; y, x = np.mgrid[0:N, 0:N]
    lamp = A.paint(LAMP, np.where((x < 3) | (x > 28), 0, 3.4 - np.abs(y - 18) / 9)); lamp[(x < 2) | (x > 29) | (y < 2) | (y > 29)] = IRON[1]
    art = {"lamp_iron": rgba(A.paint(IRON, 2 + 0.8 * np.sin(x * 1.7 + y))), "lamp_glass": rgba(lamp), "crate": rgba(np.transpose(planks(CRATE, 7), (1, 0, 2))), "greens_violet": greens(("#7a5ad0", "#9a7ae8", "#5a48b0"), 1), "greens_white": greens(("#f4f4ee", "#f0d860", "#ffffff"), 2), "greens_red": greens(("#e05038", "#f0c040", "#e88030", "#f4e070"), 3),
           **{f"awning_{c}": awning(p) for c, p in CLOTH.items()}, **{f"scallop_{c}": scallop(p) for c, p in CLOTH.items()}, **{f"sign_{i}": board(i) for i in ICONS}, "moon": moon(), "heart": rgba(A.paint(A.pal("#c08a18", "#e0b030", "#f4d058", "#fce890", "#fffbd0"), 1.5 + (x * 7 + y * 5) % 3)), **{f"shelf_{c}": rgba(A.paint(A.pal(*q), 4 - 3 * np.hypot(x - 15.5, y - 15.5) / 21 - 0.5 * ((x * 5 + y * 3) % 11 < 2))) for c, q in (("pink", ("#b0609c", "#d484b8", "#eca6cc", "#f8c6dc", "#fde4ee")), ("pale", ("#b89488", "#d8b8a8", "#ecd4c4", "#f8e8dc", "#fffaf2")))}, "shelf_rim": rgba(A.paint(A.pal("#c8a0b4", "#dcbccc", "#ecd6e0", "#f6e8ee", "#ffffff"), 2.0 + (np.arctan2(y - 15.5, x - 15.5) * 9 % 2 < 1))), **{f"petal_{c}": rgba(A.paint(p, 4 - 3.4 * np.hypot(x - 15.5, y - 15.5) / 21 - 0.7 * (np.abs((x - 15.5) * 0.7) % 5 < 1))) for c, p in PETALS.items()}}
    for name, im in art.items(): save_png(im, T / f"{name}.png")
    for name, (tex, els) in MODELS.items():
        dump(RP / "slf" / "models" / "town" / f"{name}.json", {"textures": {**{k: f"slf:block/town/{v}" for k, v in tex.items()}, "particle": f"slf:block/town/{next(iter(tex.values()))}"}, "elements": els}); dump(RP / "slf" / "items" / "town" / f"{name}.json", {"model": {"type": "minecraft:model", "model": f"slf:town/{name}"}})
    for door, (look, _) in DOORS.items():
        draw = globals()[look]; halves = [rgba(draw(top)) for top in (True, False)]
        for half, im in zip(("top", "bottom"), halves): save_png(im, T / f"{look}_{half}.png")
        icon = Image.new("RGBA", (N, N)); [icon.paste(im.resize((16, 16), Image.NEAREST), (8, 16 * i)) for i, im in enumerate(halves)]; save_png(icon, RP / "slf" / "textures" / "item" / f"{look}.png")
        V = {}
        for i, facing in enumerate(("east", "south", "west", "north")):
            for half, part in (("lower", "bottom"), ("upper", "top")):
                for hinge in ("left", "right"):
                    for is_open in (False, True):
                        turn = (90 * i + ((90 if hinge == "left" else 270) if is_open else 0)) % 360; V[f"facing={facing},half={half},hinge={hinge},open={str(is_open).lower()}"] = {"model": f"slf:block/town/{look}_{part}_{hinge}" + ("_open" if is_open else ""), **({"y": turn} if turn else {})}
        dump(RP / "minecraft" / "blockstates" / f"{door}.json", {"variants": V})
        for part in ("bottom", "top"):
            for hinge in ("left", "right"):
                for o in ("", "_open"): dump(RP / "slf" / "models" / "block" / "town" / f"{look}_{part}_{hinge}{o}.json", {"parent": f"minecraft:block/door_{part}_{hinge}{o}", "textures": {"bottom": f"slf:block/town/{look}_bottom", "top": f"slf:block/town/{look}_top"}})
        dump(RP / "slf" / "models" / "item" / f"{look}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"slf:item/{look}"}}); dump(RP / "minecraft" / "items" / f"{door}.json", {"model": {"type": "minecraft:model", "model": f"slf:item/{look}"}})
    B = RP / "slf" / "models" / "block" / "town"; states = lambda name, v: dump(RP / "minecraft" / "blockstates" / f"{name}.json", {"variants": v}); item = lambda name, m: dump(RP / "minecraft" / "items" / f"{name}.json", {"model": {"type": "minecraft:model", "model": f"slf:block/town/{m}"}}); names = {}
    for block, (look, word, p) in ROCKS.items():               # three pictures, turned four ways, so that no pattern shows
        for i in range(3): save_png(rgba(A.cliff(p, 21 + i)), T / f"{look}_{i}.png"); dump(B / f"{look}_{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"slf:block/town/{look}_{i}"}})
        states(block, {"": [{"model": f"slf:block/town/{look}_{i}", **({"y": q} if q else {})} for i in range(3) for q in (0, 90, 180, 270)]}); item(block, f"{look}_0"); names[block] = word
    glow = lambda look, texs, n: [dump(B / f"{look}_{i}.json", {"textures": {"all": f"slf:block/town/{t}", "particle": f"slf:block/town/{t}"}, "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "light_emission": n, "faces": {s: {"texture": "#all", "cullface": s} for s in ("north", "south", "east", "west", "up", "down")}}]}) for i, t in enumerate(texs)]
    for block, (look, word, hues) in BLOOMS.items():           # they shine a little by themselves
        for i in range(3): save_png(rgba(A.blossoms(hues, 31 + i)), T / f"{look}_{i}.png")
        glow(look, [f"{look}_{i}" for i in range(3)], 11); states(block, {"": [{"model": f"slf:block/town/{look}_{i}"} for i in range(3)]}); item(block, f"{look}_0"); names[block] = word
    save_png(rgba(A.cap(CAP, 3)), T / "pink_cap.png"); glow("pink_cap", ["pink_cap"], 9); states("waxed_oxidized_chiseled_copper", {"": {"model": "slf:block/town/pink_cap_0"}}); item("waxed_oxidized_chiseled_copper", "pink_cap_0"); names["waxed_oxidized_chiseled_copper"] = "Pink Mushroom Cap"
    for block, look, word, p in (("waxed_exposed_copper_grate", "red_glow", "Red Cleft Light", A.pal("#a82a30", "#d0443e", "#ea6a58", "#f8937a", "#ffc0a4")), ("waxed_weathered_copper_grate", "pale_glow", "Pale Cleft Light", A.pal("#5f9c84", "#86bea0", "#a8d8ba", "#c8ecd2", "#e8fbe6"))):
        save_png(rgba(A.paint(p, 2.6 + 0.35 * np.sin(np.arange(32) * 2 * np.pi / 32)[None, :] * np.ones((32, 1)))), T / f"{look}.png"); glow(look, [look], 15); states(block, {"": {"model": f"slf:block/town/{look}_0"}}); item(block, f"{look}_0"); names[block] = word
    for block, (look, word, p) in ROOFS.items():
        save_png(rgba(A.tiles(p, 5)), T / f"{look}.png"); tex = f"slf:block/town/{look}"; dump(B / f"{look}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": tex}}); states(block, {"": {"model": tex}}); item(block, look)
        for m, parent in (("_stairs", "stairs"), ("_stairs_inner", "inner_stairs"), ("_stairs_outer", "outer_stairs"), ("_slab", "slab"), ("_slab_top", "slab_top")): dump(B / f"{look}{m}.json", {"parent": f"minecraft:block/{parent}", "textures": {"bottom": tex, "top": tex, "side": tex}})
        states(block + "_slab", {"type=bottom": {"model": f"{tex}_slab"}, "type=top": {"model": f"{tex}_slab_top"}, "type=double": {"model": tex}}); item(block + "_slab", look + "_slab"); V = {}
        for i, facing in enumerate(("east", "south", "west", "north")):
            for half in ("bottom", "top"):
                for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                    turn = (90 * i + (90 if half == "top" and "right" in shape else 270 if half == "bottom" and "left" in shape else 0)) % 360
                    V[f"facing={facing},half={half},shape={shape}"] = {"model": f"{tex}_stairs" + (f"_{shape.split('_')[0]}" if shape != "straight" else ""), **({"x": 180} if half == "top" else {}), **({"y": turn} if turn else {}), **({"uvlock": True} if turn or half == "top" else {})}
        states(block + "_stairs", V); item(block + "_stairs", look + "_stairs"); names.update({block: word + "s", block + "_stairs": word + " Stairs", block + "_slab": word + " Slab"})
    L = RP / "slf" / "lang" / "en_us.json"; words = json.loads(L.read_text(encoding="utf-8")); new = {**words, **{f"block.minecraft.{d}": n for d, (_, n) in DOORS.items()}, **{f"block.minecraft.{b}": n for b, n in names.items()}}
    if new != words: L.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"gen_town: {len(DOORS)} doors, {len(MODELS)} models")


if __name__ == "__main__": main()
