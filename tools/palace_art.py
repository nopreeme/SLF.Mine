"""The textures of the palace's roofs and its gold screen (tools/gen_palace.py). 32 pixels to a block, like the building blocks."""
from __future__ import annotations
import math
import numpy as np
from PIL import Image
from block_art import BLUE, PALACE, WHITE, paint, pal

GOLD = pal("#7a4a1c", "#b06f22", "#d8932c", "#edb040", "#f8cd66"); M = 128


def img(rgb, alpha=None):
    a = np.full(rgb.shape[:2], 255, np.uint8) if alpha is None else (alpha * 255).astype(np.uint8); return Image.fromarray(np.dstack([rgb.astype(np.uint8), a]), "RGBA")
def grid(w=M, h=M): return np.meshgrid(np.arange(w), np.arange(h))


def tiles():
    """4 x 4 blocks of roof: round ribs down the slope, half a block apart, and a shadow under every row."""
    x, y = grid(); u, v = x % 16, y % 16; k = np.array([1, 2.2, 4, 4, 3.4, 3, 2, 1, 2, 2.6, 2.6, 2.6, 2.6, 2.6, 2.2, 1.6])[u]
    k = k - (v >= 14) * np.where((u > 0) & (u < 7), 0.9, 1.3) + (v == 0) * 0.4; r = np.random.default_rng(4).choice([-0.5, 0, 0, 0, 0.4], (8, 8)); return paint(BLUE, k + r[y // 16, x // 16] * (u > 7))


def boards():
    x, y = grid(); k = np.array([3, 2, 2, 2, 2, 2, 2, 0.6])[x % 8] - (y % 64 < 6) * 0.8 + (y % 64 == 6) * 0.9; return paint(PALACE, k)


def corner(surface, dd, L):
    """The outer end of a hip: `dd` blocks wide at the eaves, nothing at the top (the right-hand end; mirrored for the left)."""
    x, y = grid(); w, h = dd * 32, L * 32; return img(surface, ((x + 0.5) / w <= (y + 0.5) / h + 0.02) & (x < w) & (y < h))


def gable(curve, W, H, crest=True):
    """The red gable under a roof whose height is curve(blocks from the edge); W x H blocks fill the texture."""
    x, y = grid(); X, Y = (x + 0.5) / M * W, H - (y + 0.5) / M * H; d = np.minimum(X, W - X); top = np.vectorize(curve)(d); px = M / W; out = paint(PALACE, np.array([2, 2, 2, 2, 2, 1, 1, 2.6])[(X * 16).astype(int) % 8])
    gap = top - Y; out[gap < 0.85] = PALACE[3]; out[gap < 0.62] = PALACE[1]; out[gap < 0.42] = PALACE[2]; out[Y < 0.3] = PALACE[3]; out[Y < 0.12] = PALACE[1]
    if crest:
        r = min(H * 0.24, 1.15); cy = H * 0.37; q = np.hypot(X - W / 2, Y - cy); out[q < r + 0.1] = PALACE[0]; out[q < r] = WHITE[4]; u, v = (X - W / 2) / r, (Y - cy) / r        # a hopping rabbit in the disc
        for a, b, c, e in ((-0.1, -0.2, 0.46, 0.27), (0.36, 0.04, 0.24, 0.2), (0.12, 0.42, 0.11, 0.33), (0.38, 0.45, 0.1, 0.3), (-0.55, -0.1, 0.13, 0.13), (0.2, -0.45, 0.3, 0.1)): out[((u - a) / c) ** 2 + ((v - b) / e) ** 2 < 1] = PALACE[3]
    return img(out, gap > 0)


def screen():
    """Eight blocks of gold screen: four leaves, brown clouds, curls."""
    w, h = 256, 128; x, y = grid(w, h); k = 2.6 + 0.5 * np.sin(x / 40) - np.abs((x % 64) - 31.5) / 60; out = paint(GOLD, k); cloud = np.zeros((h, w), bool); r = np.random.default_rng(11)
    for cx, cy, n in ((24, 30, 5), (96, 78, 6), (150, 22, 4), (214, 66, 6), (40, 108, 5), (186, 112, 4)):
        for i in range(n): cloud |= np.hypot(x - cx - (i - n / 2) * 11, (y - cy - r.integers(-4, 5)) * 1.25) < r.integers(8, 14)
    edge = cloud & ~(np.roll(cloud, 2, 0) & np.roll(cloud, -2, 0) & np.roll(cloud, 2, 1) & np.roll(cloud, -2, 1)); brown = pal("#6b4a26", "#86602f", "#9d7238", "#b98a45", "#cf9f52"); out[cloud] = brown[1]; out[cloud & (y % 32 < 14)] = brown[2]; out[edge] = GOLD[4]
    for cx, cy, s in ((24, 30, 1), (96, 78, -1), (150, 22, 1), (214, 66, -1), (40, 108, 1), (128, 48, 1), (238, 20, -1), (70, 40, -1), (170, 90, 1)):
        for t in np.linspace(0.6, 9.5, 260): a, b = int(cx + s * t * 1.15 * math.cos(t)), int(cy + t * 1.15 * math.sin(t)); out[max(0, b):b + 2, max(0, a):a + 2] = GOLD[4] if cloud[min(h - 1, max(0, b)), min(w - 1, max(0, a))] else GOLD[1]
    out[:, x[0] % 64 == 0] = GOLD[0]; out[:, x[0] % 64 == 63] = GOLD[0]; out[:4] = pal("#1c1512", "#2c211b", "#4a372a", "#5c4635", "#705743")[1]; out[-4:] = out[0, 0]; out[:, :3] = out[0, 0]; out[:, -3:] = out[0, 0]; return img(out)
