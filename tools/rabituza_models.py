"""Rabituza's own models for tools/gen_town.py: barrel roofs, round windows, white gable boards, the arena's gates, the magic door and what stands in the
inn. Places are in blocks from the middle (`big`: the number is how large it is shown); tools/world/rabituza.py puts them up."""
from __future__ import annotations
import math

import numpy as np
from PIL import Image

import block_art as A

TILE = A.pal("#7e2430", "#a83642", "#c74b52", "#dc6a68", "#ee9088"); SNOW = A.pal("#a8adb8", "#c6cbd3", "#dfe3e8", "#f0f2f4", "#ffffff"); TIMBER = A.pal("#2a211c", "#3c3029", "#50423a", "#66564b", "#7f6d60")
BRICK = A.pal("#6b665f", "#827c73", "#979085", "#aca598", "#c2bbad"); SAND = A.pal("#8d7c65", "#a7957a", "#bcaa8d", "#cebea2", "#dfd2b9"); GLASS = A.pal("#44606c", "#5f7f8a", "#7f9fa8", "#a3bdc2", "#cbdcdd")
ROSE = A.pal("#a02c48", "#bd3f5a", "#d0566e", "#de7286", "#ee9cab"); GOLD = A.pal("#a87c34", "#c89c4c", "#e0ba6c", "#f0d490", "#fcecc0"); FLAME = A.pal("#7c1c1c", "#9c2c28", "#b84038", "#cc5a4c", "#e07c68"); POST = A.pal("#5c4e38", "#766548", "#8f7c5a", "#a8946e", "#c0ad86")
BARRELS = {(3, 9), (3, 11), (4, 9), (4, 11), (5, 11)}; VERGES = (2, 3, 4, 5, 6); OUT = 0.78                 # half the width of the house, its depth; how far a barrel roof reaches past the wall


def rgba(a, m=None): return Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8) if m is None else m.astype(np.uint8) * 255]).astype(np.uint8), "RGBA")
def stamp(n): return np.meshgrid(np.arange(n) + 0.5, np.arange(n) + 0.5)


def many(draw, k): return np.vstack([np.hstack([draw(k * i + j + 1) for j in range(k)]) for i in range(k)])


def soul(n=256):
    """The sign of Rabituza, a soul as a brush would throw it down: a mask, n by n."""
    x, y = stamp(n); x, y = x / n, y / n; m = np.zeros((n, n), bool)
    def stroke(pts, w0, w1, w2):
        p = np.array(pts, float); t = np.linspace(0, 1, 90); k = len(p) - 1; q = sum(math.comb(k, i) * ((1 - t) ** (k - i) * t ** i)[:, None] * p[i] for i in range(k + 1))
        for (a, b), s in zip(q, t): w = w0 * (1 - s) * (1 - s) + 2 * w1 * s * (1 - s) + w2 * s * s; m[np.hypot(x - a, (y - b) * 1.05) < w] = True
    stroke([(0.10, 0.34), (0.20, 0.27), (0.34, 0.30)], 0.016, 0.034, 0.008); stroke([(0.04, 0.50), (0.20, 0.40), (0.42, 0.46)], 0.012, 0.040, 0.010)
    stroke([(0.24, 0.47), (0.10, 0.62), (0.06, 0.74), (0.34, 0.70)], 0.020, 0.036, 0.012); stroke([(0.26, 0.58), (0.36, 0.64), (0.37, 0.76)], 0.010, 0.036, 0.020)
    stroke([(0.62, 0.04), (0.52, 0.16), (0.66, 0.18), (0.58, 0.32)], 0.006, 0.046, 0.016)
    stroke([(0.48, 0.32), (0.44, 0.50), (0.56, 0.60), (0.74, 0.50)], 0.018, 0.034, 0.018); stroke([(0.48, 0.33), (0.66, 0.24), (0.84, 0.32), (0.74, 0.52)], 0.016, 0.042, 0.018); stroke([(0.50, 0.44), (0.62, 0.40), (0.76, 0.42)], 0.010, 0.024, 0.008)
    stroke([(0.56, 0.54), (0.54, 0.76), (0.38, 0.92)], 0.026, 0.036, 0.006); stroke([(0.66, 0.54), (0.62, 0.96), (0.86, 0.92), (0.97, 0.76)], 0.026, 0.060, 0.006); stroke([(0.80, 0.60), (0.86, 0.66), (0.90, 0.72)], 0.010, 0.030, 0.012)
    return m


def face(n, wall, ink, size=0.42, at=(0.5, 0.60)):
    """A rabbit's face, front on, over a picture."""
    x, y = stamp(n); x, y = (x / n - at[0]) / size, (y / n - at[1]) / size; e = lambda a, b, c, d: ((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1
    m = e(0, 0.12, 0.80, 0.62) | e(-0.42, -0.72, 0.20, 0.62) | e(0.42, -0.72, 0.20, 0.62); out = wall.copy(); out[m] = ink; eyes = e(-0.32, 0.02, 0.09, 0.12) | e(0.32, 0.02, 0.09, 0.12) | e(0, 0.24, 0.07, 0.05) | e(-0.42, -0.72, 0.07, 0.42) | e(0.42, -0.72, 0.07, 0.42)
    out[eyes] = (np.array(ink) * 0.45).astype(np.uint8); return out


def barrel_front(r, n=256, crest=False):
    """The wall under a barrel roof: bricks between dark beams, a round window in white; the lower half of the picture is not used."""
    x, y = stamp(n); k = 2 * r / n; u, v = (x - n / 2) * k, (n / 2 - y) * k; wall = np.tile(A.small_bricks(BRICK, 3), (n // 32 + 1, n // 32 + 1, 1)); X, Y = (np.floor((u + 32) * 32) % 32).astype(int), (np.floor((32 - v) * 32) % 32).astype(int); out = wall[Y, X]
    dark = (np.abs(v - 0.14) < 0.14) | (np.abs(np.abs(u) - r * 0.56) < 0.12) | (np.abs(v - r * 0.62) < 0.1); out[dark] = A.paint(TIMBER, 2 + 0.6 * np.sin(u * 40))[dark]; q = np.hypot(u, v - r * 0.42); a = r * 0.24
    out[q < a + 0.24] = SNOW[3]; out[(q < a + 0.24) & (q > a + 0.15)] = SNOW[2]; out[q < a] = A.paint(GLASS, 2.6 - u + v * 0.3)[q < a]; out[(q < a) & ((np.abs(u) < 0.07) | (np.abs(v - r * 0.42) < 0.07))] = TIMBER[1]; return rgba(out, (np.hypot(u, v) < r - 0.04) & (v > 0))


def eyebrow_front(n=128):
    """Three round windows, the middle one larger, under a low arch 5 wide and 1.9 high."""
    x, y = stamp(n); u, v = (x / n - 0.5) * 5, (1 - y / n) * 5; bricks = np.tile(A.small_bricks(BRICK, 5), (5, 5, 1)); out = bricks[(np.floor(y / n * 160) % 160).astype(int), np.floor(x / n * 160).astype(int)]
    for a, b, r in ((0, 0.92, 0.52), (-1.32, 0.62, 0.36), (1.32, 0.62, 0.36)): q = np.hypot(u - a, v - b); out[q < r + 0.17] = SNOW[3]; out[q < r] = GLASS[2]; out[(q < r) & ((np.abs(u - a) < 0.05) | (np.abs(v - b) < 0.05))] = TIMBER[1]
    return rgba(out, (u / 2.5) ** 2 + (v / 1.9) ** 2 < 1)


def door(n=192):
    """The magic door: 1.7 wide and 3.3 high, white and rose with gold; the picture is as high as the door, and its left part is used."""
    x, y = stamp(n); k = 3.3 / n; u, v = x * k - 0.85, 3.3 - y * k; arch = lambda w, top: (np.abs(u) < w) & (v < top - w) | (np.hypot(u, v - (top - w)) < w); out = np.zeros((n, n, 3)); out[:] = SNOW[4]; full = arch(0.85, 3.3)
    out[arch(0.70, 3.15) & ~arch(0.67, 3.12)] = SNOW[1]; out[arch(0.60, 3.02) & (v > 0.62)] = ROSE[2]; out[arch(0.60, 3.02) & ~arch(0.57, 2.99) & (v > 0.62)] = GOLD[1]
    box = lambda a, b, c, d: (np.abs(u) < a) & (v > b) & (v < c) & ~((np.abs(u) < a - d) & (v > b + d) & (v < c - d))
    out[(np.abs(u) < 0.42) & (v > 0.86) & (v < 2.22)] = SNOW[4]; out[box(0.42, 0.86, 2.22, 0.03)] = SNOW[1]; out[box(0.34, 0.94, 2.14, 0.025)] = SNOW[1]; out[box(0.56, 0.12, 0.54, 0.025)] = SNOW[1]
    gold = np.zeros((n, n), bool)
    for s in (-1, 1):
        for a, b, r in ((0.25, 2.66, 0.12), (0.36, 2.60, 0.07), (0.17, 2.80, 0.08), (0.47, 2.40, 0.05)): gold |= np.abs(np.hypot(u - s * a, v - b) - r) < 0.014
        gold |= (np.abs(u - s * (0.51 + 0.035 * np.sin(v * 19))) < 0.013) & (v > 0.9) & (v < 2.05)
        for b in (1.0, 1.3, 1.6, 1.9): gold |= np.abs(np.hypot(u - s * 0.50, v - b) - 0.05) < 0.012
    gold |= (np.abs(v - 2.40) < 0.014) & (np.abs(u) < 0.44) | (np.abs(v - 2.30) < 0.012) & (np.abs(u) < 0.48); gem = np.hypot(u, v - 2.72); gold |= (gem < 0.15) & (gem > 0.115); out[gold & arch(0.6, 3.02)] = GOLD[2]; out[gem < 0.115] = ROSE[1]; out[np.hypot(u + 0.03, v - 2.76) < 0.035] = ROSE[4]
    for b in (0.95, 1.95): h = (np.abs(u + 0.77) < 0.03) & (np.abs(v - b) < 0.17) | (np.hypot(u + 0.77, np.abs(v - b) - 0.17) < 0.055); out[h] = GOLD[2]
    return rgba(out, full & (x * k < 1.7))


def lattice(n=64):
    x, y = stamp(n); a = (x % 8 < 2.6), (y % 8 < 2.2); k = 2 + a[0] * 0.9 - (x % 8 > 1.8) * 1.2; return rgba(A.paint(A.pal("#2f3418", "#474c24", "#636832", "#7f8444", "#9da25e"), k), (a[0] | a[1]) & ~((y > n - 3) & ~a[0]))


def rug(n=64):
    x, y = stamp(n); v = y * 2; out = np.zeros((n, n, 3), np.uint8); out[:] = (198, 150, 96); X = np.abs(x / n - 0.5) * 2
    out[(X > 0.62) & (X < 0.70)] = (206, 116, 122); out[(X > 0.76) & (X < 0.80)] = (232, 196, 140); d = np.abs((x % 16) - 8) + np.abs((v % 64) - 32) * 0.5; out[(d < 6) & (X < 0.58)] = (214, 118, 58); out[(d < 3) & (X < 0.58)] = (226, 150, 150); z = np.abs((v % 16) - 8) + np.abs(X - 0.88) * 60; out[(z > 4) & (z < 7)] = (176, 88, 52)
    return rgba(out, (X < 0.95) | (y.astype(int) % 4 < 2))


def plain(p, k=2.2): x, y = stamp(32); return rgba(A.paint(p, k + 0.5 * np.sin(x * 0.9 + 0.6 * np.sin(y / 4)) + 0.3 * ((x.astype(int) * 5 + y.astype(int) * 3) % 13 < 2)))


def picture(n=64):
    """A white rabbit under a moon."""
    x, y = stamp(n); out = np.zeros((n, n, 3), np.uint8); out[:] = (96, 122, 160); out[y > 44] = (134, 150, 120); out[np.hypot(x - 42, y - 20) < 7] = (244, 226, 150); e = lambda a, b, c, d: ((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1; out[e(26, 44, 9, 7) | e(33, 37, 5, 5) | e(31, 29, 1.6, 6) | e(35, 29, 1.6, 6)] = (246, 246, 244); out[(np.minimum(np.minimum(x, y), np.minimum(n - x, n - y)) < 6)] = (120, 78, 44); return rgba(out)


def art():
    red = np.zeros((256, 256, 3), np.uint8); red[:] = FLAME[2]; m = soul(); x, y = stamp(256); r = np.random.default_rng(3); grain = np.kron(r.random((128, 128)), np.ones((2, 2))); worn = m & (grain > 0.22 + 0.25 * (np.sin(x / 17 + y / 23) > 0.6)); red[(grain > 0.7)] = FLAME[3]
    X, Y = stamp(128); disc = np.zeros((128, 128, 3), np.uint8); disc[:] = SNOW[3]; small = np.array(Image.fromarray(m).resize((96, 96))); disc[16:112, 16:112][small] = FLAME[2]
    flag = np.zeros((128, 128, 3), np.uint8); flag[:] = (150, 52, 56); flag[:, :4] = flag[:, 60:64] = flag[:4] = flag[124:] = (96, 30, 36); flag[::8, 1:3] = flag[::8, 61:63] = (216, 176, 96); s = np.array(Image.fromarray(m).resize((50, 50))); flag[34:84, 7:57][s] = (214, 70, 52)
    board = np.kron(A.boards(TIMBER, 2), np.ones((2, 2, 1), np.uint8)); board[4:60, 4:60] = SAND[1]; board = face(64, board, SNOW[3], 0.36, (0.5, 0.62))
    return {"r_fur": rgba(A.paint(A.pal("#c9ccd6", "#dadde4", "#e9ebef", "#f4f5f7", "#ffffff"), A.patches(8, 5, (9, 16), (2, 4), 3, 0.5))), "r_carrot": rgba(A.paint(A.pal("#a8481c", "#cc6126", "#e87c34", "#f59848", "#ffb468"), 2.4 + (stamp(32)[1] % 9 < 1.5) * -1.2)), "r_leaf": plain(A.pal("#2f6a24", "#468a30", "#62aa3e", "#80c654", "#a2dc74")), "r_tiles": rgba(many(lambda s: A.tiles(TILE, s), 4)), "r_white": plain(SNOW, 3.2), "r_timber": plain(TIMBER), "r_glass": rgba(A.paint(GLASS, 3 - (stamp(32)[0] + stamp(32)[1]) / 26)), "r_eyebrow": eyebrow_front(), "r_soul": rgba(red, worn), "r_disc": rgba(disc, np.hypot(X - 64, Y - 64) < 63), "r_door": door(), "r_lattice": lattice(), "r_rug": rug(), "r_post": plain(POST), "r_red": plain(A.pal("#5c1418", "#7a1e20", "#96302c", "#b2443a", "#c85c4c")),
            "r_roofwood": plain(A.pal("#7a2c1a", "#9c3c22", "#bc4e2e", "#d4663e", "#e88456")), "r_banner": rgba(flag, (X < 64)), "r_board": rgba(board), "r_picture": picture(), "r_pink": plain(A.pal("#b87c8c", "#d098a6", "#e4b4be", "#f0ccd2", "#fae2e6"), 2.8), "r_ink": plain(A.pal("#1c1c20", "#26262c", "#34343c", "#44444e", "#565662")), **{f"r_barrel_{h}": barrel_front(h + OUT) for h in sorted({h for h, _ in BARRELS})}}


def models(big, part):
    """{name: (its pictures, its boxes)}; `big` and `part` are gen_town's."""
    M = {}; turn = lambda x, y, z, axis, a: {"origin": [x, y, z], "axis": axis, "angle": round(a, 3)}
    def shell(rx, ry, z0, z1, n, half=True):
        """Tiles along an arch over the origin, in strips from z0 to z1, and a white board along both its edges."""
        P = [(rx * math.cos(math.pi * i / n), ry * math.sin(math.pi * i / n)) for i in range(n + 1)]; E = []; run = 0
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.hypot(c - a, d - b) + 0.03; ang = math.degrees(math.atan2(d - b, c - a)) - 180; x, y = (a + c) / 2, (b + d) / 2; z = z0; up = (run * 4) % 12; run += L
            while z < z1 - 1e-6:
                w = min(z + 4, z1); uv = (0, up, 4 * (w - z), up + 4 * L); e = part((x - L / 2, y - 0.02, z), (x + L / 2, y + 0.08, w), "tile", uv, "up", turn(x, y, 0, "z", ang)); e["faces"]["up"]["rotation"] = 270 if x < 0 else 90
                if x < 0: e["faces"]["up"]["uv"] = [uv[0], up + 4 * L, uv[2], up]
                E.append(e); E.append(part((x - L / 2, y - 0.05, z), (x + L / 2, y - 0.03, w), "white", (0, 0, 16, 16), "down", turn(x, y, 0, "z", ang))); z = w
            for q in (z0, z1): E.append(part((x - L / 2, y - 0.2, q - 0.09), (x + L / 2, y + 0.13, q + 0.09), "white", (0, 0, 16, 3), turn=turn(x, y, 0, "z", ang)))
        return E
    for h, d in sorted(BARRELS):
        r = h + OUT; z0, z1 = -d / 2 - 0.45, d / 2 + 0.45; M[f"r_barrel_{h}_{d}"] = ({"tile": "r_tiles", "white": "r_white", "front": f"r_barrel_{h}"}, big(d / 2 + 1, shell(r, r, z0, z1, 10) + [part((-r, -r, s * d / 2 + s * 0.03 - 0.01), (r, r, s * d / 2 + s * 0.03 + 0.01), "front", (0, 0, 16, 16), "south" if s > 0 else "north") for s in (-1, 1)]))
    M["r_eyebrow"] = ({"tile": "r_tiles", "white": "r_white", "front": "r_eyebrow"}, big(3, [part((-2.5, 0, -0.06), (2.5, 4.4, -0.05), "front", (0, 16 * 0.12, 16, 16), "south")] + shell(2.62, 2.02, -3.0, 0.25, 9)))
    for h in VERGES:                                           # the white boards along a gable's edge, and the end of the ridge
        L = (h + 1.55) / 2; a = (h + 1.62) * math.sqrt(2)
        M[f"r_verge_{h}"] = ({"white": "r_white", "tile": "r_roofwood"}, big((h + 3) / 1.45, [part((s * L - a / 2, L - 0.30, -0.02), (s * L + a / 2, L + 0.42, 0.14), "white", (0, 0, 16, 1.5), turn=turn(s * L, L, 0, "z", -s * 45)) for s in (-1, 1)] + [part((-0.3, h + 1.35, -0.3), (0.3, h + 2.0, 0.2), "tile")]))
    n = 12; ring = lambda r0, r1, z0, z1: [part((-math.tan(math.pi / n) * r1, r0, z0), (math.tan(math.pi / n) * r1, r1, z1 + 0.004 * (i % 2)), "white", (0, 0, 16, 5), "north south up down", turn(0, 0, 0, "z", (360 / n * i + 180) % 360 - 180)) for i in range(n)]
    glass = lambda r: [part((-r * w, -r * h, 0.02), (r * w, r * h, 0.05), "glass", (0, 0, 16, 16), "south north") for w, h in ((0.94, 0.5), (0.5, 0.94), (0.78, 0.78))] + [part((-r, -0.06, 0.05), (r, 0.06, 0.11), "timber", (0, 0, 16, 2)), part((-0.06, -r, 0.05), (0.06, r, 0.11), "timber", (0, 0, 2, 16))]
    M["r_window"] = ({"white": "r_white", "glass": "r_glass", "timber": "r_timber"}, big(1, ring(0.36, 0.5, 0, 0.17) + glass(0.37)))
    M["r_dormer"] = ({"tile": "r_tiles", "white": "r_white", "glass": "r_glass", "timber": "r_timber"}, big(2, [part((-0.62, 0, -2), (0.62, 0.7, 0), "white", (0, 0, 16, 9), "east west south")] + [part((-0.62 + 0.13 * i, 0.7 + 0.13 * i, -0.1), (0.62 - 0.13 * i, 0.83 + 0.13 * i, 0), "white", (0, 0, 16, 2), "south up") for i in range(5)]
        + [{**part((s * 0.45 - 0.68, 1.02, -2.1), (s * 0.45 + 0.68, 1.12, 0.22), "tile", {"up": (0, 0, 8, 5), "down": (0, 0, 8, 5), "north": (0, 0, 5, 0.4), "south": (0, 0, 5, 0.4), "east": (0, 0, 8, 0.4), "west": (0, 0, 8, 0.4)}, turn=turn(s * 0.45, 1.07, 0, "z", -s * 45))} for s in (-1, 1)] + [part((-0.27, 0.42, 0), (0.27, 0.96, 0.06), "white"), part((-0.19, 0.5, 0.06), (0.19, 0.88, 0.08), "glass"), part((-0.19, 0.67, 0.08), (0.19, 0.71, 0.1), "timber"), part((-0.02, 0.5, 0.08), (0.02, 0.88, 0.1), "timber")]))
    M["r_board"] = ({"own": "r_board", "timber": "r_timber"}, big(1.4, [part((-0.8, 0, -0.1), (0.8, 1.6, 0), "timber"), part((-0.8, 0, 0), (0.8, 1.6, 0.02), "own", (0, 0, 16, 16), "south")]))
    M["r_soul"] = ({"own": "r_soul"}, big(8, [part((-10.5, 0, -10.5), (10.5, 0.02, 10.5), "own", (0, 0, 16, 16), "up")])); M["r_disc"] = ({"own": "r_disc", "white": "r_white"}, big(1.6, [part((-0.8, -0.8, -0.02), (0.8, 0.8, 0.04), "own", (0, 0, 16, 16), "north south")]))
    h = 3; a = 4.7 * math.sqrt(2)                              # an arena gate's roof: double boards along the gable, crossed ends, logs over the ridge
    M["r_gate_roof"] = ({"post": "r_post", "wood": "r_roofwood", "red": "r_red", "own": "r_disc"}, big(4.6, [part((s * 2.35 - a / 2, 2.2 + dy, z), (s * 2.35 + a / 2, 2.2 + dy + 0.3, z + 0.3), "post", (0, 0, 16, 1), turn=turn(s * 2.35, 2.35, 0, "z", -s * 45)) for s in (-1, 1) for dy, z in ((0.15, 4.95), (-0.2, 4.72))]
        + [part((-0.17, 4.5, z), (0.17, 6.6, z + 0.2), "wood", turn=turn(0, 4.7, z, "z", s * 40)) for s in (-1, 1) for z in (4.3, -4.3)] + [part((-0.95, 4.72, z - 0.26), (0.95, 5.24, z + 0.26), "wood", (0, 0, 16, 5)) for z in (-3, -1.8, -0.6, 0.6, 1.8, 3)]
        + [part((-3.6 + 0.36 * i, 0.3 + 0.36 * i, 3.88), (3.6 - 0.36 * i, 0.66 + 0.36 * i, 3.96), "red", (0, 0, 16, 1), "south") for i in range(10)] + [part((-0.95, 0.75, 3.97), (0.95, 2.65, 4.02), "own", (0, 0, 16, 16), "south")]))
    M["r_portcullis"] = ({"own": "r_lattice"}, big(4, [part((-2.5, -3, -0.06), (2.5, 3, 0.06), "own", {"south": (0, 0, 13.3, 16), "north": (0, 0, 13.3, 16)}, "north south")]))
    M["r_door"] = ({"own": "r_door", "white": "r_white"}, [{**e, "light_emission": 15, "shade": False} for e in big(2.4, [part((-0.85, 0, 0.0), (0.85, 3.3, 0.08), "own", {"south": (0, 0, 16 * 1.7 / 3.3, 16), "north": (16 * 1.7 / 3.3, 0, 0, 16)}, "north south")])])
    M["r_rug"] = ({"own": "r_rug"}, big(3, [part((-1.1, 0, -2.4), (1.1, 0.03, 2.4), "own", (0, 0, 16, 16), "up")])); M["r_banner"] = ({"own": "r_banner"}, big(1.2, [part((-0.5, -1, 0), (0.5, 1, 0.05), "own", {"south": (0, 0, 8, 16), "north": (0, 0, 8, 16), "east": (0, 0, 1, 16), "west": (0, 0, 1, 16)}, "north south east west")])); M["r_picture"] = ({"own": "r_picture"}, big(1, [part((-0.45, -0.5, 0), (0.45, 0.5, 0.07), "own")]))
    for c, tex in (("white", "r_white"), ("pink", "r_pink")): M[f"r_plush_{c}"] = ({"fur": tex, "ink": "r_ink"}, big(1, [part(a, b, "fur") for a, b in (((-0.17, 0, -0.13), (0.17, 0.3, 0.13)), ((-0.2, 0.28, -0.17), (0.2, 0.6, 0.17)), ((-0.16, 0.6, -0.05), (-0.05, 0.95, 0.05)), ((0.05, 0.6, -0.05), (0.16, 0.95, 0.05)), ((-0.24, 0, 0.05), (-0.08, 0.12, 0.3)), ((0.08, 0, 0.05), (0.24, 0.12, 0.3)))] + [part((s * 0.1 - 0.025, 0.42, 0.17), (s * 0.1 + 0.025, 0.48, 0.18), "ink") for s in (-1, 1)]))
    for look, k in (("plain", 1.0), ("carrot", 1.0), ("small", 0.62)): M[f"r_tower_{look}"] = ({"fur": "r_fur", "strap": "r_post", "carrot": "r_carrot", "leaf": "r_leaf"}, big(17, [lower(e) for e in tower(part, turn, look, k)]))
    return M


LOW = 20                                                       # the middle of a tower's model is this high above the ground


def lower(e):
    e["from"][1] -= LOW; e["to"][1] -= LOW
    if "rotation" in e: x, y, z = e["rotation"]["origin"]; e["rotation"] = {**e["rotation"], "origin": [x, y - LOW, z]}
    return e


def lathe(part, turn, at, rows, tex, n=16, axis="y", squash=1.0, front=None):
    """Round about an axis: `rows` are (from, to, radius). `front`: up to this height the side towards +z stays open."""
    x, y, z = at; E = []; t = math.tan(math.pi / n)
    for a, b, r in rows:
        for i in range(n // 2):
            back = i == 0 and front is not None and a < front; e = 0.003 * i; w = r * t
            if axis == "y": E.append(part((x - w, y + a, z - r), (x + w, y + b + e, z if back else z + r), tex, (0, 0, 8, 4), "north up down" if back else "north south up down", turn(x, y, z, "y", i * 360 / n - (180 if i * 360 / n > 90 else 0))))
            else: E.append(part((x + a, y - w, z - r), (x + b + e, y + w, z + r), tex, (0, 0, 8, 4), "north south east west", turn(x, y, z, "x", i * 360 / n - (180 if i * 360 / n > 90 else 0))))
    return E


def egg(rx, ry, n): return [(-ry + 2 * ry * i / n, -ry + 2 * ry * (i + 1) / n, rx * math.sqrt(1 - ((2 * i + 1) / n - 1) ** 2)) for i in range(n)]


def tower(part, turn, look, k):
    """A white tower that is a rabbit; tools/world/rabituza.py has the same measures for the blocks inside."""
    R = 6.6 * k; body = 14 * k; head = body + 3 * k + 5.4 * k; cuts = [0, 2.3, *(2.3 + (body + 0.5 - 2.3) * (i + 1) / 5 for i in range(5))]; o = (0, 0, 0)
    E = lathe(part, turn, o, [(a, b, R - a * 0.06) for a, b in zip(cuts, cuts[1:])], "fur", front=2.2)
    E += lathe(part, turn, o, [(body + d * k, body + e * k, R * q) for d, e, q in ((0.4, 1.1, 1.08), (1.1, 1.8, 1.22), (1.8, 2.8, 1.29), (2.8, 3.5, 1.22), (3.5, 4.1, 1.08))], "fur") + lathe(part, turn, (0, head, 0), egg(7.8 * k, 5.8 * k, 14), "fur")
    for s in (-1, 1):
        x = s * 3.4 * k; fold = look == "carrot" and s > 0
        if not fold: E += lathe(part, turn, (x, head + 12.6 * k, 0), egg(1.95 * k, 9.2 * k, 11), "fur", 12); continue
        E += lathe(part, turn, (x, head + 7.4 * k, 0), egg(1.9 * k, 4.2 * k, 7), "fur", 12) + lathe(part, turn, (x + 2.4 * k, head + 10.6 * k, 0.6), egg(1.7 * k, 4.4 * k, 9), "fur", 12, "x")
    if look == "carrot":
        for y in (8.8, 11.8): E += lathe(part, turn, o, [(y, y + 0.55, R - y * 0.06 + 0.16)], "strap")
        E += [part((-0.25, 2.4, -(R + 0.12)), (0.25, 11.9, R + 0.12), "strap", (0, 0, 1, 16), "north south east west", turn(0, 0, 0, "y", a)) for a in (-67.5, -22.5, 22.5, 67.5)]
        for s in (-1, 1):
            E += [part((min(s * 5.6, s * 9.8), y, z - 0.25), (max(s * 5.6, s * 9.8), y + 0.5, z + 0.25), "strap", (0, 0, 16, 2)) for y in (8.8, 11.8) for z in (-0.9, 0.9)] + [part((s * 7.9 - 1.9, 10.4, 0.7), (s * 7.9 + 1.9, 10.8, 1.0), "strap", (0, 0, 16, 2), turn=turn(s * 7.9, 10.6, 0.85, "z", a)) for a in (-52, 52)]
        E += lathe(part, turn, (-11.2, 4, 0), [(i, i + 1, 0.35 + 1.75 * min(1, (i + 0.5) / 9) ** 0.7) for i in range(12)] + [(12, 12.6, 1.7), (12.6, 13, 1.1)], "carrot", 12)
        E += [part((-11.2 + a - 0.35, 16.8, b - 0.35), (-11.2 + a + 0.35, 16.8 + h, b + 0.35), "leaf", (0, 0, 4, 16)) for a, b, h in ((0, 0, 3.6), (0.8, 0.2, 2.8), (-0.8, -0.1, 3.0), (0.1, 0.8, 2.6), (0, -0.8, 2.9))]
        E += [part((11, 3, -0.2), (11.45, 17.6, 0.2), "fur", (0, 0, 1, 16)), part((10, 17.2, -0.2), (12.45, 18, 0.2), "fur")] + [part((x, 18, -0.17), (x + 0.36, 22, 0.17), "fur", (0, 0, 1, 16)) for x in (10, 10.7, 11.4, 12.09)]
    return E
