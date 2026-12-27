"""The textures of the building blocks (tools/gen_blocks.py), 32 x 32: half a vanilla pixel, like everything else (STYLE.md). They repeat without a seam.

    python tools/block_art.py out.png      every texture, 3 x 3 blocks each, to judge how a wall of it looks
"""
from __future__ import annotations
import sys
import numpy as np
from PIL import Image

N = 32
def pal(*c): return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in c], np.uint8)
CREAM = pal("#bba88c", "#dccba9", "#efe3c6", "#fbf2db", "#fffaeb"); BEIGE = pal("#a5835f", "#c79f78", "#dfbb93", "#efd2ab", "#fae6c8")
OAK = pal("#4a2f20", "#6a4730", "#8a6142", "#a57b56", "#bf966e"); DARK = pal("#22160f", "#34231a", "#4a3324", "#614533", "#785843")
RED = pal("#5e1a1c", "#86282a", "#ad3a38", "#cc5248", "#e2725e"); ORANGE = pal("#6b2f1c", "#91452a", "#b5603a", "#cf7e50", "#e29d6c"); BLUE = pal("#627182", "#8899a8", "#adbcc8", "#ced9e0", "#ebf1f3")
PALE = pal("#8f8f99", "#a9a8ae", "#c1bfc0", "#d5d2cf", "#e6e3dc"); STONE = pal("#4f4c52", "#67636a", "#7f7b7f", "#979292", "#aeaaa6"); PALACE = pal("#4f1218", "#741d22", "#96292c", "#b33d39", "#cb5a4e")
PAPER = pal("#b9b3a6", "#d6d1c2", "#eae6da", "#f7f4ea", "#fffdf6"); WHITE = pal("#a9aab8", "#c6c7d1", "#dddee3", "#eeeeef", "#fbfbf8")


def paint(p, k): return p[np.clip(np.round(k), 0, 4).astype(int)]
def grid(): return np.meshgrid(np.arange(N), np.arange(N))        # x, y
def patches(seed, n, w, h, base=3, amt=1):
    """A calm surface with a few flat patches (they wrap round the edge)."""
    r = np.random.default_rng(seed); k = np.full((N, N), float(base))
    for i in range(n):
        x, y, a, b = r.integers(N), r.integers(N), r.integers(w[0], w[1] + 1), r.integers(h[0], h[1] + 1); d = amt if i % 2 else -amt
        for j in range(b): c = 1 if j in (0, b - 1) else 0; k[(y + j) % N, (x + c + np.arange(max(1, a - 2 * c))) % N] = base + d
    return k


def tiles(p, seed=1):
    """Rounded roof tiles, in rows that overlap: light on the left of each, dark below it."""
    x, y = grid(); r = np.random.default_rng(seed); row = y // 8; u = (x + 4 * (row % 2)) % 8; v = y % 8; k = np.array([1, 3, 4, 3, 3, 2, 2, 1])[u].astype(float)
    k -= (v == 0) * 1.0; k += (v == 6) * 0.6; k[v == 7] = np.where((u[v == 7] == 0) | (u[v == 7] == 7), 0, 1)
    t = r.choice([-0.45, 0, 0, 0, 0.45], (4, 5)); t[:, 4] = t[:, 0]; col = (x + 4 * (row % 2)) // 8; col = np.where(row % 2 == 1, col % 4, col); return paint(p, k + t[row, col] * 1.1)


def plaster(p, seed=1): return paint(p, patches(seed, 4, (7, 13), (2, 4), 3, 0.9))
def beam(p, x0, x1, along, seed=0):
    """Shades of a beam `x1 - x0` wide: a light edge, a dark one and long grain lines."""
    w = x1 - x0; r = np.random.default_rng(seed + 9); k = np.full((N, w), 2.0); k[:, 0] = 3; k[:, -1] = 0.6
    if w > 3:
        for _ in range(3): a, b, c = r.integers(N), r.integers(5, 13), r.integers(1, w - 1); k[(a + np.arange(b)) % N, c] = 1.2
    return paint(p, k if along == "y" else k.T)


def timber(p, wood, seed=1, cross=True):
    """Plaster in a frame of beams, with a brace from corner to corner."""
    out = plaster(p, seed); x, y = grid()
    if cross:
        for flip in (0, 1):
            d = (x - y) if not flip else (x + y - 31); m = np.abs(d) <= 2; k = np.where(d == (2 if flip else 2), 0.6, np.where(d == -2, 3, 2)); out[m] = paint(wood, k)[m]
    out[4:6, 4:28] = out[4:6, 4:28] * 0.9
    out[:, :4] = beam(wood, 0, 4, "y", seed); out[:, 28:] = beam(wood, 0, 4, "y", seed + 1); out[:4] = beam(wood, 0, 4, "x", seed + 2); out[28:] = beam(wood, 0, 4, "x", seed + 3); return out


def slabs(p, rects, seed=1, gap=0, bevel=True):
    """Cut stones: each rect (x, y, w, h) with a gap round it, a light upper left edge and a dark lower right one."""
    r = np.random.default_rng(seed); k = np.full((N, N), float(gap))
    for x, y, w, h in rects:
        b = 2.6 + r.choice([-0.7, 0, 0, 0.7]); q = np.full((h - 1, w - 1), b)
        if bevel: q[0] += 1; q[:, 0] += 1; q[-1] -= 1; q[:, -1] -= 1
        if w > 8 and h > 6: a, c = r.integers(2, w - 6), r.integers(2, h - 3); q[c:c + 2, a:a + 4] -= 0.7
        k[np.ix_((y + np.arange(h - 1)) % N, (x + np.arange(w - 1)) % N)] = q
    return paint(p, k)


PAVE = ((0, 0, 16, 10), (16, 0, 16, 16), (0, 10, 10, 12), (10, 16, 12, 16), (22, 16, 10, 9), (22, 25, 20, 7), (10, 10, 6, 6)); PAVE = PAVE[:-2] + ((22, 25, 10, 7), (10, 10, 6, 6), (0, 22, 10, 10))
BRICK = tuple((x + 8 * (r % 2), 8 * r, 16, 8) for r in range(4) for x in (0, 16)); BIG = ((0, 0, 20, 16), (20, 0, 12, 16), (8, 16, 24, 16), (0, 16, 8, 16)); SETTS = tuple((x + 4 * (r % 2), 8 * r, 8, 8) for r in range(4) for x in (0, 8, 16, 24))


def boards(p, seed=1):
    """The palace's red boards: upright, eight pixels each, under a rail."""
    x, y = grid(); r = np.random.default_rng(seed); k = np.array([3, 2, 2, 2, 2, 2, 1, 0])[x % 8].astype(float); k += np.array([0, 0.5, -0.5, 0.4])[x // 8]
    for i in range(4): a, b = r.integers(8, 24), r.integers(5, 10); k[a:min(30, a + b), i * 8 + 2 + i % 3] -= 0.9
    k[:4] = np.array([4, 3, 2, 0.4])[:, None]; k[30:] = np.array([2.6, 0.6])[:, None]; return paint(p, k)


def paper(p, wood):
    """A paper window: thin red bars before white paper, brighter towards the middle."""
    x, y = grid(); out = paint(p, 2.6 + 1.2 * (np.hypot(x - 15.5, y - 15.5) < 11)); bar = np.isin(x, (8, 15, 22)) | np.isin(y, (11, 20)); out[bar] = wood[2]
    out[:2] = wood[3]; out[-2:] = wood[1]; out[:, :2] = wood[3]; out[:, -2:] = wood[1]; return out


def rabbit(p, wood):
    """A round window's worth of plaster with the crest of Rabituza: a white rabbit's head in a red disc."""
    x, y = grid(); out = plaster(CREAM, 5); d = np.hypot(x - 15.5, y - 15.5); out[d < 13.5] = wood[1]; out[d < 12.3] = wood[2]; w = np.zeros((N, N), bool)
    w |= ((x - 15.5) / 6) ** 2 + ((y - 19.5) / 4.7) ** 2 <= 1
    for s in (-1, 1): w |= (np.abs((x - 15.5) * s - 3.0 - (15 - y) * 0.12) <= 1.6) & (y >= 6) & (y <= 17)
    out[w] = p[4]; out[w & (y > 21)] = p[2]
    for s in (13, 17): out[18:20, s:s + 2] = wood[0]
    return out


def ends(wood): return np.concatenate([beam(wood, 0, 8, "y", i) for i in range(4)], 1)


SAND = pal("#8d8263", "#b3a884", "#cbc09a", "#ddd4ae", "#ece4c4"); MARBLE = pal("#8d8a94", "#bdb9be", "#dfdcdb", "#eeebe8", "#fbf9f5")


def small_bricks(p, seed=1):
    """Six low courses of small bricks to a block, each a little different in shade."""
    r = np.random.default_rng(seed + 40); k = np.zeros((N, N)); y = 0
    for row, h in enumerate((5, 5, 6, 5, 5, 6)):
        x = 5 * (row % 2)
        for w in (11, 11, 10):
            at = (x + np.arange(w - 1)) % N; b = 2 + r.choice([-0.8, 0, 0, 0.6, 0.9]); k[y:y + h - 1, at] = b; k[y, at] = b + 0.8; k[y + h - 2, at[-3:]] = b - 0.7; x += w
        y += h
    return paint(p, k)


def capital(p):
    """The head of a column: a slab on top, two scrolls, and leaves that curl outwards below."""
    x, y = grid(); k = np.full((N, N), 1.0); k[:4] = 4; k[4] = 0; k[5:7] = 3; k[7] = 0.5
    for cx in (6, 25):
        d = np.hypot(x - cx, y - 12); k = np.where(d < 5.2, np.where((d > 3.6) | (d < 1.4), 4, 0.6), k)
    for cx, top, h, w in ((16, 9, 12, 4), (4, 18, 9, 4), (12, 18, 9, 4), (20, 18, 9, 4), (28, 18, 9, 4)):
        t = (y - top) / h; m = (t >= 0) & (t <= 1) & (np.abs(x - cx) <= w * np.sin(np.pi * np.clip(0.25 + t * 0.7, 0, 1))); k = np.where(m, np.where(x == cx, 1.2, np.where(x < cx, 4, 2.4)), k)
    k[28] = 0.5; k[29:31] = 4; k[31] = 2; return paint(p, k)


def dentils(p):
    """A moulding in steps with a row of small teeth under it."""
    x, y = grid(); k = np.full((N, N), 3.0)
    for a, b, v in ((0, 5, 4), (5, 6, 0.5), (6, 10, 3.4), (10, 11, 1), (11, 13, 4), (13, 14, 0.5), (22, 23, 0.8), (23, 26, 4), (26, 27, 1), (27, 31, 3), (31, 32, 1.4)): k[a:b] = v
    u = x % 8; k[14:22] = np.where(u < 5, np.where(u == 0, 4, np.where(u == 4, 2, 3.4)), 0)[14:22]; return paint(p, k)


def garland(p):
    """A sunk panel with a garland hung between two rosettes."""
    x, y = grid(); k = np.full((N, N), 2.0); k[:3] = 4; k[3] = 0.8; k[29:] = 3.4; k[28] = 4; k[:, 0] = np.maximum(k[:, 0], 3)
    c = 9 + 13 * (1 - ((x - 15.5) / 12.5) ** 2); d = y - c; m = (np.abs(d) < 3.2) & (np.abs(x - 15.5) < 12.5); k = np.where(m, np.where(d < -1.4, 4, np.where(d > 1.4, 0.4, np.where((x + y) % 4 < 2, 3.2, 1.6))), k)
    for cx in (4, 27): d = np.hypot(x - cx, y - 9); k = np.where(d < 3.8, np.where(d < 1.2, 1, np.where(d < 2.9, 4, 0.6)), k)
    return paint(p, k)


ART = {
    "city_wall_bricks": lambda s: small_bricks(SAND, s), "smooth_marble": lambda s: paint(MARBLE, patches(5, 4, (9, 15), (1, 3), 3, 0.6)), "carved_capital": lambda s: capital(MARBLE), "dentil_moulding": lambda s: dentils(MARBLE), "carved_frieze": lambda s: garland(MARBLE),
    "red_roof_tiles": lambda s: tiles(RED, s), "cream_plaster": lambda s: plaster(CREAM, s), "rabbit_crest": lambda s: rabbit(WHITE, RED), "timbered_cream_plaster": lambda s: timber(CREAM, OAK, s),
    "pale_paving": lambda s: slabs(PALE, PAVE, s, 0.6), "white_town_bricks": lambda s: slabs(WHITE, BRICK, s, 0.4), "palace_boards": lambda s: boards(PALACE, s), "palace_wood": lambda s: ends(PALACE), "palace_roof_tiles": lambda s: tiles(BLUE, s), "paper_window": lambda s: paper(PAPER, PALACE),
    "orange_roof_tiles": lambda s: tiles(ORANGE, s), "warm_plaster": lambda s: plaster(BEIGE, s), "timbered_warm_plaster": lambda s: timber(BEIGE, DARK, s), "grey_setts": lambda s: slabs(STONE, SETTS, s, 0), "grey_town_stone": lambda s: slabs(STONE, BIG, s, 0.2),
    "oak_ends": lambda s: ends(OAK), "dark_ends": lambda s: ends(DARK), "palace_ends": lambda s: ends(PALACE),
}


def draw(name, seed=1): return Image.fromarray(ART[name](seed).astype(np.uint8), "RGB").convert("RGBA")


if __name__ == "__main__":
    c = 5; k = 3; out = Image.new("RGB", (c * (N * 3 + 6) * k, -(-len(ART) // c) * (N * 3 + 6) * k), (40, 44, 56))
    for i, n in enumerate(ART):
        w = Image.new("RGB", (N * 3, N * 3))
        for a in range(3):
            for b in range(3): w.paste(draw(n, 1 + (a + 2 * b) % 2).convert("RGB"), (a * N, b * N))
        out.paste(w.resize((N * 3 * k, N * 3 * k), Image.NEAREST), (i % c * (N * 3 + 6) * k + 9, i // c * (N * 3 + 6) * k + 9))
    out.save(sys.argv[1])
