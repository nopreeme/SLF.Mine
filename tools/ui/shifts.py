"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/hud/layout.py, space shifts).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from . import vanilla as config

_POS = [chr(0xE000 + k) for k in range(11)]     # +1, +2, +4, ... +1024 px
_NEG = [chr(0xE010 + k) for k in range(11)]     # -1, -2, ... -1024 px


def space_advances() -> dict[str, int]:
    adv = {" ": config.HUD_SPACE_ADVANCE}
    for k in range(11):
        adv[_POS[k]] = 1 << k
        adv[_NEG[k]] = -(1 << k)
    return adv


def shift(px: int) -> str:
    """Invisible characters that move the cursor by px (negative = left)."""
    table = _POS if px >= 0 else _NEG
    n, out = abs(px), []
    for k in range(10, -1, -1):
        while n >= (1 << k):
            out.append(table[k])
            n -= 1 << k
    return "".join(out)


