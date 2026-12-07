"""Holo versions of every vanilla status icon (hearts, food, armor, air), all 9x9 sprites under gui/sprites/hud/.

Written for SLF.Mine (not part of MCGUI Maker). The game draws them like this, so the sprites are made to match:
  * hearts: the container is always drawn, then a full or half heart on top -> half hearts leave the right side clear
  * food:   food_empty is always drawn, then food_full / food_half on top -> same
  * armor:  one sprite per slot (empty, half or full) -> armor_half draws both halves itself
  * air:    one sprite per bubble (air, air_bursting, air_empty)
Every heart variant the game can show is covered, so no vanilla icon ever appears next to a Holo one.
"""
from __future__ import annotations

from PIL import Image

from .styles import StylePreset

SIZE = 9
HUD = "gui/sprites/hud"

_HEART = (".##.##.", "#######", "#######", ".#####.", "..###..", "...#...")     # drawn at (1, 1)
_FOOD = ("..###..", ".#####.", "#######", "#######", "#######", ".#####.", "..###..")  # hex cell at (1, 1)
_ARMOR = ("#######", "#######", "#######", ".#####.", ".#####.", "..###..", "...#...")  # shield at (1, 1)
_AIR = ("..###..", ".#...#.", "#.....#", "#.....#", "#.....#", ".#...#.", "..###..")   # ring at (1, 1)

# Heart colors per kind: (fill, light edge)
HEART_KINDS = {
    "": ((255, 70, 120), (255, 175, 205)),
    "poisoned_": ((120, 205, 60), (200, 255, 150)),
    "withered_": ((70, 60, 78), (160, 150, 170)),
    "frozen_": ((140, 215, 255), (225, 250, 255)),
    "absorbing_": ((255, 205, 70), (255, 240, 170)),
}
VEHICLE = ((255, 140, 60), (255, 210, 160))
HUNGER_TINT = (140, 200, 60)


def _cells(shape) -> list[tuple[int, int]]:
    return [(x + 1, y + 1) for y, row in enumerate(shape) for x, c in enumerate(row) if c == "#"]


def _edges(shape) -> set[tuple[int, int]]:
    on = set(_cells(shape))
    return {(x, y) for (x, y) in on if any((x + dx, y + dy) not in on for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def _mix(c, k: float, to=(255, 255, 255)) -> tuple:
    return tuple(int(c[i] * (1 - k) + to[i] * k) for i in range(3))


def _new() -> Image.Image:
    return Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))


def _filled(shape, fill, edge, half: bool = False, shine: bool = True) -> Image.Image:
    """Solid icon with a light rim; half = only the left half (x <= 4)."""
    img = _new()
    px = img.load()
    edges = _edges(shape)
    for (x, y) in _cells(shape):
        if half and x > 4:
            continue
        px[x, y] = (edge if (x, y) in edges else fill) + (255,)
    if shine:
        px[2, 2] = (255, 255, 255, 230)
    return img


def _outline(shape, edge, inner=(8, 16, 30, 170)) -> Image.Image:
    img = _new()
    px = img.load()
    edges = _edges(shape)
    for (x, y) in _cells(shape):
        px[x, y] = (edge + (255,)) if (x, y) in edges else inner
    return img


def _hardcore(img: Image.Image) -> Image.Image:
    """Hardcore mark: a dark slit down the middle of the heart."""
    img = img.copy()
    px = img.load()
    for y in (2, 3, 4):
        if px[4, y][3]:
            px[4, y] = (20, 10, 20, 255)
    return img


def _blink(img: Image.Image) -> Image.Image:
    """The flash shown while health changes: same shape, washed toward white."""
    img = img.copy()
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = _mix((r, g, b), 0.55) + (max(a, 200),)
    return img


def hearts(st: StylePreset) -> dict[str, Image.Image]:
    out = {}
    container = _outline(_HEART, st.edge)
    out["heart/container"] = container
    out["heart/container_blinking"] = _blink(container)
    out["heart/container_hardcore"] = _hardcore(container)
    out["heart/container_hardcore_blinking"] = _blink(_hardcore(container))
    for kind, (fill, edge) in HEART_KINDS.items():
        for part, half in (("full", False), ("half", True)):
            base = _filled(_HEART, fill, edge, half)
            out[f"heart/{kind}{part}"] = base
            out[f"heart/{kind}{part}_blinking"] = _blink(base)
            out[f"heart/{kind}hardcore_{part}"] = _hardcore(base)
            out[f"heart/{kind}hardcore_{part}_blinking"] = _blink(_hardcore(base))
    out["heart/vehicle_container"] = _outline(_HEART, VEHICLE[1])
    out["heart/vehicle_full"] = _filled(_HEART, *VEHICLE)
    out["heart/vehicle_half"] = _filled(_HEART, *VEHICLE, half=True)
    return out


def food(st: StylePreset) -> dict[str, Image.Image]:
    out = {}
    for suffix, color in (("", st.accent), ("_hunger", HUNGER_TINT)):
        edge = _mix(color, 0.5)
        out[f"food_empty{suffix}"] = _outline(_FOOD, _mix(color, 0.2) if suffix else st.edge)
        out[f"food_full{suffix}"] = _filled(_FOOD, color, edge)
        out[f"food_half{suffix}"] = _filled(_FOOD, color, edge, half=True)
    return out


def armor(st: StylePreset) -> dict[str, Image.Image]:
    steel, rim = (150, 200, 225), (225, 245, 255)
    empty = _outline(_ARMOR, st.edge)
    half = empty.copy()
    half.alpha_composite(_filled(_ARMOR, steel, rim, half=True))
    return {"armor_empty": empty, "armor_half": half, "armor_full": _filled(_ARMOR, steel, rim)}


def air(st: StylePreset) -> dict[str, Image.Image]:
    ring = _new()
    px = ring.load()
    for (x, y) in _cells(_AIR):
        px[x, y] = st.edge + (255,)
    for (x, y) in ((3, 3), (3, 4), (4, 3)):
        px[x, y] = (225, 250, 255, 230)                      # shine inside the bubble
    burst = _new()
    bp = burst.load()
    for (x, y) in _cells(_AIR):
        if (x + y) % 2 == 0:
            bp[x, y] = _mix(st.edge, 0.4) + (255,)          # broken ring
    empty = _new()
    ep = empty.load()
    for (x, y) in _cells(_AIR):
        ep[x, y] = st.edge + (90,)
    return {"air": ring, "air_bursting": burst, "air_empty": empty}


def all_icons(st: StylePreset) -> dict[str, Image.Image]:
    """{path under gui/sprites/hud (no .png): image}"""
    out = {}
    for part in (hearts, food, armor, air):
        out.update(part(st))
    return out
