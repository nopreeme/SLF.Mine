"""The Archduke's castle on top of Thirdrema, after the anime's view of the city: a palace with a green roof and a pale building along the front, behind them a high
cream base with a white band of windows, and on it the great hall with its blue bay, two needle towers, a fat round tower and lower wings. Closed for now.
Positions are the city's (u, v): v to the south, which is the left when you come from the marsh."""
from __future__ import annotations
import math

from . import houses as B, thirdrema as T
from .canvas import Frame

SMOOTH, PILLAR, TEETH, GLASS = "smooth_quartz", "quartz_pillar[axis=y]", "slf:dentil_moulding", "light_blue_stained_glass"
CLEAN = ((SMOOTH, 94), ("quartz_bricks", 6)); CREAM = (("slf:cream_plaster", 1),)
ORANGE, GREEN = "waxed_cut_copper", "oxidized_cut_copper"                      # (the waxed oxidized one is a red roof tile in this pack)


def tower(c, x, y, z, q0, high, r, cone, gallery=8, battlements=False, needle=6):
    """A smooth round tower: a gallery on teeth near the top, a roof that runs out into a needle."""
    R = q0 + 4; ring = lambda q: [(a, b) for a in range(-R, R + 1) for b in range(-R, R + 1) if q - 0.65 < math.hypot(a, b) <= q + 0.35]
    disc = lambda q: [(a, b) for a in range(-R, R + 1) for b in range(-R, R + 1) if math.hypot(a, b) <= q + 0.35]; g = high - gallery
    for h in range(-1, high + 1):
        q = q0 + (1 if h >= g else 0); band = h in (-1, 0, g, high) or (h < g and h % 16 == 0)
        for a, b in disc(q): c.set(x + a, y + h, z + b, B.pick(r, CLEAN) if band or math.hypot(a, b) > q - 0.9 else "air")
        if h == g - 1: [c.set(x + a, y + h, z + b, TEETH) for a, b in ring(q0 + 1)]
        if h in (g, high): [c.set(x + a, y + h, z + b, "smooth_quartz_slab[type=top]") for a, b in ring(q + 1)]
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for h in range(6, g - 3, 8): c.set(x + a * q0, y + h, z + b * q0, "slf:white_window_low"); c.set(x + a * q0, y + h + 1, z + b * q0, "slf:white_window_high")
        for s in (-2, 0, 2) if q0 > 3 else (0,):
            for h, w in ((g + 3, "low"), (g + 4, "high")): c.set(x + a * (q0 + 1) + b * s, y + h, z + b * (q0 + 1) + a * s, f"slf:white_window_{w}")
    n = q0 + 1.6
    if battlements:
        for a, b in ring(q0 + 2): c.set(x + a, y + high, z + b, SMOOTH); c.set(x + a, y + high + 1, z + b, SMOOTH) if (a + b) % 2 else None
        n = q0 + 0.4
    for i in range(cone):
        for a, b in disc(max(n * (1 - i / cone) ** 1.12, 0)): c.set(x + a, y + high + 1 + i, z + b, ORANGE)
    t = y + high + 1 + cone; c.fill(x, t, z, x, t + needle - 1, z, "iron_bars"); c.set(x, t + needle, z, "gold_block") if needle > 4 else None


def wing(c, r, u0, v0, u1, v1, y, floors, wall=CLEAN, trim=SMOOTH, every=2, roof=None, steep=1, pilasters=8, rail=False):
    """A building with rows of framed windows, four blocks to a floor, and a roof along its longer side."""
    top = 4 * floors
    for u in range(u0, u1 + 1):
        for v in range(v0, v1 + 1):
            x, z = T.at(u, v); eu, ev = u in (u0, u1), v in (v0, v1); t = v - v0 if eu else u - u0
            for h in range(top + 1):
                k = h % 4
                if not (eu or ev): s = "air" if h % 8 and h < top else SMOOTH
                elif eu and ev or t % pilasters == 0 and h < top: s = PILLAR
                elif h == top: s = SMOOTH
                elif k == 3: s = TEETH if h == top - 1 else trim
                elif k and t % every == 1: s = f"slf:white_window_{'low' if k == 1 else 'high'}"
                else: s = B.pick(r, wall)
                c.set(x, y + h, z, s)
    for u in range(u0 - 1, u1 + 2):
        for v in range(v0 - 1, v1 + 2):
            if u in (u0 - 1, u1 + 1) or v in (v0 - 1, v1 + 1):
                x, z = T.at(u, v)
                if c.get(x, y + top, z) == "air": c.set(x, y + top, z, "smooth_quartz_slab[type=top]")
            elif rail and (u in (u0, u1) or v in (v0, v1)): x, z = T.at(u, v); c.set(x, y + top + 1, z, SMOOTH if (u + v) % 6 == 0 else "diorite_wall")
    if roof: gable(c, r, u0, v0, u1, v1, y + top, wall, roof, steep)


def gable(c, r, u0, v0, u1, v1, y, wall, roof, steep):
    long = u1 - u0 >= v1 - v0; a0, a1, b0, b1 = (u0, u1, v0, v1) if long else (v0, v1, u0, u1); w, m = (b1 - b0) // 2 + 1, (b0 + b1) // 2; n = w * steep
    for i in range(n + 1):
        q = w - i // steep
        for a in range(a0 - 1, a1 + 2):
            for s in range(-q, q + 1):
                x, z = T.at(a, m + s) if long else T.at(m + s, a)
                if abs(s) == q or i == n:
                    way = ("north" if s > 0 else "south") if long else ("east" if s > 0 else "west"); c.set(x, y + 1 + i, z, f"{roof}_slab[type=bottom]" if i == n else f"{roof}_stairs[facing={way}]" if i % steep == steep - 1 else roof)
                elif a in (a0, a1): c.set(x, y + 1 + i, z, f"slf:white_window_{'low' if i % 5 == 2 else 'high'}" if i % 5 in (2, 3) and abs(s) < q - 1 and s % 2 == 0 and i < n - 4 else B.pick(r, wall))


def pointed(c, u0, v0, n, y, high):
    """A four-sided roof on a square tower with sides of n blocks."""
    for i in range(high):
        q = (n / 2 + 1) * (1 - i / high); m = (n - 1) / 2
        for a in range(-1, n + 1):
            for b in range(-1, n + 1):
                if max(abs(a - m), abs(b - m)) <= q: x, z = T.at(u0 + a, v0 + b); c.set(x, y + i, z, ORANGE)
    x, z = T.at(u0 + n // 2, v0 + n // 2); c.fill(x, y + high, z, x, y + high + 2, z, "iron_bars")


def base(c, r, u0, v0, u1, v1, y, tall):
    """The high wall the castle stands on: cream below, a white band with a row of windows, white strips from top to bottom."""
    band = tall - 9
    for u in range(u0 - 1, u1 + 2):
        for v in range(v0 - 1, v1 + 2):
            x, z = T.at(u, v); eu, ev = u in (u0, u1), v in (v0, v1); out = u in (u0 - 1, u1 + 1) or v in (v0 - 1, v1 + 1); t = (v - v0) if eu or u in (u0 - 1, u1 + 1) else (u - u0); strip = t % 23 in (0, 1, 22)
            if out:
                for h in range(tall + 1):
                    if strip and h < tall or h in (0, 1, band): c.set(x, y + h, z, SMOOTH)
                c.set(x, y + tall, z, "smooth_quartz_slab[type=top]"); continue
            if not (eu or ev): c.fill(x, y, z, x, y + tall, z, "air"); c.set(x, y + tall, z, "slf:pale_paving"); c.set(x, y, z, SMOOTH); continue
            for h in range(tall + 1): c.set(x, y + h, z, TEETH if h == tall - 1 else f"slf:white_window_{'low' if h == band + 3 else 'high'}" if h in (band + 3, band + 4) and t % 3 == 1 and not strip else SMOOTH if h > band else "slf:cream_plaster")
            c.set(x, y + tall + 1, z, SMOOTH if t % 23 == 0 else "diorite_wall")


def hall_front(c, r, u, y, half):
    """The hall's face to the city: a bay of blue glass between white ribs, a clock-round window and three tall lights above."""
    for d, w in ((1, 5), (2, 4), (3, 3)):
        for v in range(-w, w + 1):
            x, z = T.at(u - d, v)
            for h in range(0, 25): c.set(x, y + h, z, SMOOTH if h in (0, 1, 2, 9, 10, 17, 18, 24) or (abs(v) == w and d < 3) else TEETH if h == 23 else PILLAR if v % 2 else GLASS)
            c.set(x, y + 25, z, "diorite_wall" if d == 3 or abs(v) == w else "smooth_quartz_slab[type=bottom]")
    for v in (-4, 0, 4):
        x, z = T.at(u, v)
        for h in range(28, 34 if v else 38): c.set(x, y + h, z, GLASS)
        for s in (-1, 1): X, Z = T.at(u, v + s); c.fill(X, y + 28, Z, X, y + (33 if v else 37), Z, PILLAR)
    for a in range(-3, 4):
        for b in range(-3, 4):
            q = math.hypot(a, b)
            if q < 3.4: x, z = T.at(u, a); c.set(x, y + 43 + b, z, GLASS if 0.5 < q < 2.4 else SMOOTH)


def castle(c, r):
    y = T.LEVELS[5] + 1; e = T.EDGES[4]
    for v in range(-86, 87):                                   # the wall at its foot, low, so that the palace shows
        for d in range(5, 8):
            u = round(e + d + float(T.bow(v))); x, z = T.at(u, v)
            if T.depth(u, v) < -4: continue
            high = 26 if abs(v) > 71 else 6                    # high ends, so that nobody steps over from the cliffs
            c.fill(x, y - 4, z, x, y + high - 2, z, "slf:cream_plaster" if v % 8 else SMOOTH); c.set(x, y + high - 1, z, TEETH); c.set(x, y + high, z, SMOOTH); c.set(x, y + high + 1, z, "diorite_wall" if high == 6 and d == 5 else "smooth_quartz_slab[type=bottom]") if d < 7 else None
    wing(c, r, 266, 11, 280, 43, y, 3, CREAM, roof=GREEN)          # the palace, and the middle of its front
    wing(c, r, 264, 23, 270, 31, y, 4, CLEAN, TEETH, roof=GREEN, steep=1, pilasters=4)
    wing(c, r, 266, -39, 280, -11, y, 3, CREAM, TEETH, rail=True); wing(c, r, 270, 46, 282, 62, y, 2, CLEAN, roof=ORANGE)
    T.small_gate(Frame(c, *T._xz(e + 6, 0, y), 3), 3, 8, r, 8, 3, 15, CLEAN, True, ("The castle of", "the Archduke"))
    x, z = T.at(e + 8 + float(T.bow(-46)), -46); tower(c, x, y, z, 5, 19, r, 12, 7, needle=3)
    for v in (-76, 76): x, z = T.at(e + 6 + float(T.bow(v)), v); tower(c, x, y, z, 5, 28, r, 13, 7, needle=3)
    base(c, r, 291, -46, 338, 46, y, 28); wing(c, r, 296, -62, 330, -48, y, 6, CREAM, roof=ORANGE); t = y + 29
    wing(c, r, 299, -13, 333, 13, t, 7, trim=TEETH, roof=ORANGE, steep=2, pilasters=26); hall_front(c, r, 299, t, 13)
    wing(c, r, 306, 14, 324, 40, t, 4, roof=ORANGE, steep=2); wing(c, r, 296, 20, 304, 36, t, 3, roof=ORANGE); wing(c, r, 304, -42, 326, -14, t, 4, roof=ORANGE)
    wing(c, r, 293, 38, 299, 44, t, 5, pilasters=6); pointed(c, 293, 38, 7, t + 21, 11)
    for u, v, q, high, cone, gallery, fort, needle in ((298, 16, 3, 57, 21, 9, False, 8), (322, -9, 3, 63, 20, 10, False, 7), (299, -31, 6, 42, 10, 9, True, 4), (303, 41, 2, 30, 16, 6, False, 5), (315, 30, 2, 46, 13, 6, False, 4), (334, -40, 4, 30, 14, 7, False, 4)): x, z = T.at(u, v); tower(c, x, t, z, q, high, r, cone, gallery, fort, needle)
