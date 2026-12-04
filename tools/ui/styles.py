"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/styles.py).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from dataclasses import dataclass

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]


@dataclass(frozen=True)
class StylePreset:
    name: str
    panel: RGBA        # main panel fill (translucent)
    edge: RGB          # crisp 1px outline
    glow: RGB          # inner glow ring color
    slot_fill: RGBA
    slot_edge: RGBA
    accent: RGB        # title banners (kept light so the game's dark-gray titles stay readable)
    highlight: RGB     # hover / selected states
    disabled: RGB
    bar_fill: RGB      # xp bar / progress
    nubs: bool = False # bright "holo" caps on cut corners


PRESETS: dict[str, StylePreset] = {p.name: p for p in (
    StylePreset("Neon Hex", (10, 18, 34, 205), (57, 255, 140), (57, 255, 140),
                (4, 10, 22, 175), (57, 255, 140, 150), (255, 120, 196), (170, 255, 210),
                (90, 100, 110), (57, 255, 140)),
    StylePreset("Frost Glass", (38, 86, 150, 160), (150, 225, 255), (120, 200, 255),
                (14, 36, 70, 165), (150, 225, 255, 160), (255, 206, 84), (225, 248, 255),
                (110, 125, 140), (120, 210, 255)),
    StylePreset("Midnight Gold", (12, 12, 20, 220), (120, 210, 255), (90, 170, 255),
                (4, 4, 10, 185), (120, 210, 255, 140), (255, 205, 90), (255, 235, 160),
                (95, 95, 105), (255, 200, 70)),
    StylePreset("Sakura Pulse", (26, 14, 42, 205), (255, 125, 205), (255, 90, 190),
                (12, 6, 24, 175), (255, 125, 205, 150), (255, 170, 215), (255, 210, 240),
                (110, 95, 115), (255, 120, 200)),
    # Holographic game-menu look: navy glass, glowing cyan edges, bright corner caps,
    # pale-yellow tag banners (readable under the game's dark-gray titles).
    StylePreset("Holo", (10, 22, 42, 208), (90, 220, 255), (90, 220, 255),
                (6, 16, 30, 188), (90, 220, 255, 150), (250, 232, 140), (200, 246, 255),
                (80, 100, 120), (90, 220, 255), nubs=True),
)}

DEFAULT_PRESET = "Neon Hex"

# Quick tint swatches shown in the adjustments panel: (label, RGB)
TINT_SWATCHES: tuple[tuple[str, RGB], ...] = (
    ("Neon green", (57, 255, 140)),
    ("Ice blue", (140, 220, 255)),
    ("Hot pink", (255, 110, 190)),
    ("Gold", (255, 200, 60)),
    ("Deep navy", (26, 42, 85)),
)
