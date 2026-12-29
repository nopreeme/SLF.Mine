"""Windows one can look through: tinted glass in a real frame, two blocks high, for tools/gen_town.py.

They are iron doors in a state that never comes up by itself: open without power (nobody opens an iron door by hand, and power sets both). So real iron
doors keep their look, a window can't be opened, light falls in, and nobody gets through. Which way it "faces" says how its thin plate lies in the wall and,
with the hinge, which of four looks it has: `state`."""
from __future__ import annotations
import numpy as np

import block_art as A

LOOKS = ("lattice", "white")                                   # one for each side the hinge can be on
HALVES = ("lower", "upper"); WAYS = ("south", "west", "north", "east")


def state(look, out, half):
    """The block for a wall whose outside is towards `out`; the door's thin plate then lies on that side."""
    i = LOOKS.index(look); return f"iron_door[facing={WAYS[(WAYS.index(out) + (3 if i else 1)) % 4]},half={half},hinge={('left', 'right')[i]},open=true,powered=false]"


def window(f, x, y, z, out="south", look="lattice"):
    """Into the wall of a frame (`out` as the frame sees it)."""
    for i, h in enumerate(HALVES): f.set(x, y + i, z, state(look, out, h))


def picture(look, high):
    """The old painted window with its panes made clear: a tint, and brighter streaks where the sky is mirrored."""
    a = A.lattice(A.WEATHERED, 1 if high else 0) if look == "lattice" else A.pane(A.CHALK, high); alpha = np.full(a.shape[:2], 255, np.uint8); p = A.DIM if look == "lattice" else A.GLASS
    for i, v in enumerate((150, 118, 122, 165, 190)): alpha[(a == p[i]).all(-1)] = v
    return np.dstack([a, alpha]).astype(np.uint8)


def model(high, rim=3.0, back=10.5, pane=13.2):
    """A frame flush with the outside (z = 16) and a pane a little behind it. `rim` as in the picture, in sixteenths."""
    E = []; face = lambda *uv: {"texture": "#all", "uv": list(uv)}; y0, y1 = (0, 16 - rim) if high else (rim, 16)
    for a, b in ((0, rim), (16 - rim, 16)): E.append({"from": [a, 0, back], "to": [b, 16, 16], "faces": {"south": face(a, 0, b, 16), "north": face(16 - b, 0, 16 - a, 16), **{s: face(1.6, 0, 2.4, 16) for s in ("east", "west")}}})
    a, b = (16 - rim, 16) if high else (0, rim); E.append({"from": [rim, a, back], "to": [16 - rim, b, 16], "faces": {"south": face(rim, 16 - b, 16 - rim, 16 - a), "north": face(rim, 16 - b, 16 - rim, 16 - a), **{s: face(1.6, 4, 2.4, 14) for s in ("up", "down")}}})
    E.append({"from": [rim, y0, pane], "to": [16 - rim, y1, pane + 0.6], "faces": {s: face(rim, 16 - y1, 16 - rim, 16 - y0) for s in ("south", "north")}}); return E


def blockstate():
    """The game's own iron door, and our windows where `powered` is false though it stands open."""
    V = {}; ways = ("east", "south", "west", "north")
    for i, way in enumerate(ways):
        for half, part in (("lower", "bottom"), ("upper", "top")):
            for hinge in ("left", "right"):
                q = f"facing={way},half={half},hinge={hinge},open="; y = 90 * i; o = (y + (90 if hinge == "left" else 270)) % 360; m = f"minecraft:block/iron_door_{part}_{hinge}"; turned = lambda m, y: {"model": m, **({"y": y} if y else {})}
                for power in ("false", "true"): V[q + f"false,powered={power}"] = turned(m, y)
                V[q + "true,powered=true"] = V[q + "true,powered=false"] = turned(m + "_open", o)
    for look in LOOKS:
        for i, out in enumerate(WAYS):
            for half in HALVES: V[state(look, out, half)[10:-1]] = {"model": f"slf:block/town/glass_{look}_{half}", **({"y": 90 * i} if i else {})}
    return {"variants": V}
