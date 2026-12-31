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


def cliff(p, seed=1):
    """Bare rock as if painted with a broad brush: flat slanting strokes, a few cracks."""
    r = np.random.default_rng(seed); k = np.full((N, N), 2.4)
    for i in range(13):
        x, y, a, b = r.integers(N), r.integers(N), r.integers(9, 22), r.integers(3, 8); d = (0.9, -0.8, 0.9, -1.4)[i % 4]
        for j in range(a): w = b - (2 if j in (0, a - 1) else 0); k[(y + j) % N, (x - j // 2 + np.arange(max(w, 1))) % N] = 2.4 + d
    for i in range(3):
        x, y = r.integers(N), r.integers(N)
        for j in range(r.integers(8, 17)): k[(y + j) % N, (x - (j + 1) // 2) % N] = 0
    return paint(p, k)


BARK = pal("#101c18", "#1a2d22", "#26412c", "#345638", "#477046")


def blossoms(hues, seed=1):
    """Dark, mossy bark thick with small flowers."""
    r = np.random.default_rng(seed); k = 1.4 + 0.9 * np.sin(np.arange(N) * 2 * np.pi / 8)[None, :] * np.ones((N, 1))
    for _ in range(90): y, x = r.integers(N, size=2); k[y, x] += r.choice((-1, 1.3)); k[y, (x + 1) % N] += 0.8
    out = paint(BARK, k)
    for i in range(62):
        c = np.array(pal(hues[i % len(hues)])[0], float); y, x = r.integers(N, size=2); big = i % 3 == 0
        for a, b, q in (((0, 0, 1.25), (0, 1, 1), (1, 0, 1), (1, 1, 0.75)) if not big else ((0, 1, 1), (1, 0, 1), (1, 2, 1), (2, 1, 0.8), (1, 1, 1.5), (0, 2, 0.7), (2, 0, 0.7))): out[(y + a) % N, (x + b) % N] = np.clip(c * q, 0, 255)
    return out


def cap(p, seed=1): return paint(p, patches(seed, 7, (5, 12), (3, 7), 2.8, 0.9))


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


TOWN_TAN = pal("#a88468", "#c9a484", "#deba98", "#ebcdae", "#f6e0c6"); SAND = pal("#8d8263", "#b3a884", "#cbc09a", "#ddd4ae", "#ece4c4"); MARBLE = pal("#8d8a94", "#bdb9be", "#dfdcdb", "#eeebe8", "#fbf9f5")


WALL_TAN = pal("#b08c66", "#d9b88e", "#eccda4", "#f6dfbb", "#fff0d6"); TRIM = pal("#6a5236", "#8d7049", "#a88858", "#bf9f6c", "#d6b985"); SLIT = pal("#2c3448", "#46536e", "#64748f", "#93a4b8", "#c3d0dc")


def wall_part(what, seed=1):
    """Secondil's town wall, after the anime. bricks; ledge: a thin moulding along the top edge; foot: the plaster it stands on; corbels: what the top of a tower rests on; slit: a tall narrow window in its frame; arch: the round top of one."""
    if what == "foot": return plaster(TRIM, seed)
    x, y = grid(); out = small_bricks(WALL_TAN, seed)[..., :3].copy()
    if what == "ledge": out[:4] = TRIM[[3, 2, 1, 0]][:, None]
    if what == "corbels":
        out[:3] = TRIM[[3, 2, 1]][:, None]; deep = y >= 3; under = deep & (y < 20); out[under] = (out[under] * 0.62).astype(np.uint8); tooth = under & (x % 16 >= 4) & (x % 16 < 12) & (y < 17); out[tooth] = WALL_TAN[3]; out[tooth & (x % 16 == 11)] = WALL_TAN[1]; out[tooth & (y == 16)] = WALL_TAN[0]
    if what in ("slit", "arch"):
        a = np.abs(x - 15.5); hole = a < 5; frame = a < 8
        if what == "arch": q = np.hypot(x - 15.5, y - 16.0); hole = np.where(y < 16, q < 5, hole); frame = np.where(y < 16, q < 8, frame)
        out[frame] = TRIM[2]; out[frame & (x < 15)] = TRIM[3]; v = np.where(x < 16, 3.0, 2.4) - (y % 16) / 16; v[(y % 16 == 0) | (a < 1)] = 0; out[hole] = paint(SLIT, v)[..., :3][hole]
    return out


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


# ---- the house fronts of Thirdrema
SAGE = pal("#8b8f78", "#a5a98f", "#c2c5ab", "#cbceb4", "#d3d5be"); OCHRE = pal("#8a7450", "#a68f64", "#c7b184", "#d0bb8e", "#d8c59a"); GREY = pal("#76808f", "#8e98a7", "#b0bac6", "#bac3ce", "#c4ccd6"); ROSE = pal("#b58f90", "#cdaaa8", "#e7cfca", "#eed8d3", "#f3e0db")
REDWOOD = pal("#4a2219", "#6b3526", "#864837", "#9d5c48", "#b4735c"); FRAME = pal("#553718", "#7b5527", "#9d7238", "#b98b4c", "#d0a768"); CHALK = pal("#7c8492", "#a4abb5", "#cdd1d6", "#e6e8ea", "#fbfbfa")
GLASS = pal("#2d4a72", "#446f9f", "#6595c4", "#8dbade", "#cbe3f3"); GREEN = pal("#113829", "#1b523d", "#297054", "#3a8968", "#56a583"); PLUM = pal("#291a22", "#3e2832", "#553846", "#6d4a5a", "#866070"); TAN = pal("#928776", "#9e927f", "#a99d8a", "#b4a895", "#c0b4a1"); JOINT = np.array([184, 177, 160], np.uint8)


def pane(frame, high):
    """Half of a window two blocks high: a frame as wide as the block, two by four panes of sky-coloured glass, a lintel above or a sill below."""
    x, y = grid(); Y = y + (0 if high else N); g = np.where((x + Y) % 27 < 5, 3.6, np.where((x + Y) % 27 < 7, 2.8, 2.0)) + (Y < 14) * 0.7 - (Y > 48) * 0.6; out = paint(GLASS, g); k = np.full((N, N), -1.0)
    def bar(m, light): k[m] = light
    for yy in (18, 32, 46): bar(np.abs(Y - yy + 0.5) < 1, 3)
    for xx in (15, 16): bar(x == xx, 3.4 if xx == 15 else 1.6)
    for a, b in ((0, 5), (27, 32)): bar((x >= a) & (x < b), 2.6)
    bar((x == 0) | (x == 31), 0); bar(x == 1, 3.8); bar(x == 4, 1); bar(x == 27, 3.6)
    if high: bar(y < 6, 3); bar(y == 0, 4); bar(y == 5, 1); bar((y == 6) & (x > 4) & (x < 27), 0)
    else: bar(y > 25, 3.2); bar(y == 25, 1); bar(y == 26, 4); bar(y == 31, 0)
    m = k >= 0; out[m] = paint(frame, k)[m]; m = (Y == 7) & (x > 4) & (x < 27) & ~((x == 15) | (x == 16)); out[m] = GLASS[0]; return out


def shutters(p):
    """Two closed shutters with slats, one leaf beside the other."""
    x, y = grid(); u = x % 16; k = np.array([3.6, 2.4, 0.8])[y % 3]; k = np.where((u < 3) | (u > 12) | (y < 3) | (y > 28), 2.6, k); k[(u == 0) | (y == 0)] = 3.8; k[(u == 15) | (y == 31)] = 0; k[((u == 3) | (u == 12)) & (y > 3) & (y < 28)] = 1; return paint(p, k)


def band(p, wood, w, seed=1):
    """Plaster with a beam lying across its middle, and the shadow under it."""
    out = plaster(p, seed); a = 16 - w // 2; out[a:a + w] = beam(wood, 0, w, "x", seed); out[a + w:a + w + 2] = out[a + w:a + w + 2] * 0.78
    if w > 9: out[a + 3] = wood[4]; out[a + w - 4] = wood[0]
    return out


def upright(p, wood, w, seed=1): out = plaster(p, seed); a = 16 - w // 2; out[:, a:a + w] = beam(wood, 0, w, "y", seed); return out
def braces(p, wood):
    """Between two beams: a short post with a brace to each side, as over every floor of the tall timber house by the gate."""
    out = plaster(p, 3); x, y = grid()
    for s in (-1, 1): d = s * (x - 15.5) * 1.35 + (y - 26); m = (np.abs(d) < 3.6) & (s * (x - 15.5) > 0); out[m] = paint(wood, np.where(d < -1.6, 3.2, np.where(d > 1.8, 0.8, 2)))[m]
    out[:, 13:19] = beam(wood, 0, 6, "y", 2); out[:5] = beam(wood, 0, 5, "x", 3); out[27:] = beam(wood, 0, 5, "x", 4); return out


def street(seed):
    """Long bricks laid across the street, each a slightly different tan, one in eight dull pink or ochre, with pale joints."""
    r = np.random.default_rng(seed + 70); out = np.zeros((N, N, 3), np.uint8); out[:] = JOINT; tint = np.array([[0, 0, 0], [5, -1, -7], [-7, -5, -3], [-13, -12, -9], [7, 6, 3], [2, 2, 2], [-4, -4, -4], [7, -7, -5]])
    for row in range(4):
        for c in range(2):
            xs = (8 * (row % 2) + 16 * c + np.arange(15)) % N; b = r.integers(1, 4); t = tint[r.integers(8)]; k = np.full((7, 15), float(b)); k[0] += 1; k[-1] -= 1
            for _ in range(3): k[r.integers(1, 6), r.integers(0, 14)] -= 1
            out[np.ix_(row * 8 + np.arange(7), xs)] = np.clip(paint(TAN, k).astype(int) + t, 0, 255)
    return out


COBBLED = pal("#94816a", "#a79684", "#b4a697", "#bfb1a1", "#c7b29c"); PALE_JOINT = pal("#d0c1b0")[0]        # a friend of the owner's own browns: in the anime the sunlit street is #b6a695, its joints #d0c1b0


def old_street(seed):
    """Thirdrema's streets as in the anime: long and short flat bricks, thin pale joints, a few bricks dull pink or ochre."""
    r = np.random.default_rng(seed + 530); out = np.zeros((N, N, 3), np.uint8); out[:] = PALE_JOINT
    odd = {1: ("pink",), 2: ("ochre",), 4: ("pink", "ochre")}.get(seed % 6, ()); inner = [(q, i) for q, m in enumerate((2, 3, 2, 3)) for i in range(m - 1)]; special = dict(zip([inner[i] for i in r.permutation(len(inner))], odd))        # which bricks are coloured: about one in eight
    for row, joints in enumerate(((7, 23), (2, 13, 24), (9, 21), (4, 14, 26))):
        for i, (a, b) in enumerate(zip(joints, (*joints[1:], joints[0] + N))):
            over = b >= N; w = b - a - 1; k = np.full((7, w), 2.0 if over else 2 + r.choice([-0.35, 0, 0, 0.35])); k[-1] -= 0.75; k[0, r.integers(0, w - 3):] += 0.6        # over: it goes on in the next block, so it is always plain
            for _ in range(2): y, x = r.integers(1, 6), r.integers(1, w - 3); k[y, x:x + r.integers(2, 4)] -= 0.8
            hue = {"pink": (-7, -19, -18), "ochre": (-5, -9, -23)}.get(special.get((row, i))) or ((0, 0, 0) if over else ((-9, -9, -8), (4, 4, 3), (0, 0, 0), (0, 0, 0), (-4, -4, -3))[r.integers(5)])
            out[np.ix_(row * 8 + np.arange(7), (a + 1 + np.arange(w)) % N)] = np.clip(paint(COBBLED, k).astype(int) + hue, 0, 255)
    return out


WEATHERED = pal("#5b5243", "#786d5a", "#91856f", "#a59a84", "#b9af9a"); MUNTIN = pal("#6a6354", "#8a8270", "#cfc9b2", "#e6e1cc", "#f4f0de"); DIM = pal("#33424f", "#43566a", "#546b80", "#6c8598", "#93a9b6"); SANDY = pal("#8d7b60", "#ad9b7e", "#c2b195", "#d0c1a6", "#dfd3bb")


def clapboard(p, seed=1):
    """Firstia's walls: weathered boards laid over one another, eight pixels each, with a butt joint here and there."""
    x, y = grid(); r = np.random.default_rng(seed + 90); u = y % 8; k = np.array([3.4, 2.7, 2.4, 2.3, 2.2, 2, 1.5, 0])[u] + np.array([0.1, -0.35, 0.3, -0.1])[y // 8]
    for i in range(4):
        for _ in range(3): a, b, c = r.integers(0, 24), r.integers(5, 14), r.integers(2, 6); k[8 * i + c, a:a + b] -= 0.8
        if i % 2 == seed % 2: j = r.integers(4, 28); k[8 * i:8 * i + 7, j] = 0.6
    return paint(p, k)


def upright_boards(p, seed=1): return np.transpose(clapboard(p, seed + 3), (1, 0, 2))[:, ::-1]
def lattice(wall, row):
    """A window with pale bars, two panes wide: the lower half, the upper half, or a small one by itself (row 0, 1, 2)."""
    x, y = grid(); Y = y + {0: N, 1: 0, 2: 0}[row]; end = N if row == 2 else 2 * N; out = paint(DIM, 2.2 - (x + Y) / 40 + ((x + Y) % 23 < 5) * 1.0); bars = (15, 16)
    for q in (range(7, end - 6, 9) if row == 2 else (14, 24, 34, 44)): m = np.abs(Y - q - (row == 2) * 0) < 1; out[m] = MUNTIN[3]
    out[(x == bars[0]) | (x == bars[1])] = MUNTIN[3]; side = np.minimum(np.minimum(x, 31 - x), np.minimum(Y, end - 1 - Y))
    out[side == 5] = MUNTIN[1]; out[side == 4] = MUNTIN[4]; out[side == 3] = MUNTIN[2]; m = side < 3; out[m] = paint(wall, np.where(side == 0, 0, np.where(side == 2, 1, 2.6)))[m]; return out

LIME = pal("#a99f86", "#c4baa0", "#d8cfb6", "#e3dbc4", "#ece6d2"); TIMBER = pal("#31271e", "#44372a", "#574738", "#6b5947", "#7f6b56")


def framed(kind, s=1):
    """Aged plaster with thin dark timbers: "post" on both edges, "beam" along the bottom, "brace" a slanting one between posts."""
    x, y = grid(); out = plaster(LIME, s + 3); r = np.random.default_rng(s); grain = r.random((N, N)) < 0.12
    def wood(m, v): k = 2.0 + (v == 0) * 1.4 - (v >= 6) * 1.6 - grain * 0.8; out[m] = paint(TIMBER, k)[m]
    if kind == "brace": v = np.floor(x * 0.72 + y * 0.72 - 19.5); wood((v >= 0) & (v < 7), v)
    if kind in ("post", "brace"): wood(x < 5, x + (x == 4) * 6); wood(x > 26, x - 27 + (x == 31) * 6)
    if kind == "beam": wood(y > 22, (y - 23) * 0.75); wood(y < 3, y * 3.0)
    return out


SHINGLE = pal("#303a34", "#404c45", "#515e55", "#647166", "#7b877b")


def shingles(p, seed=1):
    """Wooden shingles: four courses, each board a little lighter or darker, with a shadow under every course."""
    r = np.random.default_rng(seed + 50); k = np.zeros((N, N))
    for row in range(4):
        i = -(row * 3) % 7 - 7
        while i < N:
            w = r.integers(4, 8); v = r.uniform(1.5, 3.1)
            for j in range(max(i, 0), min(i + w, N)): k[8 * row:8 * row + 8, j] = v; k[8 * row + 1:8 * row + 8, j] -= 1.1 * (j == i)
            i += w
        k[8 * row] -= 1.2; k[8 * row + 7] += 0.5
    return paint(p, k)


GRASS = pal("#46602a", "#526e31", "#5e7d39", "#6b8d42", "#7ba04e")


def trodden(p, seed=1):
    """A sandy street, walked bare: browner where it is worn, in soft shapes that end before the block does, so that no grid shows; a few scuffs."""
    r = np.random.default_rng(seed + 60); x, y = grid(); out = paint(p, np.full((N, N), 2.0))[..., :3].astype(float); brown = np.array([172, 146, 112.0]); w = np.zeros((N, N))
    for _ in range(4): a, b, u, v = r.uniform(7, 25), r.uniform(7, 25), r.uniform(4, 9), r.uniform(2.5, 5); w = np.maximum(w, np.clip(1.25 - np.hypot((x - a) / u, (y - b) / v), 0, 0.75))
    w *= np.clip(np.minimum(np.minimum(x, y), N - 1 - np.maximum(x, y)) / 3, 0, 1); w = np.round((w + 0.12 * r.random((N, N))) * 4) / 4 * 0.8; out = out * (1 - w[..., None]) + brown * w[..., None]
    for _ in range(4): a, b, n = r.integers(2, 22), r.integers(2, 30), r.integers(3, 8); out[b, a:a + n] = p[1]; out[b + 1, a + 1:a + n] = p[3]
    return out.astype(np.uint8)


def grass_edge(seed=1):
    """Blades of grass seen from above, reaching over the edge of a path; the rest is clear."""
    r = np.random.default_rng(seed); out = np.zeros((N, N, 4), np.uint8); long = np.clip(8 + 5 * np.sin(np.arange(N) * 2 * np.pi / N * 2 + 1) + r.integers(-5, 6, N), 1, 20).astype(int)
    for i, n in enumerate(long): out[:n, i, :3] = GRASS[np.clip(r.integers(0, 4, n) + (np.arange(n) > n - 3), 0, 4)]; out[:n, i, 3] = 255
    return out


def flags(p, seed=1):
    """Big rough slabs of every shape, set in pale mortar."""
    r = np.random.default_rng(seed + 70); g = [(i * 10.67 + r.uniform(1, 9), j * 10.67 + r.uniform(1, 9), r.choice([-0.7, 0, 0.3, 0.8])) for i in range(3) for j in range(3)]; x, y = grid(); D = np.array([np.hypot((x - a + 16) % N - 16, ((y - b + 16) % N - 16) * 1.15) for a, b, _ in g]); o = np.argsort(D, axis=0); d = np.take_along_axis(D, o[1:2], 0)[0] - np.take_along_axis(D, o[:1], 0)[0]
    k = 2.6 + np.array([q[2] for q in g])[o[0]] - (d < 3.2) * 0.8; k[d < 1.5] = 0; return paint(p, k)


ART = {
    "oak_window_low": lambda s: pane(FRAME, False), "oak_window_high": lambda s: pane(FRAME, True), "white_window_low": lambda s: pane(CHALK, False), "white_window_high": lambda s: pane(CHALK, True), "green_shutters": lambda s: shutters(GREEN), "plum_shutters": lambda s: shutters(PLUM),
    "sage_plaster": lambda s: plaster(SAGE, s + 11), "ochre_plaster": lambda s: plaster(OCHRE, s + 21), "grey_plaster": lambda s: plaster(GREY, s + 31), "rose_plaster": lambda s: plaster(ROSE, s + 41),
    "sage_beam": lambda s: band(SAGE, DARK, 14), "ochre_beam": lambda s: band(OCHRE, DARK, 14, 2), "grey_beam": lambda s: band(GREY, DARK, 14, 3), "cream_beam": lambda s: band(CREAM, REDWOOD, 8, 4), "rose_beam": lambda s: band(ROSE, REDWOOD, 8, 5),
    "cream_post": lambda s: upright(CREAM, REDWOOD, 6), "rose_post": lambda s: upright(ROSE, REDWOOD, 6, 2), "cream_braces": lambda s: braces(CREAM, REDWOOD), "street_bricks": street,
    "tan_flagstones": lambda s: flags(pal("#6f6150", "#94846b", "#ab9b80", "#beae92", "#d1c3a8"), s), "grey_house_bricks": lambda s: small_bricks(pal("#6b665f", "#827c73", "#979085", "#aca598", "#c2bbad"), s + 7), "warm_paving": lambda s: slabs(pal("#a39a8b", "#b9af9e", "#cdc3b1", "#dad1c0", "#e7dfd0"), BRICK, s + 3, 0.7), "dark_boards": lambda s: upright_boards(pal("#2a211c", "#3c3029", "#50423a", "#66564b", "#7f6d60"), s),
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
