"""Doors, wall lamps, signs, awnings and flower crates for the house fronts of Thirdrema (tools/world/townhouse.py puts them up).

    python tools/gen_town.py

The two doors are the looks of the waxed oxidized and the waxed exposed copper door, which in the game look just like the ones without wax: they open by hand. In the same way the waxed exposed and
waxed weathered cut copper (with stairs and slab) are orange and blue roof tiles, waxed oxidized ones Rabituza's red ones, and the plain waxed exposed and weathered copper the rock of the cliffs.
The rest are models an item display shows (slf:town/<name>), 16 units to a block: the block in front of the wall, with the wall at z = 0.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path

import numpy as np
from PIL import Image

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import block_art as A  # noqa: E402
from png_out import save_png  # noqa: E402
import glass  # noqa: E402
import rabituza_models as R  # noqa: E402
from world import firstia, weathered  # noqa: E402

RP = ROOT / "resource_pack" / "assets"; N = 32
DOORS = {"waxed_oxidized_copper_door": ("green_door", "Green Town Door"), "waxed_exposed_copper_door": ("arched_door", "Arched Town Door"), "waxed_weathered_copper_door": ("plank_door", "Weathered Door")}
ROOFS = {"waxed_exposed_cut_copper": ("orange_tiles", "Orange Tile", A.ORANGE), "waxed_oxidized_cut_copper": ("rose_tiles", "Red Tile", R.TILE), "waxed_weathered_cut_copper": ("blue_tiles", "Blue Tile", A.pal("#2c4a72", "#3d6394", "#5480b2", "#739ecb", "#9abfdf"))}
ROCKS = {"waxed_exposed_copper": ("tan_cliff", "Tan Cliff Rock", A.pal("#7d6a58", "#9b8671", "#b5a189", "#c8b69d", "#d8c9b2")), "oxidized_copper_bulb": ("violet_cliff", "Violet Cliff Rock", A.pal("#837d9c", "#a39db8", "#bdb7cd", "#d2cdde", "#e6e2ee")), "waxed_weathered_copper": ("pale_cliff", "Pale Cliff Rock", A.pal("#6b7378", "#879094", "#a0a9ab", "#b6bebd", "#cbd1ce"))}
BLOOMS = {"waxed_oxidized_copper": ("violet_bark", "Violet Blossom Bark", ("#7a4be0", "#5a32c0", "#9a6cf0", "#4a58d8")), "waxed_chiseled_copper": ("teal_bark", "Teal Blossom Bark", ("#2fd0c0", "#1fa8a8", "#58e8c8", "#3a9ae0")),
          "waxed_exposed_chiseled_copper": ("pink_bark", "Pink Blossom Bark", ("#f0508c", "#e83a5a", "#ff86b4", "#d0409c")), "waxed_weathered_chiseled_copper": ("gold_bark", "Golden Blossom Bark", ("#f4d23c", "#f0a030", "#c8e040", "#ffe880"))}          # the Prismatic Forest Grotto
WOOD = {"end_stone_bricks": ("old_street", "Old Street Bricks", A.old_street), "purpur_block": ("old_street", "Old Street Bricks, Turned", A.old_street), "waxed_oxidized_copper_grate": ("tan_bricks", "Tan Town Bricks", lambda i: A.small_bricks(A.TOWN_TAN, i + 60)), "waxed_copper_block": ("clapboard", "Weathered Clapboard", lambda i: A.clapboard(A.WEATHERED, i)), "waxed_copper_bulb": ("upright_boards", "Weathered Boards", lambda i: A.upright_boards(A.WEATHERED, i)), "waxed_oxidized_copper_bulb": ("trodden_earth", "Trodden Earth", lambda i: A.trodden(A.SANDY, i)),
        "waxed_exposed_copper_bulb": ("lattice_low", "Lattice Window, Lower Half", lambda i: A.lattice(A.WEATHERED, 0)), "waxed_weathered_copper_bulb": ("lattice_high", "Lattice Window, Upper Half", lambda i: A.lattice(A.WEATHERED, 1)), "waxed_copper_grate": ("lattice_small", "Small Lattice Window", lambda i: A.lattice(A.WEATHERED, 2)),
        **{f"oxidized_{b}": (f"framed_{k}", f"Timber Framing, {w}", lambda i, k=k: A.framed(k, i)) for b, k, w in (("copper", "post", "Posts"), ("chiseled_copper", "beam", "Beam"), ("copper_grate", "brace", "Brace"))}}          # Firstia; all full blocks
TOWN_WALL = {"dead_tube_coral_block": ("bricks", "Secondil Wall Bricks", 3), "dead_brain_coral_block": ("ledge", "Secondil Wall Ledge", 1), "dead_bubble_coral_block": ("corbels", "Secondil Wall Corbels", 1), "dead_horn_coral_block": ("foot", "Brown Wall Plaster", 2),
             "dead_fire_coral_block": ("slit", "Slit Window", 1), "oxidized_cut_copper": ("arch", "Arched Slit Window", 1)}          # full blocks of the game that never change and that nobody builds with
LETTERS = {"I": "###|.#.|.#.|.#.|###", "B": "##.|#.#|##.|#.#|##.", "T": "###|.#.|.#.|.#.|.#.", "E": "###|#..|##.|#..|###", "M": "#...#|##.##|#.#.#|#...#|#...#", "X": "#.#|#.#|.#.|#.#|#.#", "F": "###|#..|##.|#..|#..", "R": "##.|#.#|##.|#.#|#.#", "S": "###|#..|###|..#|###", "A": "###|#.#|###|#.#|#.#"}
GATEWOOD = A.pal("#6a4726", "#8c6238", "#ab7e4b", "#c49a62", "#dcb981"); ROPE = A.pal("#7a684a", "#9d8a66", "#bba983", "#d3c4a0", "#e8dcc0")
CAP = A.pal("#a8648e", "#cf86ae", "#eaa8c8", "#f8c8dc", "#ffe6f0")
IRON = A.pal("#15161b", "#24262d", "#363a43", "#4d525d", "#6a707c"); LAMP = A.pal("#9ab4b8", "#bcd6d6", "#d9ecea", "#f0faf6", "#ffffff"); CRATE = A.pal("#33230f", "#4c3619", "#694c26", "#866336", "#a17c49"); LEAF = A.pal("#1d4a2a", "#2c6a3a", "#3d8a4a", "#58a85c", "#83c874")
RIM = A.pal("#6f6a62", "#8b867c", "#a5a095", "#bdb8ac", "#d2cdc0"); CLOTH = {"red": A.pal("#7a2230", "#9c3040", "#bd4553", "#d46a70", "#e59290"), "green": A.pal("#1f4a38", "#2d6a4f", "#418a69", "#64a987", "#92c8aa"), "cream": A.pal("#a89a7c", "#cbbf9f", "#e2d8bc", "#f0e8d2", "#faf5e6"), "teal": A.pal("#1d5a58", "#2a7a76", "#3c9890", "#52aea4", "#7cc8bc"), "violet": A.pal("#5a4690", "#7258ac", "#8c72c4", "#e4def0", "#fbf8ff")}
INK = {".": None, "k": "#33343c", "r": "#a83238", "g": "#3a8a58", "b": "#3f6ea8", "y": "#d9a93c", "w": "#8a94a4", "n": "#7a5230", "p": "#8a5bb0"}
ICONS = {                                                      # eleven dots a side
    "lamp": "...........|......yy...|.....yyyy..|......yy...|...yyyyyy..|y.yyyyyyyyy|yyyyyyyyy.y|.yyyyyyyy.y|..yyyyyyyy.|....yyyy...|...yyyyyy..",
    "bread": "...........|...nnnnn...|..nyyyyyn..|.nynyynyyn.|.nyyyyyyyn.|..nnnnnnn..|...nnnnnnn.|..nyynyynyn|..nyyyyyyyn|...nnnnnnn.|...........",
    "shirt": "ggggggggggg|ggwwgggwwgg|gwwwwwwwwwg|wwwwwwwwwww|wwgwwwwwgww|gggwwwwwggg|gggwwwwwggg|gggwwwwwggg|gggwwwwwggg|gggwwwwwggg|ggggggggggg",
    "check": "rrrrrbbbbbb|rrrrrbbbbbb|rrrrrbbbbbb|rrrrrbbbbbb|rrrrrbbbbbb|bbbbbrrrrrr|bbbbbrrrrrr|bbbbbrrrrrr|bbbbbrrrrrr|bbbbbrrrrrr|bbbbbrrrrrr",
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


def plank_door(top):
    """Grey planks under a round arch, in a wall of clapboards."""
    y, x = np.mgrid[0:N, 0:N]; k = np.array([3, 2.4, 2, 2, 1.8, 1.4, 0.2])[x % 7] + 0.5 * np.sin(x // 7 * 2.1); out = A.paint(A.pal("#3a3328", "#4f4637", "#655b48", "#7b705b", "#92866f"), k)
    if top: d = np.hypot(x - 15.5, (y - 15.5) * 1.0); up = y < 16; out[up & (d > 11)] = A.WEATHERED[1]; out[up & (d > 11) & (d < 12)] = A.WEATHERED[0]; m = up & (d > 15.4); out[m] = A.clapboard(A.WEATHERED, 1)[m]; side = ~up & ((x < 5) | (x > 26)); out[y == 22] = (62, 60, 60); out[y == 23] = (62, 60, 60)
    else: side = (x < 5) | (x > 26); out[(y == 20) | (y == 21)] = (62, 60, 60); out[3:8, 24:26] = (70, 68, 66)
    out[side] = A.WEATHERED[1]; out[side & ((x == 4) | (x == 27))] = A.WEATHERED[0]; return out


def arched_door(top):
    y, x = np.mgrid[0:N, 0:N]; out = planks(A.OAK, 4)
    for v in ((22, 25) if top else (8, 11)): out[v:v + 3, 2:30] = IRON[2]; out[v, 2:30] = IRON[4]
    if not top: out[2:6, 25:28] = A.OCHRE[3]; out[3:5, 26] = A.OCHRE[0]
    if top:
        q = np.hypot(x - 15.5, y - 16); out[(q > 13.5) & (y < 16)] = A.OAK[0]; out[(q > 15.5) & (y < 16)] = RIM[2]; out[(q > 15.5) & (q < 16.8) & (y < 16)] = RIM[3]
    out[:, 0] = out[:, 31] = A.OAK[0]; return out


def rgba(a, m=None): return Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8) if m is None else m.astype(np.uint8) * 255]), "RGBA")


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


def white_floor():
    """The floor of the white room where a newcomer chooses (tools/world/places.py): white, a breath darker towards the walls, so that one sees where it ends."""
    d = np.hypot(*np.meshgrid(np.arange(64) - 31.5, np.arange(64) - 31.5)) / 44.6; v = 255 - 20 * np.clip(d, 0, 1) ** 2; return Image.fromarray(np.dstack([v, v, np.minimum(v + 2, 255), np.full((64, 64), 255)]).astype(np.uint8), "RGBA")


def night_sky(top=False):
    """A piece of the Hidden Garden's sky: stars, and drifts of cloud that run on into the next piece at every edge."""
    n = 128; y, x = np.mgrid[0:n, 0:n] * 2 * np.pi / n; r = np.random.default_rng(9 + top); k = np.sin(x + 1.4 * np.sin(y)) + 0.7 * np.sin(2 * x - y + 1) + 0.5 * np.sin(3 * y + x + 2 + np.sin(2 * x)); a, b, c = (np.array(q, float) for q in ((13, 17, 46), (24, 32, 74), (44, 54, 104)))
    m = np.clip((k + 0.6) / 2.6, 0, 1)[..., None]; out = a + (b - a) * m + (c - b) * np.clip(m * 2 - 1.2, 0, 1); out = np.round(out / 4) * 4
    for _ in range(70): i, j, v = r.integers(n), r.integers(n), r.uniform(0.35, 1); out[i, j] += (np.array((235, 240, 255)) - out[i, j]) * v
    return Image.fromarray(np.dstack([out, np.full((n, n), 255)]).astype(np.uint8), "RGBA")


def spider_lily(seed, above=False):
    """A red spider lily: narrow petals that curl back, and long threads that reach out beyond them. From the side, or the ring of blooms from above."""
    out = np.zeros((N, N, 4), np.uint8); r = np.random.default_rng(seed); red = [(120, 8, 18), (182, 16, 24), (226, 32, 34), (250, 74, 58), (255, 138, 104)]
    def dot(x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < N and 0 <= y < N: out[y, x] = (*c, 255)
    cx, cy = 15.5, 15.5 if above else 11
    if not above:
        for y in range(12, N): dot(15 + (y > 22), y, (62, 92, 40)); dot(16 + (y > 22), y, (88, 122, 54))
    for i in range(15 if above else 13):                       # threads
        a = 2 * math.pi * i / 15 if above else math.pi * (0.02 + 0.96 * i / 12); q = r.uniform(12, 15.5) if above else r.uniform(10, 14.5)
        for t in np.linspace(0.2, 1, 24): dot(cx + math.cos(a) * q * t, cy - math.sin(a) * q * t * (1 if above else 0.8) - (0 if above else 2.5 * t * t), red[2 if t < 0.85 else 4])
    for i in range(11 if above else 9):                        # petals
        a = 2 * math.pi * i / 11 + 0.2 if above else math.pi * (-0.06 + 1.12 * i / 8); q = r.uniform(7.5, 10)
        for t in np.linspace(0, 1, 26):
            s = q * math.sin(t * 2.2) / math.sin(1.57); x, y = cx + math.cos(a) * s, cy - math.sin(a) * s * 0.85 + (0 if above else 4.5 * t ** 3)
            for w in (0, 1): dot(x + w * abs(math.sin(a)), y + w * abs(math.cos(a)), red[min(4, max(0, int(1 + 2.6 * math.sin(t * 2.6) + w * 0.7)))])
    return out


def moon():
    """The moon over the Hidden Garden, seen from both sides."""
    y, x = np.mgrid[0:64, 0:64]; dark = 30 * sum(np.exp(-((x - a) ** 2 + (y - b) ** 2) / s) for a, b, s in ((20, 22, 60), (40, 30, 110), (28, 44, 80), (46, 48, 30), (34, 14, 24)))
    return Image.fromarray(np.dstack([*(np.clip(q - np.round(dark / 8) * 8, 0, 255) for q in (236, 240, 252)), np.where(np.hypot(x - 31.5, y - 31.5) < 31.5, 255, 0)]).astype(np.uint8), "RGBA")


PETALS = {"pink": A.pal("#c05088", "#e0709f", "#f49abc", "#fbc0d4", "#ffe4ec"), "magenta": A.pal("#8a1c78", "#b02c98", "#d048b4", "#e878cc", "#f8b0e4"), "orange": A.pal("#c05a18", "#e07c24", "#f49c3c", "#fcc068", "#ffe2a0")}
MODELS = {
    **{f"giant_flower_{c}": giant(c) for c in PETALS}, "white_floor": ({"floor": "white_floor"}, [{"from": [0, 8, 0], "to": [16, 8, 16], "shade": False, "light_emission": 15, "faces": {"up": {"texture": "#floor", "uv": [0, 0, 16, 16]}}}]),
    "night_sky": ({"sky": "night_sky"}, [{"from": [0, 0, 8], "to": [16, 16, 8], "shade": False, "light_emission": 15, "faces": {s: {"texture": "#sky", "uv": [0, 0, 16, 16]} for s in ("north", "south")}}]),
    "night_top": ({"sky": "night_top"}, [{"from": [0, 8, 0], "to": [16, 8, 16], "shade": False, "light_emission": 15, "faces": {"down": {"texture": "#sky", "uv": [0, 0, 16, 16]}}}]), "moon": ({"moon": "moon"}, [{"from": [0, 0, 8], "to": [16, 16, 8], "shade": False, "light_emission": 15, "faces": {s: {"texture": "#moon", "uv": [0, 0, 16, 16]} for s in ("north", "south")}}]), "shelf_mushroom": shelf("pink"), "shelf_mushroom_pale": shelf("pale"),
    "wall_lamp": ({"iron": "lamp_iron", "glass": "lamp_glass"}, [box((7, 5, 0), (9, 14, 0.8), "iron"), box((7.5, 12.4, 0.8), (8.5, 13.4, 6), "iron"), box((5.4, 10, 3.4), (10.6, 11.2, 8.6), "iron"), box((6.4, 11.2, 4.4), (9.6, 12.4, 7.6), "iron"), box((7.4, 12.4, 5.4), (8.6, 14.6, 6.6), "iron"), box((6, 4, 4), (10, 10, 8), "glass", FULL), box((5.6, 3, 3.6), (10.4, 4, 8.4), "iron"), box((7.2, 1.8, 5.2), (8.8, 3, 6.8), "iron")]),
    "planter": ({"crate": "crate", "leaf": "greens_violet"}, crate(0.5, 15.5, 0, 7, 12, "leaf")), "planter_white": ({"crate": "crate", "leaf": "greens_white"}, crate(0.5, 15.5, 0, 7, 12, "leaf")), "window_box": ({"crate": "crate", "leaf": "greens_red"}, crate(-1, 17, 9, 13, 5.5, "leaf")),
    **{f"awning_{c}": ({"cloth": f"awning_{c}", "edge": f"scallop_{c}"}, [box((0, 14.4, 0), (16, 15, 16), "cloth", FULL, slope()), box((0, 10, 15.9), (16, 14.5, 16), "edge", {"south": [0, 0, 16, 6], "north": [0, 0, 16, 6]}, slope(), "north south")]) for c in CLOTH},
    **{f"sign_{i}": ({"iron": "lamp_iron", "icon": f"sign_{i}"}, [box((7.5, 14.2, 0), (8.5, 15.2, 15), "iron"), box((7.6, 12.5, 4), (8.4, 14.2, 4.6), "iron"), box((7.6, 12.5, 11.4), (8.4, 14.2, 12), "iron"), box((7.4, 0.5, 2), (8.6, 12.5, 14), "icon", {"east": [0, 0, 16, 16], "west": [0, 0, 16, 16], **{s: [0, 0, 1, 16] for s in ("north", "south")}, "up": [0, 0, 1, 16], "down": [0, 0, 1, 16]})]) for i in ICONS}}


def written(w, h, lines, title=None, seal=False):
    """A sheet of paper in a frame, with scribbled lines."""
    out = np.zeros((h, w, 3), np.uint8); out[:] = (255, 250, 228); r = np.random.default_rng(w + h); out[:2] = out[-2:] = out[:, :2] = out[:, -2:] = (92, 80, 60)
    if title:
        x = (w - sum(len(LETTERS[c].split("|")[0]) + 1 for c in title) * 2) // 2 + 1
        for c in title:
            g = LETTERS[c].split("|")
            for j, row in enumerate(g):
                for i, q in enumerate(row):
                    if q == "#": out[(h - 10) // 2 + 2 * j:(h - 10) // 2 + 2 * j + 2, x + 2 * i:x + 2 * i + 2] = (74, 62, 46)
            x += 2 * (len(g[0]) + 1)
    for i in range(lines): y = 6 + i * 4; a = r.integers(5, 8); out[y:y + 1 + (i == 0), a:w - r.integers(5, 12)] = (120, 106, 84)
    if seal: y, x = np.mgrid[0:h, 0:w]; out[np.hypot(x - w + 9, y - h + 9) < 3.6] = (176, 120, 80)
    return rgba(out)


def fruit(colours, seed):
    y, x = np.mgrid[0:N, 0:N]; r = np.random.default_rng(seed); out = np.zeros((N, N, 3), np.uint8); out[:] = [int(CRATE_DARK[i:i + 2], 16) for i in (1, 3, 5)]
    for j in range(5):
        for i in range(5): d = np.hypot(x - 3 - i * 6.5 - (j % 2) * 2, y - 3 - j * 6.5); p = A.pal(*colours); m = d < 3.7; out[m] = A.paint(p, 3.6 - np.hypot(x - 2 - i * 6.5 - (j % 2) * 2, y - 2 - j * 6.5) * 0.75 + r.uniform(-0.4, 0.4))[m]
    return rgba(out)


CRATE_DARK = "#3a2a18"; LEAN = {"origin": [8, 0, 8], "axis": "x", "angle": 22.5}
MODELS.update({
    "grass_edge": ({"grass": "grass_edge"}, [box((0, 0, 0), (16, 0.3, 16), "grass", {"up": [0, 0, 16, 16]})]),          # grass that creeps over the edge of a path, from the back (-z)
    "pebbles": ({"stone": "pebble"}, [box((x, 0, z), (x + w, h, z + d), "stone", {s: [2, 2, 6, 6] for s in ALL}, {"origin": [x + w / 2, 0, z + d / 2], "axis": "y", "angle": a}) for x, z, w, d, h, a in ((3, 4, 3, 2, 0.9, 22.5), (6.6, 5.4, 1.4, 1.2, 0.5, 0), (10, 9, 2.2, 1.8, 0.7, -22.5), (5, 11.4, 1.2, 1, 0.4, 45))]),
    "clay_jar": ({"clay": "clay"}, [box((8 - q, y0, 8 - q * 0.42), (8 + q, y1, 8 + q * 0.42), "clay", None, {"origin": [8, 0, 8], "axis": "y", "angle": a}) for y0, y1, q in ((0, 1.5, 3.6), (1.5, 3.5, 4.8), (3.5, 6, 5.8), (6, 10.5, 6.4), (10.5, 12.5, 5.6), (12.5, 13.6, 4.2), (13.6, 15, 4.9)) for a in (-45, 0, 45, 90)]),
    **{f"fruit_{k}": ({"crate": "crate", "fruit": f"fruit_{k}"}, [box((0, 1, 1), (16, 5, 15), "crate", None, LEAN), box((0.8, 5, 1.8), (15.2, 6.2, 14.2), "fruit", {"up": [0, 0, 16, 16]}, LEAN), box((0, 1, 14.2), (16, 6.8, 15), "crate", None, LEAN), box((0, 1, 1), (16, 6.8, 1.8), "crate", None, LEAN), box((0, 1, 1), (0.8, 6.8, 15), "crate", None, LEAN), box((15.2, 1, 1), (16, 6.8, 15), "crate", None, LEAN), box((0.5, 0, 1), (2, 5, 2.5), "crate"), box((14, 0, 1), (15.5, 5, 2.5), "crate")]) for k in ("red", "gold")},
    "notice_big": ({"paper": "notice_big", "crate": "crate"}, [box((1.5, 0, 0), (14.5, 18, 0.9), "paper", {s: [0, 0, 16, 16] if s == "south" else [0, 0, 1, 1] for s in ALL + ["down"]})]),
    "a_board": ({"paper": "notice_small", "crate": "crate"}, [box((2.5, 0, 9), (13.5, 17, 10), "paper", {s: [0, 0, 16, 16] if s == "south" else [0, 0, 1, 1] for s in ALL + ["down"]}, {"origin": [8, 17, 9], "axis": "x", "angle": -22.5}), box((3, 0, 8), (13, 17, 9), "crate", None, {"origin": [8, 17, 9], "axis": "x", "angle": 22.5})]),
    "notice_post": ({"crate": "crate", "paper": "notice_small"}, [box((7, 0, 7), (9, 9, 9), "crate"), box((2.5, 8, 9), (13.5, 23, 10), "paper", {s: [0, 0, 16, 16] if s == "south" else [0, 0, 1, 1] for s in ALL + ["down"]})]),
    "sign_item": ({"paper": "sign_item"}, [box((-8, 3, 0), (24, 13, 1.2), "paper", {s: [0, 0, 16, 5] if s == "south" else [0, 0, 1, 1] for s in ALL + ["down"]})]),
    "sign_oval": ({"iron": "lamp_iron", "paper": "sign_oval"}, [box((7.5, 14.2, 0), (8.5, 15.2, 15), "iron"), box((7.4, 3, 1), (8.6, 14.2, 15), "paper", {s: [0, 0, 16, 16] if s in ("east", "west") else [7, 7, 8, 8] for s in ALL + ["down"]})]),
    "stool": ({"crate": "crate"}, [box((3, 8, 3), (13, 9.5, 13), "crate")] + [box((a, 0, b), (a + 1.5, 8, b + 1.5), "crate") for a in (4, 10.5) for b in (4, 10.5)]),
})


# ---- Firstia's roofs: one model lies over all of a house's roof, a smooth slope of shingles with boards along its edges (tools/world/weathered.py puts it there)
def profile(half, barn=False):
    """From the ridge outwards, in blocks: x to the side, y over the top of the walls."""
    if not barn: return [(0, half + 2.03), (half + 1.05, 0.98)]
    t = lambda a: math.tan(math.radians(a)); b, c = half + 0.62, 4.9; x = (2 + b * t(67.5) - c) / (t(67.5) - t(22.5)); return [(0, c), (x, c - x * t(22.5)), (b + 0.42, 2 - 0.42 * t(67.5))]
def edge(P, y):
    for (a, h), (b, g) in zip(P, P[1:]):
        if g <= y <= h: return a + (b - a) * (h - y) / (h - g)
    return P[-1][0] if y < P[-1][1] else 0


def roof_model(half, length, wall, window, barn):
    """Its middle is 3 blocks over where the ridge of a plain roof begins, in open air, so that daylight falls on it."""
    P = profile(half, barn); k = weathered.roof_scale(half, length); up = half + 3; q = lambda v: round(8 + v * 16 / k, 4); E = []; V = length / 2 + 0.34; T = 0.1
    pt = lambda x, y, z: [q(x), q(y - up), q(z)]; seam = 0
    for (a, h), (b, g) in zip(P, P[1:]):
        L = math.hypot(b - a, h - g); angle = math.degrees(math.atan2(h - g, b - a))
        for s in (1, -1):
            turn = {"origin": pt(s * a, h, 0), "axis": "z", "angle": round(-s * min(angle, 44.6) if not barn else -s * angle, 3)}; X = lambda u, w: (a + u, a + w) if s > 0 else (-a - w, -a - u)
            def add(u, w, y0, y1, z0, z1, tex, uv, faces): x0, x1 = X(u, w); E.append({"from": pt(x0, h + y0, z0), "to": pt(x1, h + y1, z1), "rotation": turn, "faces": {f: {"texture": f"#{tex}", "uv": uv[f] if isinstance(uv, dict) else uv, **({"rotation": 270 if s > 0 else 90} if tex == "roof" else {})} for f in faces.split()}})
            u = 0
            while u < L - 1e-6:                                # shingles, block by block, so that they keep their size
                w = min(u + 1 - (u + seam) % 1, L); z = -V; v0, v1 = 16 * ((u + seam) % 1), 16 * ((u + seam) % 1 + w - u)
                while z < V - 1e-6: n = min(math.floor(z + 1e-6) + 1, V); f = z % 1; uv = [16 * f, v0, 16 * (f + n - z), v1]; add(u, w, 0, T, z, n, "roof", uv, "up"); z = n
                u = w
            add(0, L, 0, T, -V, V, "trim", [0, 0, 16, 1], "north south east west"); add(0, L, 0, T, -V, V, "trim", [0, 0, 16, 16], "down")
            for z in (-V + 0.02, V - 0.14): add(0, L - 0.05, -0.26, 0, z, z + 0.12, "trim", [0, 0, 16, 2], "north south east west down")
        seam += L
    x, y = P[-1]
    for s in (-1, 1): E.append({"from": pt(min(s * (x - 0.16), s * x), y - 0.2, -V), "to": pt(max(s * (x - 0.16), s * x), y - 0.02, V), "faces": {f: {"texture": "#trim", "uv": [0, 0, 16, 2]} for f in ("north", "south", "east", "west", "down")}})       # the gutter
    n = 0; top = P[0][1]
    for z in (-length / 2 - 0.07, length / 2): E.append({"from": pt(-half - 0.5, 0.86, z), "to": pt(half + 0.5, 1.02, z + 0.07), "faces": {f: {"texture": "#trim", "uv": [0, 0, 16, 2]} for f in ("north", "south", "up", "down")}})                    # a beam where the wall ends
    hole = {"small": (1, 2), "small_up": (2, 3), "pair": (1, 3)}[window]
    while n * 0.25 < top - 1.1:                                # the wall under the slope, course by course: it hides the steps of the blocks behind, and leaves the window free
        y = 1 + n * 0.25; o = min(edge(P, y + 0.25) - 0.02, half + 0.5); n += 1; w = hole[0] <= y < hole[1]
        for a, b in (((-o, -0.5), (0.5, o)) if w else ((-o, o),)):
            c = a
            while c < b - 1e-6:
                e = min(math.floor(c + 0.5 + 1e-6) + 0.5, b); f = (c + 0.5) % 1; g = 16 * (1 - (y % 1) - 0.25)
                for z, face in ((length / 2, "south"), (-length / 2, "north")): m = 0.03 if z > 0 else -0.03; uv = [16 * f, g, 16 * (f + e - c), g + 4]; E.append({"from": pt(c, y, min(z, z + m)), "to": pt(e, y + 0.25, max(z, z + m)), "faces": {face: {"texture": "#wall", "uv": uv if face == "south" else [16 - uv[2], g, 16 - uv[0], g + 4]}}})
                c = e
    return {"roof": "shingles", "trim": "trim_wood", "wall": f"{wall}_0"}, E


for _key in sorted({weathered.roof(*q[3:7], **q[7]) for q in firstia.HOUSES + firstia.FARM}): MODELS[weathered.roof_name(*_key)] = roof_model(*_key)
def tilt(x, y, z, axis, angle): return {"origin": [x, y, z], "axis": axis, "angle": angle}
MODELS["dormer"] = ({"roof": "shingles", "trim": "trim_wood", "wall": "clapboard_0"}, [e for s in (1, -1) for e in (          # over the top of a window in the slope
    box((8 if s > 0 else -7, 11.6, a), (23 if s > 0 else 8, 13, b), "roof", {"up": [0, 0, 16, 16]}, tilt(8, 12, 8, "z", -45 * s), "up") for a, b in ((-14, 2), (2, 18), (18, 20)))]
    + [box((8 if s > 0 else -7, 10.4, 17.6), (23 if s > 0 else 8, 12.9, 20), "trim", {f: [0, 0, 16, 3] for f in ALL}, tilt(8, 12, 8, "z", -45 * s), "north south east west") for s in (1, -1)]
    + [box((8 if s > 0 else -7, 11.5, -14), (23 if s > 0 else 8, 12.9, 20), "trim", {f: [0, 0, 16, 2] for f in ALL + ["down"]}, tilt(8, 12, 8, "z", -45 * s), "east west down") for s in (1, -1)]
    + [box((1 + i * 2, i * 2, 16), (15 - i * 2, 2 + i * 2, 16.6), "wall", None, None, "south") for i in range(4)])
MODELS["porch"] = ({"roof": "shingles", "trim": "trim_wood"}, [box((a, 14.4, 0), (b, 15.6, 17), "roof", {"up": [0, 0, 16 * (b - a) / 16, 16]}, tilt(8, 15, 0, "x", 45), "up") for a, b in ((-12, 0), (0, 16), (16, 28))] + [box((-12, 14.2, 0), (28, 15.5, 17), "trim", {f: [0, 0, 16, 2] for f in ALL + ["down"]}, tilt(8, 15, 0, "x", 45), "south east west down")] + [box((x, 3, 0), (x + 1.6, 13, 1.6), "trim") for x in (-9, 23.4)] + [box((x, 4, 0), (x + 1.6, 5.6, 9), "trim", None, tilt(8, 4, 0, "x", -22.5)) for x in (-9, 23.4)])


def gate_board(word):
    """A long board in a frame, a word cut into it: 128 by 128, of which the top 24 rows are used."""
    y, x = np.mgrid[0:128, 0:128]; r = np.random.default_rng(len(word)); k = 2.2 + 0.5 * np.sin(y * 1.9 + 1.5 * np.sin(x / 17)) + r.uniform(-0.3, 0.3, (128, 128)); frame = (y < 3) | ((y > 20) & (y < 24)) | (x < 5) | (x > 122); k[frame] += 0.8; k[(y == 3) | ((x == 5) & (y < 21))] = 0; k[(y == 0) | (y == 21)] = 3.8; k[y == 23] = 0.6
    at = (128 - sum(len(LETTERS[c].split("|")[0]) * 2 + 5 for c in word) + 5) // 2
    for c in word:
        rows = LETTERS[c].split("|")
        for j, row in enumerate(rows):
            for i, q in enumerate(row):
                if q == "#": k[7 + 2 * j:9 + 2 * j, at + 2 * i:at + 2 * i + 2] = -0.2; k[9 + 2 * j, at + 2 * i:at + 2 * i + 2] = 3.6 if j == len(rows) - 1 or rows[j + 1][i] != "#" else -0.2
        at += len(rows[0]) * 2 + 5
    return rgba(A.paint(GATEWOOD, k))


def holo(c, high=16):
    """A sign of light: a bright rim, and lines across a dark pane one can see through. 64 by 64, the top 16 rows are used."""
    y, x = np.mgrid[0:64, 0:64]; q = np.minimum(np.minimum(x, 63 - x), np.minimum(y, high - 1 - y)); p = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in c]); out = np.zeros((64, 64, 4), np.uint8); out[..., :3] = np.where((y % 2)[..., None], p[0], p[0] * 0.75); out[..., 3] = 170
    out[q == 0] = (*p[1], 110); out[q == 1] = (*p[2], 255); out[q == 2] = (*p[1], 255); out[((x < 2) | (x > 61)) & ((y < 2) | (y > high - 3))] = 0; out[high:] = 0; return Image.fromarray(out, "RGBA")


def banner():
    """The red and gold cloths on Secondil's gates (the left 24 dots of 128), and beside them the panel over the door."""
    y, x = np.mgrid[0:128, 0:128]; k = np.full((128, 128), 1.6) + 0.25 * np.sin(x * 1.6); ring = lambda a, b, r: np.abs(np.hypot(x - a, y - b) - r) < 1.1
    gold = (x < 2) | ((x > 21) & (x < 24)) | (y < 2) | ((y > 109) & (y < 112)) | (y > 117)
    for i in range(9): gold |= ring(11.5, 11 + 11 * i, 6.4) & (x < 24)
    crest = (x >= 32) & (y < 32); gold = np.where(crest, (x < 35) | (x > 60) | (y < 3) | (y > 28) | ring(43, 11, 5) | ring(52, 11, 5) | ring(43, 20, 5) | ring(52, 20, 5), gold); red = A.paint(A.pal("#6e1a1a", "#8e2822", "#a8382c", "#c04c38", "#d86c50"), k); red[gold] = A.paint(A.pal("#8a5c1c", "#b48228", "#d8a83c", "#ecc860", "#f8e498"), 2.4 + 0.8 * np.sin(x * 0.9 + y * 0.7))[gold]
    return rgba(red, (y < 118) | crest | ((x % 4 < 2) & (y < 122)))


def hang_bar():
    out = np.array(gate_board("I"))[:32, 32:64].copy(); y, x = np.mgrid[0:32, 0:32]; out[..., :3] = A.paint(GATEWOOD, 1.9 + 0.5 * np.sin(y * 1.7 + np.sin(x / 6)) - ((x < 1) | (x > 30) | (y < 1) | (y > 16)) * 1.2)
    for i, c in enumerate("BAR"):
        for j, row in enumerate(LETTERS[c].split("|")):
            for q, d in enumerate(row):
                if d == "#": out[4 + 2 * j:6 + 2 * j, 5 + 8 * i + 2 * q:7 + 8 * i + 2 * q, :3] = (52, 38, 26)
    return Image.fromarray(out, "RGBA")


def big(k, parts): return [{**e, "from": [round(8 + v * 16 / k, 4) for v in e["from"]], "to": [round(8 + v * 16 / k, 4) for v in e["to"]], **({"rotation": {**e["rotation"], "origin": [round(8 + v * 16 / k, 4) for v in e["rotation"]["origin"]]}} if "rotation" in e else {})} for e in parts]      # places in blocks from the middle
def part(a, b, tex, uv=(0, 0, 16, 16), faces="north east south west up down", turn=None): return {"from": list(a), "to": list(b), "faces": {f: {"texture": f"#{tex}", "uv": list(uv[f] if isinstance(uv, dict) else uv)} for f in faces.split()}, **({"rotation": turn} if turn else {})}
def round_post(x, q, y0, y1, tex, step=1.0):
    out = []; y = y0
    while y < y1 - 1e-6:
        t = min(y + step, y1)
        for a in (-45, 0, 45, 90): out.append(part((x - q, y, -q * 0.414), (x + q, t, q * 0.414), tex, (0, 0, 16, 16 * (t - y) / step), "east west" + (" up" if t == y1 else ""), {"origin": [x, 0, 0], "axis": "y", "angle": a}))
        for a in (-45, 0, 45, 90): out.append(part((x - q * 0.414, y, -q), (x + q * 0.414, t, q), tex, (0, 0, 16, 16 * (t - y) / step), "north south", {"origin": [x, 0, 0], "axis": "y", "angle": a})) if a in (0, 45) else None
        y = t
    return out


_r = np.random.default_rng(8); GATE = 4.0                      # times 1.5: how far the gate's model reaches from its middle (5 blocks over the ground)
MODELS["town_gate"] = ({"log": "gate_log", "board": "gate_exit", "back": "gate_name", "rope": "rope"}, big(GATE, [e for x in (-4.7, 4.7) for e in round_post(x, 1.15, -5.2, 4.8, "log", 2.0) + round_post(x, 0.98, 4.8, 5.0, "log")]
    + [part((-3.8, 2.5, -0.25), (3.8, 4.1, 0.25), "back", {"south": (0, 0, 16, 3), "north": (0, 0, 16, 3), "up": (0, 0, 16, 0.3), "down": (0, 2.7, 16, 3)}, "south up down"), part((-3.8, 2.5, -0.25), (3.8, 4.1, 0.25), "board", (0, 0, 16, 3), "north")]
    + [part((x - 1.24, y, -1.24), (x + 1.24, y + 0.17, 1.24), "rope", (0, 0, 16, 1), "north east south west up down", {"origin": [x, y, 0], "axis": "z", "angle": a}) for x in (-4.7, 4.7) for y, a in ((2.3, 7), (2.75, -12), (3.2, 5), (3.4, 14), (3.95, -9), (4.35, 5))]))
for _k in range(3):                                            # five blocks of town wall, seven high: planks of uneven height, and on the town's side two rails and square posts
    MODELS[f"palisade_{_k}"] = ({"log": "gate_stake"}, big(3.0, [part((-2.5 + 0.5 * i + 0.012, -4.4, -0.08), (-2.5 + 0.5 * i + 0.488, float(h), 0.08), "log", (4 * (i % 4), 0, 4 * (i % 4) + 4, 16)) for i, h in enumerate(_r.uniform(2.75, 3.4, 10))]
        + [part((x - 0.2, -4.4, -0.42), (x + 0.2, 3.55, -0.08), "log", (0, 0, 4, 16)) for x in (-1.25, 1.25)] + [part((-2.5, y, -0.26), (2.5, y + 0.34, -0.08), "log", (0, 0, 16, 2)) for y in (-2.9, 2.0)]))
MODELS["palisade_post"] = ({"log": "gate_stake"}, big(3.0, [part((-0.34, -4.4, -0.34), (0.34, 3.8, 0.34), "log", (0, 0, 6, 16))]))
def arc(x, y, r0, r1, z0, z1, tex, n=9):
    """Stones set in a half circle over a door."""
    w = math.pi * (r0 + r1) / 2 / n * 1.02; return [box((x - w / 2, y + r0, z0), (x + w / 2, y + r1 + 0.6 * (i % 2), z1), tex, None, {"origin": [x, y, 0], "axis": "z", "angle": round(90 - 180 * (i + 0.5) / n, 2)}) for i in range(n)]
def flat(name, x0, x1, z0, z1, uv): return ({"own": name}, [{"from": [x0, 0.2, z0], "to": [x1, 0.6, z1], "faces": {"up": {"texture": "#own", "uv": uv}, "north": {"texture": "#own", "uv": [0, 0, 16, 0.5]}, "south": {"texture": "#own", "uv": [0, 0, 16, 0.5]}}}])
def sheet(x0, x1, y0, y1, z, tex, uv): return {"from": [x0, y0, z], "to": [x1, y1, z + 0.6], "faces": {s: {"texture": f"#{tex}", "uv": uv if s == "south" else [uv[0], uv[1], uv[0] + 0.5, uv[1] + 0.5]} for s in ("south", "north", "east", "west", "up", "down")}}
MODELS.update({                                                # Secondil's shops and inn (tools/world/shops.py)
    "stone_arch": ({"stone": "pale_stone"}, [box((a, y, 0), (a + 5, y + 4.8, 2.2 + 0.5 * (i % 2)), "stone") for a in (-5, 16) for i, y in enumerate((0, 5, 10, 15, 20))] + arc(8, 24.5, 8, 13, 0, 2.4, "stone")),
    "bay_window": ({"wood": "crate", "copper": "copper_hood", "pane": "bay_pane"}, [box((-3, 4, 0), (19, 8, 9), "copper"), sheet(-2.5, 18.5, 8, 30, 8, "pane", [0, 0, 16, 16]), box((-2.5, 8, 0), (-1.9, 30, 8.2), "pane"), box((17.9, 8, 0), (18.5, 30, 8.2), "pane")] + [box((-3.5 + 2 * i, 30 + 2.4 * i, 0), (19.5 - 2 * i, 32.4 + 2.4 * i, 10 - 2.2 * i), "copper") for i in range(4)]),
    "teal_window": ({"own": "teal_window"}, [sheet(-0.6, 16.6, 0, 32, 0, "own", [0, 0, 8, 16]), sheet(-1.4, 17.4, -1.2, 0, 1, "own", [0, 0, 8, 0.4])]),
    "weapon_panel": ({"own": "cork", "wood": "crate"}, [sheet(-12, 28, 0, 30, 0, "own", [0, 0, 16, 12])] + [box((-13, y, 0), (29, y + 1.6, 1.4), "wood") for y in (-1, 30)]),
    "papers": ({"paper": "notice_small"}, [sheet(1, 7, 3, 12, 0, "paper", [0, 0, 16, 16]), sheet(9, 14, 5, 13, 0, "paper", [0, 0, 16, 16])]),
    "bottles": ({"own": "bottles", "wood": "crate"}, [box((0, 0, 0), (16, 1, 7), "wood"), box((0, 8, 0), (16, 9, 7), "wood"), sheet(0, 16, 0, 16, 0, "wood", [0, 0, 16, 16])] + [box((x, y, 2), (x + 3, y + 4.4, 5), "own", {s: [4 * c, 0, 4 * c + 4, 8] for s in ALL}) for y in (1, 9) for x, c in ((0.6, 0), (4.4, 1), (8.4, 2), (12.4, 0 if y > 1 else 3))] + [box((x + 1, y + 4.4, 3), (x + 2, y + 5.8, 4), "wood") for y in (1, 9) for x in (0.6, 4.4, 8.4, 12.4)]),
    "map_sheet": flat("map_art", -4, 20, 0.5, 15.5, [0, 0, 16, 10]), "map_wall": ({"own": "map_art", "wood": "crate"}, [sheet(-8, 24, 2, 22, 0.4, "own", [0, 0, 16, 10]), sheet(-9.5, 25.5, 0.5, 23.5, 0, "wood", [0, 0, 16, 16])]),
    "rolls": ({"own": "roll"}, [box((x, 0, z), (x + 2.6, h, z + 2.6), "own", None, {"origin": [x, 0, z], "axis": a, "angle": q}) for x, z, h, a, q in ((3, 3, 9, "z", 8), (7, 2.6, 12, "x", -7), (10, 5, 10, "z", -9), (4, 8, 11, "x", 7), (8, 9, 9, "z", -6), (10.5, 10, 12, "x", 5))]),
    "desk_sign": ({"own": "notice_small", "wood": "crate"}, [box((2, 0, 9), (14, 5, 10.8), "wood"), sheet(2.6, 13.4, 0.6, 4.4, 10.6, "own", [1.5, 1.2, 14, 1.8])]),
    "rug": flat("rug", -40, 56, -16, 32, [0, 0, 16, 8]), "rug_small": flat("rug", -16, 32, -4, 20, [0, 0, 16, 8]),
    "notice_board": ({"wood": "crate", "own": "written_board"}, big(1.6, [part((-1.5, -0.9, -0.49), (1.5, 0.9, -0.42), "wood"), part((-1.38, -0.78, -0.42), (1.38, 0.78, -0.39), "own", (0, 0, 16, 9))])),
    "chandelier": ({"iron": "lamp_iron", "wax": "pale_stone", "fire": "heart"}, big(1.6, [part((-0.04, 0, -0.04), (0.04, 0.4, 0.04), "iron")] + [part((-0.95, -0.06, -0.05), (0.95, 0.04, 0.05), "iron", (0, 0, 16, 1), turn={"origin": [0, 0, 0], "axis": "y", "angle": a}) for a in (-45, 0, 45, 90)] + [part((-0.4, -0.08, z), (0.4, 0.06, z + 0.08), "iron", (0, 0, 16, 1), turn={"origin": [0, 0, 0], "axis": "y", "angle": a}) for a in (-45, 0, 45, 90) for z in (-0.97, 0.89)]
        + [{**part((x - w, y0, z - w), (x + w, y1, z + w), tex, (0, 0, 2, 4)), **({"light_emission": 15} if tex == "fire" else {})} for x, z in ((0.93, 0), (-0.93, 0), (0, 0.93), (0, -0.93), (0.66, 0.66), (-0.66, 0.66), (0.66, -0.66), (-0.66, -0.66)) for w, y0, y1, tex in ((0.06, 0.06, 0.3, "wax"), (0.03, 0.3, 0.42, "fire"))])),
    "washing": ({"rope": "rope", "cloth": "pale_stone", "blue": "copper_hood"}, big(2.0, [part((-2, 0.4, -0.02), (2, 0.44, 0.02), "rope", (0, 0, 16, 1))] + [part((x, 0.42 - h, -0.03), (x + w, 0.42, 0.03), c) for x, w, h, c in ((-1.7, 0.6, 0.9, "cloth"), (-0.9, 0.45, 0.6, "cloth"), (-0.2, 0.8, 1.05, "cloth"), (0.9, 0.5, 0.75, "cloth"))])),
})
HOLO = {"green": ("#0c4a34", "#3fe0a0", "#d8ffee"), "yellow": ("#3c3a0a", "#ff7a1a", "#ffc070"), "orange": ("#5a2408", "#ff6a1a", "#ffd0a0"), "magenta": ("#6e0a62", "#f040e0", "#ffd0ff"), "blue": ("#0a2c5a", "#3a90ff", "#d4eaff")}
for _c in HOLO: MODELS[f"glow_{_c}"] = ({"pane": f"glow_{_c}"}, [{"from": [-4, 2, 8], "to": [20, 14, 8], "light_emission": 15, "shade": False, "faces": {"north": {"texture": "#pane", "uv": [0, 0, 16, 8]}}}])      # over a shop's door
_ends = lambda n, d: {"north": (0, 0, n, d), "south": (0, 0, n, d), "up": (0, 0, n, 1), "down": (0, 0, n, 1), "east": (0, 0, 1, d), "west": (0, 0, 1, d)}
MODELS["street_lamp"] = ({"iron": "lamp_iron", "glass": "lamp_glass"}, big(1.7, [part((-a, y0, -a), (a, y1, a), "iron") for a, y0, y1 in ((0.24, -2.4, -2.05), (0.17, -2.05, -1.5), (0.07, -1.5, 1.2), (0.13, -0.3, -0.16), (0.12, 0.75, 0.87), (0.2, 1.2, 1.28), (0.31, 1.92, 2.0), (0.2, 2.0, 2.14), (0.06, 2.14, 2.42))] + [part((-0.42, 0.95, -0.04), (0.42, 1.03, 0.04), "iron")]
    + [part((-0.24, 1.28, -0.24), (0.24, 1.92, 0.24), "glass", faces="north east south west")] + [part((x - 0.03, 1.28, z - 0.03), (x + 0.03, 1.92, z + 0.03), "iron") for x in (-0.25, 0.25) for z in (-0.25, 0.25)]))
for _e in MODELS["street_lamp"][1]:
    if _e["faces"]["north"]["texture"] == "#glass": _e["light_emission"] = 14
MODELS["gate_banner"] = ({"cloth": "banner"}, big(2.4, [part((-0.6, -3, -0.05), (0.6, 3, 0.05), "cloth", {"north": (0, 0, 3, 15), "south": (0, 0, 3, 15), "up": (0, 0, 3, 0.2), "down": (0, 14.8, 3, 15), "east": (0, 0, 0.2, 15), "west": (0, 0, 0.2, 15)})]))
MODELS["gate_crest"] = ({"cloth": "banner"}, big(1.0, [part((-0.8, -0.8, -0.05), (0.8, 0.8, 0.05), "cloth", {"north": (4, 0, 8, 4), "south": (4, 0, 8, 4), "up": (4, 0, 8, 0.2), "down": (4, 0, 8, 0.2), "east": (4, 0, 4.2, 4), "west": (4, 0, 4.2, 4)})]))
MODELS["sign_bar"] = ({"iron": "lamp_iron", "board": "hang_bar"}, [box((7.5, 14.2, 0), (8.5, 15.2, 16), "iron"), box((7.6, 11.5, 3), (8.4, 14.2, 3.6), "iron"), box((7.6, 11.5, 12.4), (8.4, 14.2, 13), "iron"), box((7.3, 3, 0.8), (8.7, 11.5, 15.2), "board", {"east": [0, 0, 16, 9], "west": [0, 0, 16, 9], **{s: [0, 0, 1, 9] for s in ("north", "south")}, "up": [0, 0, 16, 1], "down": [0, 0, 16, 1]})])
MODELS["signpost"] = ({"log": "gate_stake", "board": "gate_plank"}, big(1.8, [part((-0.14, -2.1, -0.02), (0.14, 1.75, 0.26), "log"), part((-0.14, -0.55, -0.3), (0.14, 1.75, -0.16), "log", (0, 0, 4, 16))] + [part((a, y, -0.16), (b, y + 0.36, -0.02), "board", _ends(16, 2)) for y, a, b in ((1.15, -2.3, 2.45), (0.79, -2.42, 2.36), (0.43, -2.36, 2.25), (0.07, -2.05, 1.95), (-0.29, -1.2, 0.9))]))
for _c in ("green",): MODELS[f"holo_{_c}"] = ({"pane": f"holo_{_c}"}, [{"from": [-14, 2, 8], "to": [30, 13, 8], "light_emission": 15, "shade": False, "faces": {s: {"texture": "#pane", "uv": [0, 0, 16, 4]} for s in ("north",)}}])      # (seen from the front only)


def halved(model):
    """The same at half its size, for what reaches further than a model may; it is shown twice as large."""
    q = lambda v: [round(8 + (a - 8) / 2, 4) for a in v]; return model[0], [{**e, "from": q(e["from"]), "to": q(e["to"]), **({"rotation": {**e["rotation"], "origin": q(e["rotation"]["origin"])}} if "rotation" in e else {})} for e in model[1]]
def ring(r0, r1, z1, z0=-0.5, n=15):
    """A moulding round the upper half of an arch, places in blocks."""
    w = math.pi * (r0 + r1) / 2 / n * 1.06; return [part((-w / 2, r0, z0), (w / 2, r1, z1 + 0.012 * (i % 2)), "stone", (0, 0, 16, 16 * (r1 - r0) / w), turn={"origin": [0, 0, 0], "axis": "z", "angle": round(90 - 180 * (i + 0.5) / n, 2)}) for i in range(n)]
MODELS.update({                                                # the great gate of Thirdrema: a round shaft one block high (shown as high as it has to be), and the arch
    "column": ({"stone": "fluted"}, big(1, round_post(0, 0.36, -0.5, 0.5, "stone"))), "gate_ring": ({"stone": "pale_stone"}, big(4, ring(3.9, 4.62, -0.1, -2.6) + ring(4.62, 5.08, 0.28) + ring(5.08, 5.45, 0.05)))})
for _k in ("stone_arch", "bay_window", "rug"): MODELS[_k] = halved(MODELS[_k])
MODELS.update(R.models(big, part))


def dump(path, obj): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(obj) + "\n", encoding="utf-8", newline="\n")


def main():
    T = RP / "slf" / "textures" / "block" / "town"; y, x = np.mgrid[0:N, 0:N]
    lamp = A.paint(LAMP, np.where((x < 3) | (x > 28), 0, 3.4 - np.abs(y - 18) / 9)); lamp[(x < 2) | (x > 29) | (y < 2) | (y > 29)] = IRON[1]
    oval = np.array(written(N, N, 0)); oval[:, :, :3] = (222, 214, 190); oval[np.hypot((x - 15.5) / 15.5, (y - 15.5) / 11) > 1] = 0; oval[(np.hypot((x - 15.5) / 15.5, (y - 15.5) / 11) > 0.84) & (oval[..., 3] > 0), :3] = (92, 80, 60); oval[14:16, 9:23, :3] = oval[18, 11:20, :3] = (110, 96, 74); items = np.zeros((64, 64, 4), np.uint8); items[:20] = np.array(written(64, 20, 0, "ITEM"))
    own = {"grass_edge": Image.fromarray(A.grass_edge(), "RGBA"), "pebble": rgba(A.paint(A.pal("#8c8478", "#a39b8d", "#b9b1a2", "#cbc4b5", "#dcd6c8"), 3.0 - y / 14)), "clay": rgba(A.paint(A.pal("#4a5260", "#626c7c", "#7b8696", "#959fac", "#b4bcc6"), 3.4 - x / 12 + 0.4 * np.sin(y * 0.8))), "fruit_red": fruit(("#6a1418", "#94222a", "#bc3a3c", "#dc625a", "#f09a88"), 1), "fruit_gold": fruit(("#7a5a14", "#a8821e", "#d0a834", "#e8c858", "#f6e498"), 2), "notice_big": written(N, N, 5, None, True), "notice_small": written(N, N, 6), "sign_oval": Image.fromarray(oval, "RGBA"), "sign_item": Image.fromarray(items, "RGBA")}
    own |= {"shingles": rgba(A.shingles(A.SHINGLE)), "trim_wood": rgba(A.paint(A.WEATHERED, 1.7 + 0.5 * np.sin(y * 1.3) + 0.4 * ((x * 3 + y * 7) % 13 < 2)))}
    grain = 2 + 0.7 * np.sin(x * 1.1 + 0.8 * np.sin(y / 5)) + 0.4 * ((x * 5 + y) % 19 < 2); own |= {"gate_log": rgba(A.paint(GATEWOOD, grain)), "gate_stake": rgba(A.paint(GATEWOOD, grain + 0.4)), "rope": rgba(A.paint(ROPE, 2 + 1.4 * np.sin((x + y) * 1.57))), "gate_exit": gate_board("EXIT"), "gate_name": gate_board("FIRSTIA"), "holo_green": holo(HOLO["green"]), "banner": banner(), "hang_bar": hang_bar(), "gate_plank": rgba(A.paint(GATEWOOD, 2.2 + 0.6 * np.sin(y * 1.4 + 1.5 * np.sin(x / 5)) - (y % 4 == 3) * 0.7)), **{f"glow_{c}": holo(q, 32) for c, q in HOLO.items()}}
    sea = np.sin(x / 5.1 + 1.2 * np.sin(y / 4)) + np.sin(y / 3.7 + x / 9); chart = A.paint(A.pal("#8a6a3c", "#a8854c", "#c4a264", "#d6ba80", "#e6d2a0"), 2.6 + 0.6 * sea); chart[sea > 1.35] = (88, 128, 74); chart[sea < -1.5] = (84, 120, 190); chart[:1] = chart[19:20] = (120, 90, 52)
    frame = lambda n, a, b: (x % n < a) | (y % n < a) | (x < b) | (x > N - 1 - b) | (y < b) | (y > N - 1 - b); bay = A.paint(A.pal("#5c7c94", "#7c9cb0", "#9cbaca", "#bcd4de", "#dcecf0"), 3.4 - (x + y) / 20); bay[frame(8, 1, 2)] = (112, 84, 52)
    Y, X = np.mgrid[0:64, 0:64]; teal = A.paint(A.pal("#3a5a6c", "#527a8e", "#6e9aac", "#92bac6", "#bcdce2"), 3.2 - (X + Y / 2) / 22); teal[(X % 10 < 2) | (Y % 12 < 2) | (X > 29) | (Y > 61)] = (34, 74, 90); teal[(X < 3) | (Y < 3) | ((X > 28) & (X < 32)) | (Y > 60)] = (24, 56, 70)
    rug = A.paint(A.pal("#5a1016", "#781820", "#96242a", "#ac3838", "#c45048"), 2 + 0.3 * np.sin(X * 1.7) + 0.3 * np.sin(Y * 1.3)); edge = np.minimum(np.minimum(X, 63 - X), np.minimum(Y, 31 - Y)); scroll = (np.abs(np.hypot((X - 32) / 1.8, Y - 16) - 5) < 0.8) | (np.abs(np.sin(X / 5) * 4 + 16 - Y) < 0.7) & (edge > 6); rug[(edge == 2) | (edge == 4) | scroll] = (206, 160, 74)
    flasks = np.zeros((32, 32, 3), np.uint8)
    for i, c in enumerate(("#27457a", "#2d6a58", "#3a3c78", "#7a4a2a")): flasks[:, 8 * i:8 * i + 8] = A.paint(A.pal(c, c, c, "#6a90b8", "#c8dce8"), 1.0 + 2.4 * (x[:, :8] == 1)); flasks[6:12, 8 * i + 1:8 * i + 7] = (226, 216, 184); flasks[8, 8 * i + 2:8 * i + 6] = (120, 100, 80)
    own |= {"fluted": rgba(A.paint(A.pal("#b9b3aa", "#cfcac2", "#dfdbd4", "#ebe8e2", "#f6f4f0"), 2.6 + 1.3 * np.sin(x * 2 * np.pi / 8))), "pale_stone": rgba(A.paint(A.pal("#a59c8a", "#bdb4a2", "#d2cab8", "#e2dccc", "#f0ece0"), 2.4 + 0.5 * np.sin(x * 2.1 + y) + 0.4 * ((x * 7 + y * 3) % 11 < 2))), "copper_hood": rgba(A.paint(A.pal("#6e3620", "#8e4a2c", "#ac6240", "#c67e58", "#dc9c78"), 2.2 + 0.8 * np.sin(x * 0.8))), "cork": rgba(A.paint(A.pal("#4e2a18", "#643a22", "#7a4a2c", "#8c5a38", "#a07048"), 2 + ((x * 7 + y * 13 + x * y) % 9) / 4 - 1)), "map_art": rgba(chart), "bay_pane": rgba(bay),
            "teal_window": rgba(teal), "rug": rgba(rug), "bottles": rgba(flasks), "roll": rgba(A.paint(A.pal("#9a8a68", "#b8a884", "#d0c29e", "#e2d8b8", "#f0e8d0"), 2.4 + 1.2 * np.cos(x * 0.8))), "written_board": written(N, 32, 5)}
    art = {**own, "lamp_iron": rgba(A.paint(IRON, 2 + 0.8 * np.sin(x * 1.7 + y))), "lamp_glass": rgba(lamp), "crate": rgba(np.transpose(planks(CRATE, 7), (1, 0, 2))), "greens_violet": greens(("#7a5ad0", "#9a7ae8", "#5a48b0"), 1), "greens_white": greens(("#f4f4ee", "#f0d860", "#ffffff"), 2), "greens_red": greens(("#e05038", "#f0c040", "#e88030", "#f4e070"), 3),
           **{f"awning_{c}": awning(p) for c, p in CLOTH.items()}, **{f"scallop_{c}": scallop(p) for c, p in CLOTH.items()}, **{f"sign_{i}": board(i) for i in ICONS}, "moon": moon(), "white_floor": white_floor(), "night_sky": night_sky(), "night_top": night_sky(True), "heart": rgba(A.paint(A.pal("#c08a18", "#e0b030", "#f4d058", "#fce890", "#fffbd0"), 1.5 + (x * 7 + y * 5) % 3)), **{f"shelf_{c}": rgba(A.paint(A.pal(*q), 4 - 3 * np.hypot(x - 15.5, y - 15.5) / 21 - 0.5 * ((x * 5 + y * 3) % 11 < 2))) for c, q in (("pink", ("#b0609c", "#d484b8", "#eca6cc", "#f8c6dc", "#fde4ee")), ("pale", ("#b89488", "#d8b8a8", "#ecd4c4", "#f8e8dc", "#fffaf2")))}, "shelf_rim": rgba(A.paint(A.pal("#c8a0b4", "#dcbccc", "#ecd6e0", "#f6e8ee", "#ffffff"), 2.0 + (np.arctan2(y - 15.5, x - 15.5) * 9 % 2 < 1))), **{f"petal_{c}": rgba(A.paint(p, 4 - 3.4 * np.hypot(x - 15.5, y - 15.5) / 21 - 0.7 * (np.abs((x - 15.5) * 0.7) % 5 < 1))) for c, p in PETALS.items()}}
    art |= R.art()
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
    for block, (look, word, draw) in WOOD.items():
        n = 1 if "lattice" in look else 6 if look in ("trodden_earth", "old_street") else 3; turns = (0, 90, 180, 270) if look == "trodden_earth" else (90,) if block == "purpur_block" else (0,)
        for i in range(n): save_png(rgba(draw(i)), T / f"{look}_{i}.png"); dump(B / f"{look}_{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"slf:block/town/{look}_{i}"}})
        states(block, {"": [{"model": f"slf:block/town/{look}_{i}", **({"y": q} if q else {})} for i in range(n) for q in turns]}); item(block, f"{look}_0"); names[block] = word
    for block, (part, word, n) in TOWN_WALL.items():
        for i in range(n):
            save_png(rgba(A.wall_part(part, i + 71)), T / f"wall_{part}_{i}.png"); s = f"slf:block/town/wall_{part}_{i}"
            dump(B / f"wall_{part}_{i}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": s}} if part in ("bricks", "foot") else {"parent": "minecraft:block/cube_column", "textures": {"side": s, "end": "slf:block/town/wall_bricks_0"}})
        states(block, {"": [{"model": f"slf:block/town/wall_{part}_{i}"} for i in range(n)]}); item(block, f"wall_{part}_0"); names[block] = word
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
    for i in range(2): save_png(Image.fromarray(spider_lily(3 + i)), T / f"spider_lily_{i}.png")          # the Hidden Garden's flower; the torchflower never grows in the wild
    save_png(Image.fromarray(spider_lily(8, True)), T / "spider_lily_top.png"); turn = {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}; face = lambda t, *s: {q: {"texture": t, "uv": [0, 0, 16, 16]} for q in s}
    for i in range(2):
        dump(B / f"spider_lily_{i}.json", {"ambientocclusion": False, "textures": {"particle": f"slf:block/town/spider_lily_{i}", "side": f"slf:block/town/spider_lily_{i}", "top": "slf:block/town/spider_lily_top"}, "elements": [
            {"from": [0.8, 0, 8], "to": [15.2, 16, 8], "rotation": turn, "shade": False, "light_emission": 9, "faces": face("#side", "north", "south")}, {"from": [8, 0, 0.8], "to": [8, 16, 15.2], "rotation": turn, "shade": False, "light_emission": 9, "faces": face("#side", "east", "west")},
            {"from": [0, 11 + i, 0], "to": [16, 11 + i, 16], "shade": False, "light_emission": 9, "faces": face("#top", "up", "down")}]})
    states("torchflower", {"": [{"model": f"slf:block/town/spider_lily_{i}", "y": 90 * a} for i in range(2) for a in range(2)]}); names["torchflower"] = "Red Spider Lily"
    dump(RP / "slf" / "models" / "item" / "town" / "spider_lily.json", {"parent": "minecraft:item/generated", "textures": {"layer0": "slf:block/town/spider_lily_0"}}); dump(RP / "minecraft" / "items" / "torchflower.json", {"model": {"type": "minecraft:model", "model": "slf:item/town/spider_lily"}})
    for look in glass.LOOKS:                                   # windows one can look through (tools/glass.py)
        for h in glass.HALVES: save_png(Image.fromarray(glass.picture(look, h == "upper"), "RGBA"), T / f"glass_{look}_{h}.png"); dump(B / f"glass_{look}_{h}.json", {"textures": {"all": f"slf:block/town/glass_{look}_{h}", "particle": f"slf:block/town/glass_{look}_{h}"}, "elements": glass.model(h == "upper")})
    states("iron_door", glass.blockstate()["variants"])
    L = RP / "slf" / "lang" / "en_us.json"; words = json.loads(L.read_text(encoding="utf-8")); new = {**words, **{f"block.minecraft.{d}": n for d, (_, n) in DOORS.items()}, **{f"block.minecraft.{b}": n for b, n in names.items()}}
    if new != words: L.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    dump(RP / "slf" / "font" / "magic_door.json", {"providers": [{"type": "bitmap", "file": "slf:block/town/r_door.png", "height": 132, "ascent": 129, "chars": ["\ue000"]}]})          # the magic door as a letter: 3.3 blocks high in a text_display
    print(f"gen_town: {len(DOORS)} doors, {len(MODELS)} models")


if __name__ == "__main__": main()
