"""How the people of the towns look: skins, clothes and 3D head pieces, painted by the minecraft-model skill's skinpaint.py (which
explains the keys). tools/gen_npcs.py puts them in the pack.

    python tools/npc_looks.py --sheet DIR [name ...]        # draws them from several sides
"""
from __future__ import annotations
import json, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS.parent / ".claude" / "skills" / "minecraft-model" / "scripts"))
SHARED = json.loads((TOOLS / "ref_models" / "palettes.json").read_text(encoding="utf-8"))
SKIN = {"fair": ["#8c4f4a", "#c07f69", "#e8b394", "#fbd8b8", "#fff0d8"], "tan": ["#6e3a34", "#a0624a", "#cd9068", "#e8b589", "#fad3a8"], "ruddy": ["#7c3a38", "#b4654f", "#de9877", "#f3bd98", "#ffdcbd"],
        "brown": ["#3c211f", "#623829", "#8c5839", "#b07a50", "#cf9e70"]}
WHITE = ["#6e7690", "#a3abc0", "#cfd5e0", "#eef1f5", "#ffffff"]


def full(pal, level=0.0): return {"pal": pal, "band": [0, 12], "level": level}
def band(pal, a, b, level=0.0, ink=0.0): return {"pal": pal, "band": [a, b], "level": level, "ink": ink}
def poly(pal, pts, level=0.0, ink=0.2, **k): return {"pal": pal, "poly": pts, "level": level, "ink": ink, **k}
def line(pal, pts, w=0.5, level=0.0, ink=0.0, **k): return {"pal": pal, "line": pts, "w": w, "level": level, "ink": ink, **k}
def fold(pts, k=-0.16, w=0.8, **m): return {"line": pts, "w": w, "k": k, **m}


def face(eyes="open", brows="calm", mouth="calm", scar=False, blush=False, freckles=False, lashes=False):
    """The front of the head, 16 x 16. l lash, i iris, d dark iris, w white, g glint, b brow, m mouth, n shadow, r blush, s scar, f freckle."""
    F = [["."] * 16 for _ in range(16)]
    def put(x, y, t, mirror=True):
        for k, c in enumerate(t):
            if c == " ": continue
            F[y][x + k] = c
            if mirror: F[y][15 - x - k] = c
    if eyes == "open": put(3, 7, "lll"); put(3, 8, "wdd"); put(3, 9, "wid"); put(3, 10, "wii"); F[8][4] = F[8][11] = "g"
    elif eyes == "stern": put(3, 8, "lll"); put(3, 9, "wdi"); put(3, 10, "wii")
    elif eyes == "round": put(3, 7, "lll"); put(2, 8, "l"); put(3, 8, "wdd"); put(3, 9, "wdi"); put(3, 10, "wii"); put(4, 11, "ii"); F[8][4] = F[8][11] = "g"
    elif eyes == "closed": put(3, 9, "lll"); put(2, 10, "l"); put(6, 10, "l")
    elif eyes == "tired": put(3, 8, "lll"); put(3, 9, "wdi"); put(3, 10, "nnn")
    if lashes: put(2, 7, "l"); put(2, 8, "l")
    if brows == "calm": put(3, 5, "bbb")
    elif brows == "stern": put(2, 5, "b"); put(3, 6, "bbb"); put(5, 7, "bb") if eyes == "stern" else None
    elif brows == "worried": put(2, 6, "bb"); put(4, 5, "bb"); put(5, 4, "b")
    elif brows == "bushy": put(2, 6, "bbbb"); put(3, 5, "bbb")
    put(7, 11, "n")
    if mouth == "calm": put(6, 13, "mm")
    elif mouth == "smile": put(5, 12, "m"); put(6, 13, "mm")
    elif mouth == "open": put(6, 12, "mm"); put(6, 13, "oo")
    elif mouth == "frown": put(6, 13, "mm"); put(5, 14, "m")
    if blush: put(2, 11, "rr")
    if freckles: put(3, 11, "f"); put(5, 12, "f"); put(2, 12, "f")
    if scar:
        for x, y in ((12, 6), (12, 7), (13, 10), (13, 11), (12, 12), (12, 13)): F[y][x] = "s"
    return ["".join(r) for r in F]


def tints(skin, iris, dark, brow): s = SKIN[skin]; return {"l": "#2a1626", "i": iris, "d": dark, "w": "#fdf6ee", "g": "#ffffff", "b": brow, "m": "#8c3f3c", "o": "#fff4ea", "n": s[2] if skin != "fair" else "#dfa386", "r": "#f39a86", "s": "#b2544c", "f": s[1]}


BARE = {"shapes": [full("skin", 0.12)]}
HEAD = {"shapes": [full("skin", 0.14)], "light": [{"at": [0, 7.6], "r": [3.4, 1.4], "k": -0.1}, {"at": [4.6, 4.8], "r": [1.0, 1.4], "k": 0.12, "mirror": True}]}


def elder():
    robe = [full("robe"), line("gold", [[-3.4, 0], [0, 4.2], [3.4, 0]], 0.9, 0.1, 0.2), poly("linen", [[-2.9, 0], [2.9, 0], [0, 3.6]], 0.1), line("gold", [[0, 4], [0, 12]], 1.0, 0.1, 0.2)]
    return {"palettes": {"skin": SKIN["fair"], "robe": ["#0e3034", "#175047", "#23765a", "#3f9e6c", "#7cc98a"], "gold": SHARED["gold"], "linen": SHARED["linen"], "hair": WHITE, "dark": SHARED["darkwood"], "leather": SHARED["leather"]},
            "skin": {"head": HEAD, "body": {"shapes": robe}, "arm": {"shapes": [band("robe", 0, 12), band("skin", 10, 12, 0.12)]}, "leg": {"shapes": [full("robe", -0.2), band("dark", 9, 12)]}},
            "face": face("closed", "none", "none"), "colours": tints("fair", "#4a7a5a", "#2b4a3c", "#ffffff"),
            "outfit": {"body": {"shapes": [full("robe", 0.04), poly("robe", [[-4, 0], [-2.7, 0], [-1.0, 6], [-1.4, 12], [-4, 12]], 0.16, mirror=True), poly(None, [[-2.6, -1], [2.6, -1], [0, 3.4]]), line("gold", [[-2.9, -0.2], [0, 3.9], [2.9, -0.2]], 0.9, 0.15, 0.25),
                                             line("gold", [[0, 3.9], [0, 12]], 0.9, 0.05, 0.2), band("leather", 7.6, 9.3, 0.1, 0.25), poly("gold", [[-0.95, 7.3], [0.95, 7.3], [0.95, 9.6], [-0.95, 9.6]], 0.25), line("gold", [[2.4, 9.3], [2.6, 12]], 0.6, 0.2, 0.2)],
                                  "light": [fold([[2.6, 2], [1.6, 7]], mirror=True), fold([[9.6, 1], [9.4, 7]], mirror=True), fold([[12, 0], [12, 7]], 0.1)]},
                         "arm": {"shapes": [band("robe", 0, 10.6, 0.04), band("gold", 9.4, 10.6, 0.05, 0.25), poly("robe", [[-9, 0], [9, 0], [9, 2.4], [-9, 2.4]], 0.18)], "light": [fold([[0.8, 3], [-0.6, 9]]), fold([[-4, 3], [-3.4, 9]])], "top": [full("robe", 0.2)]},
                         "leg": {"shapes": [band("robe", 0, 11.2), band("gold", 10.2, 11.2, 0.0, 0.2), line("gold", [[2, 0], [2, 11]], 0.9, 0.05, 0.2)], "light": [fold([[-1.2, 1], [-0.7, 10]]), fold([[0.6, 3], [0.9, 10]], 0.1), fold([[-4.4, 1], [-4, 10]]), fold([[7, 1], [7.2, 10]])]}},
            "head": {"density": 2, "parts": [
                {"name": "side", "pal": "hair", "blob": [12.2, 7.2, 7.0], "r": [1.5, 3.4, 3.4], "step": 1.4, "power": 2.6, "mirror": True, "base": 0.6},
                {"name": "back", "pal": "hair", "blob": [8, 6.6, 4.0], "r": [4.6, 3.8, 1.7], "step": 1.5, "power": 2.8, "base": 0.55},
                {"name": "beard", "pal": "hair", "rows": [[-3.6, 0.7, 0.6, 8, 13.0], [-1.0, 2.0, 1.1, 8, 13.1], [2.0, 3.3, 1.5, 8, 12.9], [5.2, 4.3, 1.2, 8, 12.5]], "step": 1.3, "base": 0.62},
                {"name": "jaw", "pal": "hair", "blob": [11.7, 5.0, 10.4], "r": [1.1, 1.9, 2.2], "step": 1.3, "mirror": True, "base": 0.6},
                {"name": "stache", "pal": "hair", "plate": [[8, 6.9], [10.6, 6.7], [12.4, 5.3], [12.0, 4.6], [9.6, 5.1], [8, 5.6]], "axis": "z", "at": 13.6, "d": 1.2, "cell": 0.5, "mirror": True, "base": 0.8},
                {"name": "brow", "pal": "hair", "plate": [[8.9, 9.0], [9.4, 10.3], [11.6, 10.1], [13.0, 8.6], [11.4, 9.0]], "axis": "z", "at": 12.5, "d": 1.0, "cell": 0.5, "mirror": True, "base": 0.8}],
                "groups": {}, "decals": [{"on": ["beard"], "from": "front", "line": [[7.0, 4.2], [7.4, -2.0]], "w": 0.5, "pal": "hair", "level": -0.25}, {"on": ["beard"], "from": "front", "line": [[9.4, 4.2], [8.8, -1.0]], "w": 0.5, "pal": "hair", "level": -0.25}]},
            "hand": "elder_staff"}


def guard_captain():
    mail = {"shapes": [full("mail")]}
    return {"palettes": {"skin": SKIN["tan"], "steel": SHARED["steel"], "mail": SHARED["iron"], "teal": ["#0c2c44", "#125a6c", "#1f8a94", "#4cbcb8", "#a5ecdc"], "gold": SHARED["gold"], "leather": SHARED["leather"], "hair": ["#23181f", "#3c2a2c", "#5a4038", "#7a5a48", "#9c7a60"], "black": SHARED["blacksteel"]},
            "skin": {"head": HEAD, "body": mail, "arm": {"shapes": [full("mail"), band("leather", 9, 12, 0.1)]}, "leg": {"shapes": [full("mail", -0.1), band("black", 9, 12)]}},
            "face": face("stern", "stern", "frown", scar=True), "colours": tints("tan", "#3f7fa8", "#1f3f63", "#4a3028"),
            "outfit": {"body": {"shapes": [full("teal", 0.05), band("steel", 0, 1.6, 0.1, 0.25), poly("steel", [[4, 0], [8, 0], [8, 6.2], [4, 6.2]], 0.0, 0.2, mirror=True), poly("teal", [[-3.4, 0.8], [3.4, 0.8], [3.4, 12], [-3.4, 12]], 0.12), line("gold", [[-3.5, 1], [-3.5, 12]], 0.6, 0.1, 0.2, mirror=True),
                                             poly("gold", [[-1.9, 2.9], [1.9, 2.9], [1.9, 5.2], [0, 7.4], [-1.9, 5.2]], 0.1, 0.3), poly("teal", [[-1.0, 3.8], [-0.4, 3.8], [-0.4, 4.4], [0.4, 4.4], [0.4, 3.8], [1.0, 3.8], [1.0, 5.0], [0, 6.2], [-1.0, 5.0]], -0.15, 0.0),
                                             band("leather", 8.4, 10.0, 0.05, 0.25), poly("gold", [[-0.9, 8.1], [0.9, 8.1], [0.9, 10.3], [-0.9, 10.3]], 0.2)],
                                  "light": [fold([[2.4, 5], [2.0, 8.4]], mirror=True), fold([[1.4, 10], [1.8, 12]], mirror=True)]},
                         "arm": {"shapes": [band("steel", 0, 4.4, 0.08), band("steel", 4.4, 5.4, -0.16), band("steel", 7.4, 10.8, 0.0), band("gold", 3.8, 4.5, 0.1, 0.25), band("gold", 7.4, 8.0, 0.05, 0.2), line("steel", [[-9, 2.1], [9, 2.1]], 0.4, -0.3)], "top": [full("steel", 0.15)], "light": [{"at": [-1.0, 1.2], "r": [2.4, 1.2], "k": 0.2}]},
                         "leg": {"shapes": [poly("teal", [[-1.7, 0], [3, 0], [3, 5.6], [-1.7, 5.0]], 0.05), poly("teal", [[5, 0], [9, 0], [9, 5.6], [6.2, 5.6]], 0.0), line("gold", [[-1.7, 5.0], [3, 5.6]], 0.6, 0.1, 0.2), band("steel", 7, 12, -0.02), poly("steel", [[-1.7, 5.9], [1.7, 5.9], [1.3, 8.4], [-1.3, 8.4]], 0.2, 0.3), band("steel", 10.6, 12, -0.18)]}},
            "head": {"density": 2, "parts": [
                {"name": "dome", "pal": "steel", "blob": [8, 12.3, 7.9], "r": [5.4, 2.9, 5.5], "step": 0.7, "power": 2.5, "base": 0.52, "light": 0.3},
                {"name": "lining", "pal": "steel", "box": [3.7, 10.4, 3.7, 12.3, 12.4, 12.3], "base": 0.6},
                {"name": "ridge", "pal": "gold", "plate": [[13.6, 11.2], [12.6, 13.6], [10.6, 15.0], [8, 15.4], [5.4, 15.0], [3.4, 13.6], [2.4, 11.2], [3.6, 11.2], [5.6, 13.4], [8, 14.0], [10.4, 13.4], [12.4, 11.2]], "axis": "x", "at": 8, "d": 1.2, "cell": 0.5, "base": 0.6},
                {"name": "band", "pal": "gold", "box": [2.4, 9.6, 2.2, 13.6, 10.6, 13.7], "base": 0.6},
                {"name": "back", "pal": "steel", "box": [2.9, 4.0, 2.6, 13.1, 9.8, 4.3], "base": 0.46}, {"name": "side", "pal": "steel", "box": [12.1, 4.2, 4.2, 13.1, 9.8, 9.8], "mirror": True, "base": 0.5},
                {"name": "cheek", "pal": "steel", "plate": [[9.4, 9.5], [13.1, 9.5], [13.1, 4.6], [11.6, 3.4], [10.6, 5.2], [10.2, 8.0]], "axis": "x", "at": 12.6, "d": 1.0, "cell": 0.5, "mirror": True, "base": 0.55},
                {"name": "nasal", "pal": "steel", "box": [7.3, 6.2, 12.3, 8.7, 10.2, 13.6], "base": 0.68},
                {"name": "holder", "pal": "gold", "box": [7.2, 14.6, 5.4, 8.8, 16.0, 10.8], "base": 0.55},
                {"name": "plume", "pal": "teal", "plate": [[12.4, 15.6], [12.8, 18.2], [11.4, 20.4], [8.4, 21.4], [4.8, 20.6], [1.6, 18.0], [-0.4, 14.2], [-1.2, 10.0], [-0.4, 7.4], [0.8, 10.4], [1.8, 13.6], [4.4, 15.8], [8.4, 16.4]], "axis": "x", "at": 8, "d": 2.0, "cell": 0.8, "base": 0.62, "rim": [0.9, -0.18]}],
                "decals": [{"on": ["plume"], "from": "sides", "line": [[11, 16.4], [9, 20.6]], "w": 0.5, "pal": "teal", "level": 0.25}, {"on": ["plume"], "from": "sides", "line": [[7, 16.4], [4.4, 20]], "w": 0.5, "pal": "teal", "level": 0.25}, {"on": ["plume"], "from": "sides", "line": [[3, 14.8], [0.6, 16]], "w": 0.5, "pal": "teal", "level": 0.25}]},
            "hand": "guard_halberd"}


def garren():
    return {"palettes": {"skin": SKIN["ruddy"], "shirt": ["#1c1a28", "#2f2c3c", "#474253", "#625b6a", "#837b86"], "apron": ["#3a1f22", "#643829", "#935a36", "#b98049", "#dcab6c"], "beard": ["#3e1214", "#74231a", "#ab3f22", "#d9662f", "#f79a52"], "trousers": ["#1f2036", "#323552", "#4a4f70", "#686e8e", "#8d93ac"],
                         "leather": SHARED["leather"], "brass": SHARED["brass"], "glass": SHARED["aqua"], "iron": SHARED["iron"], "black": SHARED["blacksteel"]},
            "skin": {"head": {**HEAD, "shapes": [*HEAD["shapes"], poly("skin", [[2.2, 1.0], [3.4, 1.4], [3.2, 2.2], [2.0, 1.8]], -0.35, 0)]}, "body": {"shapes": [full("shirt"), poly("skin", [[-1.6, 0], [1.6, 0], [0, 2.4]], 0.05)]},
                     "arm": {"shapes": [full("skin", 0.12), band("shirt", 0, 5.4)], "light": [fold([[1, 6], [1, 9]], -0.12), {"at": [-1, 7], "r": [1, 1.6], "k": 0.12}]}, "sleeve": {"shapes": [band("shirt", 4.4, 6.0, 0.14)]},
                     "leg": {"shapes": [full("trousers"), band("black", 8.4, 12)], "light": [fold([[-1, 1], [0, 8]])]}, "pants": {"shapes": [band("black", 8.4, 9.6, 0.15)]}},
            "face": face("stern", "bushy", "none"), "colours": {**tints("ruddy", "#4a6a8c", "#26374f", "#8a2f1c")},
            "outfit": {"body": {"shapes": [poly("apron", [[-3.0, 0.6], [3.0, 0.6], [3.4, 4], [5.4, 6.2], [5.4, 12], [-5.4, 12], [-5.4, 6.2], [-3.4, 4]], 0.08), line("leather", [[2.6, 1.2], [3.6, -0.5]], 0.9, 0.1, 0.2, mirror=True), line("leather", [[8.6, -0.5], [12, 6.6]], 1.0, 0.05, 0.2, mirror=True),
                                             band("leather", 7.2, 8.5, 0.05, 0.25), poly("brass", [[-0.9, 6.9], [0.9, 6.9], [0.9, 8.8], [-0.9, 8.8]], 0.2), poly("apron", [[-2.0, 2.6], [2.0, 2.6], [2.0, 5.6], [-2.0, 5.6]], -0.14, 0.25), line("apron", [[-2, 3.2], [2, 3.2]], 0.5, 0.3), poly("iron", [[0.6, 1.4], [1.4, 1.4], [1.4, 3.0], [0.6, 3.0]], 0.3, 0.2)]},
                         "arm": {"shapes": [band("leather", 8.4, 12, 0.08), band("leather", 8.4, 9.4, 0.3, 0.3)], "bottom": [full("leather", -0.1)]},
                         "leg": {"shapes": [poly("apron", [[-1.8, 0], [2.4, 0], [2.4, 6.6], [-1.4, 6.0]], 0.02), poly("apron", [[-3.4, 0], [-1.6, 0], [-1.4, 6], [-2.4, 5.2]], -0.12, 0), line("apron", [[-1.6, 5.9], [2.4, 6.5]], 0.5, -0.3)], "light": [fold([[0.4, 1], [0.8, 6]])]}},
            "head": {"density": 2, "parts": [
                {"name": "beard", "pal": "beard", "rows": [[0.2, 1.6, 1.0, 8, 12.7], [2.2, 3.4, 1.5, 8, 12.6], [4.6, 4.5, 1.5, 8, 12.2], [6.4, 4.6, 0.9, 8, 11.9]], "step": 1.25, "base": 0.56},
                {"name": "jaw", "pal": "beard", "blob": [11.9, 5.4, 9.8], "r": [0.9, 2.6, 2.4], "step": 1.3, "power": 3, "mirror": True, "base": 0.5},
                {"name": "stache", "pal": "beard", "plate": [[8, 7.2], [10.4, 7.2], [12.2, 5.8], [12.0, 5.0], [9.8, 5.5], [8, 5.9]], "axis": "z", "at": 13.6, "d": 1.4, "cell": 0.5, "mirror": True, "base": 0.78},
                {"name": "ear", "pal": "skin", "box": [11.9, 6.8, 7.2, 12.8, 9.2, 8.8], "mirror": True, "base": 0.62},
                {"name": "strap", "pal": "leather", "box": [3.6, 10.5, 3.6, 12.4, 11.5, 12.4], "base": 0.5},
                {"name": "rim", "pal": "brass", "box": [8.6, 9.8, 12.2, 11.6, 12.4, 13.6], "mirror": True, "base": 0.6}, {"name": "lens", "pal": "glass", "box": [9.2, 10.4, 13.5, 11.0, 11.8, 13.8], "mirror": True, "base": 0.62}, {"name": "bridge", "pal": "brass", "box": [7.4, 10.8, 12.3, 8.6, 11.4, 13.2], "base": 0.45}],
                "decals": [{"on": ["beard"], "from": "front", "line": [[6.2, 4.6], [7.2, 0.8]], "w": 0.5, "pal": "beard", "level": -0.28}, {"on": ["beard"], "from": "front", "line": [[10.0, 4.8], [9.0, 1.2]], "w": 0.5, "pal": "beard", "level": -0.28}, {"on": ["lens"], "from": "front", "line": [[9.5, 10.7], [10.5, 11.7]], "w": 0.5, "pal": "glass", "level": 0.4}, {"on": ["lens_m"], "from": "front", "line": [[5.3, 10.7], [6.3, 11.7]], "w": 0.5, "pal": "glass", "level": 0.4}]},
            "hand": "smith_hammer", "scale": 1.06}


def forgemaster():
    """Secondil's blacksmith, after the anime (episode 2): grey hair combed back, a beard along the jaw, a cream shirt open at the neck."""
    grey = ["#363842", "#565861", "#777a81", "#96999e", "#bcbfc2"]; mauve = ["#2f2430", "#4c3d4b", "#6d5a69", "#8d7787", "#ad98a6"]; apron = ["#232f3b", "#384753", "#52636f", "#71828c", "#96a5ac"]
    shirt = ["#77776f", "#a3a399", "#c6c6ba", "#dfdfd4", "#f3f3ea"]
    return {"palettes": {"skin": SKIN["tan"], "hair": grey, "shirt": shirt, "strap": mauve, "apron": apron, "trousers": CLOTH["slate"], "leather": LEATHER, "black": BLACK, "iron": SHARED["iron"]},
            "skin": {"head": {**HEAD, "shapes": [*HEAD["shapes"], line("skin", [[-2.4, 3.6], [2.4, 3.6]], 0.5, -0.14), poly("hair", [[4, 0], [16, 0], [16, 6.6], [12, 6.6], [9, 4.6], [5.4, 3.8], [4, 2.4]], -0.05, 0.1, mirror=True)], "top": [full("hair")]},
                     "body": {"shapes": [full("shirt"), poly("skin", [[-3.0, 0], [3.0, 0], [1.4, 2.4], [0, 5.2], [-1.4, 2.4]], 0.06), line("shirt", [[-3.2, 0], [-1.7, 2.5], [0, 5.6], [1.7, 2.5], [3.2, 0]], 0.5, 0.22), line("shirt", [[0, 5], [0, 8]], 0.4, -0.22), line("strap", [[2.9, 6.0], [3.3, -0.5]], 1.4, 0.06, 0.2, mirror=True)], "top": [line("strap", [[3.2, -4], [3.2, 4]], 1.4, 0.06, 0.2, mirror=True)]},
                     "arm": {"shapes": [full("skin", 0.1), band("shirt", 0, 5.8, 0.05)], "light": [fold([[1, 6.4], [1, 9.4]], -0.12), fold([[0.8, 1], [0.2, 5]]), {"at": [-1, 7.6], "r": [1, 1.6], "k": 0.12}]}, "sleeve": {"shapes": [band("shirt", 4.6, 6.4, 0.16)]},
                     "leg": {"shapes": [full("trousers"), band("black", 8.2, 12)], "light": [fold([[-1, 1], [0, 8]])]}, "pants": {"shapes": [band("black", 8.2, 9.4, 0.18)]}},
            "face": face("stern", "stern", "none"), "colours": {**tints("tan", "#2f7a6a", "#123f3a", grey[1])},
            "outfit": {"body": {"shapes": [poly("apron", [[-3.2, 5.4], [3.2, 5.4], [5.4, 7.2], [5.4, 12], [-5.4, 12], [-5.4, 7.2]], 0.06), line("apron", [[-3.2, 5.7], [3.2, 5.7]], 0.6, 0.28), line("strap", [[2.9, 6.0], [3.2, 2.6]], 1.4, 0.06, 0.25, mirror=True), line("strap", [[8.8, -0.5], [11.4, 7.2]], 1.4, 0.0, 0.25, mirror=True),
                                             band("strap", 7.6, 8.8, 0.02, 0.25), poly("iron", [[2.3, 5.4], [3.5, 5.4], [3.5, 6.6], [2.3, 6.6]], 0.2, 0.25, mirror=True), poly("apron", [[-2.2, 9.2], [2.2, 9.2], [2.2, 11.6], [-2.2, 11.6]], -0.14, 0.25)]},
                       "leg": {"shapes": [poly("apron", [[-1.8, 0], [2.4, 0], [2.4, 7.2], [-1.4, 6.8]], 0.02), poly("apron", [[-3.4, 0], [-1.6, 0], [-1.4, 6.6], [-2.6, 6.0]], -0.12, 0), line("apron", [[-1.6, 6.6], [2.4, 7.0]], 0.5, 0.2)], "light": [fold([[0.4, 1], [0.8, 6]])]}},
            "head": {"parts": [
                box("crown", "hair", [3.5, 11.4, 3.4, 12.5, 12.7, 11.8], 0.66, fur=0.12), box("back", "hair", [3.4, 6.2, 3.0, 12.6, 12.3, 4.6], 0.5, fur=0.12), box("side", "hair", [11.8, 8.6, 4.0, 12.7, 12.2, 11.2], 0.58, True, fur=0.12),
                plate("quiff", "hair", [[8, 11.2], [9.4, 12.0], [11.4, 11.4], [12.4, 10.0], [12.5, 12.8], [11.4, 13.4], [8, 13.4]], "z", 12.4, 1.4, 0.74, True), plate("lock", "hair", [[8.3, 12.2], [9.4, 11.9], [9.6, 10.4], [9.0, 9.9]], "z", 13.0, 0.6, 0.6),
                box("burn", "hair", [11.8, 4.0, 8.6, 12.7, 8.8, 11.4], 0.54, True, fur=0.12), {"name": "jaw", "pal": "hair", "blob": [11.5, 4.4, 10.6], "r": [1.3, 2.4, 2.4], "step": 1.1, "power": 3, "mirror": True, "base": 0.52},
                {"name": "beard", "pal": "hair", "rows": [[2.0, 3.4, 1.0, 8, 12.4], [3.2, 4.3, 1.2, 8, 12.2], [4.6, 3.0, 0.9, 8, 12.3]], "step": 1.2, "base": 0.55}, plate("stache", "hair", [[8, 7.0], [10.0, 7.0], [11.2, 5.9], [11.0, 5.3], [9.6, 5.7], [8, 6.0]], "z", 13.1, 1.0, 0.76, True),
                box("ear", "skin", [12.0, 6.9, 7.0, 12.9, 9.1, 8.6], 0.6, True)],
                "decals": [{"on": ["beard"], "from": "front", "line": [[x, 4.6], [x + 0.4, 2.0]], "w": 0.5, "pal": "hair", "level": -0.24} for x in (6.0, 9.4)]},
            "hand": "forge_hammer", "scale": 1.05}


# ---------------------------------------------------------------------------- townsfolk: hair, hats and clothes to mix
HAIR = {"brown": ["#2a171d", "#4a2a26", "#74442f", "#9f663c", "#c98e52"], "black": ["#120f19", "#1c1a27", "#2a2938", "#3d3e51", "#5c6076"], "blond": ["#5c3a26", "#96672f", "#cf9a43", "#f0c768", "#fdeaa4"], "ginger": ["#46181a", "#7c2f20", "#b85428", "#e2813c", "#f8b36a"],
        "grey": ["#3d4256", "#666d82", "#969db0", "#c3c9d5", "#eaedf2"], "plum": ["#2a1434", "#4c2656", "#784078", "#a9639c", "#d695c0"]}
CLOTH = {"blue": ["#16203f", "#24386a", "#38599a", "#5b86c4", "#9bbfe6"], "red": ["#3a1020", "#6b1f2c", "#a23a37", "#cf6249", "#ef9a74"], "green": ["#12302e", "#1f4f3b", "#357a49", "#62a75c", "#a5d482"], "mustard": ["#4a2a1e", "#875023", "#c4832e", "#e8b04a", "#f9da88"],
         "purple": ["#24153f", "#412a6b", "#67469a", "#9270c2", "#c4a8e4"], "brown": ["#2b1a20", "#50322c", "#7a5038", "#a5744c", "#cf9f6c"], "slate": ["#1d2133", "#323a52", "#505b77", "#76839d", "#a7b3c6"], "cream": SHARED["linen"], "teal": SHARED["teal"], "rose": ["#4a1b36", "#86365a", "#c0607f", "#e693a2", "#fac6c4"]}
BLACK, LEATHER, STEEL, GOLD = SHARED["blacksteel"], SHARED["leather"], SHARED["steel"], SHARED["gold"]


def box(name, pal, b, base=0.55, mirror=False, **k): return {"name": name, "pal": pal, "box": b, "base": base, **({"mirror": True} if mirror else {}), **k}
def plate(name, pal, pts, axis, at, d, base=0.6, mirror=False, **k): return {"name": name, "pal": pal, "plate": pts, "axis": axis, "at": at, "d": d, "cell": 0.5, "base": base, **({"mirror": True} if mirror else {}), **k}


FRINGE = {"messy": [[3.5, 12.6], [12.5, 12.6], [12.5, 9.2], [11.5, 10.2], [10.5, 9.4], [9.2, 10.8], [7.8, 9.6], [6.4, 11.0], [5.0, 9.4], [3.5, 9.8]], "parted": [[3.5, 12.6], [12.5, 12.6], [12.5, 8.2], [11.8, 9.4], [10.6, 10.4], [9.4, 11.4], [8.4, 11.0], [6.4, 10.0], [4.6, 9.0], [3.5, 8.4]],
          "bowl": [[3.5, 12.6], [12.5, 12.6], [12.5, 9.6], [10, 9.8], [8, 9.5], [6, 9.8], [3.5, 9.6]], "swept": [[3.5, 12.6], [12.5, 12.6], [12.5, 10.6], [10, 11.2], [7.4, 10.6], [5.2, 9.4], [3.5, 8.0]]}


def hair(cut="short", fringe="messy", top=True):
    """3D hair in the palette "hair": short, long, bun or tail."""
    f = {"fur": 0.13}; low = {"short": 6.6, "long": -1.5, "bun": 7.0, "tail": 7.0, "bob": 4.4}[cut]
    P = [box("crown", "hair", [3.4, 11.4, 3.4, 12.6, 13.0, 12.4], 0.66, **f), box("back", "hair", [3.4, low, 3.0, 12.6, 12.4, 4.5], 0.5, **f), box("side", "hair", [11.8, max(low, 3.0) if cut in ("long", "bob") else 8.0, 4.0, 12.7, 12.0, 10.2 if cut != "short" else 9.0], 0.55, True, **f)] if top else [box("back", "hair", [3.4, low, 3.0, 12.6, 9.6, 4.5], 0.5, **f), box("side", "hair", [11.8, max(low, 3.0), 4.0, 12.7, 9.6, 10.2], 0.55, True, **f)]
    if fringe: P.append(plate("fringe", "hair", FRINGE[fringe], "z", 12.5, 1.0, 0.72))
    if cut in ("long", "bob"): P.append(plate("lock", "hair", [[11.2, 10.4], [12.7, 10.4], [12.7, 4.0], [12.0, 2.6], [11.4, 5.0]], "z", 12.3, 1.0, 0.66, True))
    if cut == "bun": P += [{"name": "bun", "pal": "hair", "blob": [8, 12.4, 2.8], "r": [2.3, 2.2, 2.0], "step": 1.0, "power": 2.4, "base": 0.6}, box("tie", "ribbon", [6.6, 10.6, 2.6, 9.4, 11.6, 4.4], 0.6)]
    if cut == "tail": P += [box("tie", "ribbon", [7.0, 10.0, 1.6, 9.0, 12.0, 3.2], 0.6), plate("tail", "hair", [[2.6, 12.4], [1.0, 12.6], [-0.8, 10.6], [-1.4, 6.4], [-0.6, 1.6], [0.6, 3.4], [1.0, 7.2], [2.6, 9.8]], "x", 8, 2.6, 0.58)]
    return P


def beard(pal="hair"): return [{"name": "beard", "pal": pal, "rows": [[2.2, 2.6, 1.0, 8, 12.4], [3.8, 4.2, 1.2, 8, 12.1], [5.6, 4.5, 0.8, 8, 11.9]], "step": 1.2, "base": 0.55}, plate("stache", pal, [[8, 6.6], [10.2, 6.5], [11.2, 5.4], [9.6, 5.3], [8, 5.7]], "z", 13.1, 1.0, 0.75, True)]


def cap(pal): return [{"name": "cap", "pal": pal, "blob": [7.6, 12.6, 7.6], "r": [5.6, 1.9, 5.7], "step": 0.9, "power": 2.8, "base": 0.6}, box("peak", pal, [4.6, 11.0, 11.6, 11.4, 11.8, 14.6], 0.45), box("band", pal, [3.3, 10.8, 3.2, 12.7, 11.8, 12.7], 0.38)]
def kettle(): return [box("lining", "steel", [3.7, 11.0, 3.7, 12.3, 12.4, 12.3], 0.5), {"name": "dome", "pal": "steel", "blob": [8, 12.2, 8], "r": [5.0, 2.7, 5.0], "step": 0.7, "power": 2.5, "base": 0.42, "light": 0.3}, box("brim", "steel", [2.5, 10.4, 2.3, 13.5, 11.1, 14.0], 0.42), box("band", "teal", [2.9, 11.1, 2.9, 13.1, 12.0, 13.1], 0.5), box("strap", "leather", [11.8, 4.2, 7.6, 12.5, 10.4, 8.8], 0.5, True), box("chin", "leather", [4.0, 3.5, 7.6, 12.0, 4.3, 8.8], 0.4)]
def scarf(): return [{"name": "cloth", "pal": "trim", "blob": [8, 11.7, 7.4], "r": [5.1, 1.9, 4.9], "step": 0.9, "power": 3.2, "base": 0.62}, box("back", "trim", [3.3, 6.0, 2.7, 12.7, 11.8, 4.6], 0.5), box("side", "trim", [11.8, 7.4, 4.0, 12.9, 11.8, 9.0], 0.55, True), plate("knot", "trim", [[8, 6.8], [10.4, 7.6], [11.4, 5.0], [9.4, 3.4], [8, 5.6]], "z", 2.4, 1.0, 0.65, True)]
def broad_hat(): return [{"name": "crown", "pal": "main", "blob": [7.8, 13.2, 7.8], "r": [4.9, 2.8, 4.9], "step": 0.9, "power": 2.6, "base": 0.58}, box("brim", "main", [1.2, 10.9, 1.2, 14.8, 11.7, 14.8], 0.48), box("band", "gold", [3.0, 11.7, 3.0, 12.9, 12.7, 12.9], 0.55),
                          plate("feather", "trim", [[11.4, 12.4], [12.2, 14.6], [11.2, 17.4], [8.2, 19.2], [4.6, 18.6], [7.0, 17.2], [9.2, 15.4], [10.0, 12.6]], "x", 13.0, 0.8, 0.7)]
def band_(): return [box("band", "trim", [3.2, 9.7, 3.0, 12.8, 10.7, 12.9], 0.6), plate("ends", "trim", [[8.4, 10.4], [9.6, 10.6], [11.4, 7.0], [10.2, 6.4]], "z", 2.6, 0.8, 0.5)]
def hood(): return [box("top", "main", [3.0, 11.8, 2.8, 13.0, 13.2, 13.2], 0.62), box("back", "main", [3.0, 3.4, 2.4, 13.0, 12.2, 4.2], 0.45), box("side", "main", [12.0, 3.4, 3.6, 13.2, 12.4, 13.0], 0.52, True), plate("edge", "main", [[3.6, 12.6], [12.4, 12.6], [12.4, 9.6], [11, 10.8], [8, 11.5], [5, 10.8], [3.6, 9.6]], "z", 12.9, 1.0, 0.7), plate("tip", "main", [[4.6, 13.0], [4.0, 14.4], [1.6, 13.4], [0.6, 10.6], [2.8, 10.8]], "x", 8, 4.0, 0.5)]


def person(skin="fair", hair_="brown", main="blue", trim="cream", legs="slate", eyes=("#5b7f4a", "#30482b"), slim=False, scale=None, hand=None, parts=(), clothes="vest", scalp=True, **f):
    P = {"skin": SKIN[skin], "hair": HAIR[hair_], "main": CLOTH[main], "trim": CLOTH[trim], "ribbon": CLOTH[trim], "legs": CLOTH[legs], "leather": LEATHER, "black": BLACK, "steel": STEEL, "gold": GOLD, "mail": SHARED["iron"], "teal": ["#0c2c44", "#125a6c", "#1f8a94", "#4cbcb8", "#a5ecdc"], "cream": SHARED["linen"]}
    H = {**HEAD, "shapes": [*HEAD["shapes"], *([band("hair", 0, 1.6, -0.05), poly("hair", [[4, 0], [16, 0], [16, 6.6], [12, 6.6], [9, 4.6], [5.4, 3.8], [4, 2.4]], -0.05, 0.1, mirror=True)] if scalp else [])], "top": [full("hair" if scalp else "skin", 0)]}
    S = {"head": H, "body": {"shapes": [full("trim"), poly("skin", [[-1.7, 0], [1.7, 0], [0, 2.2]], 0.1)]}, "arm": {"shapes": [full("trim"), band("skin", 9.4, 12, 0.12), band("trim", 8.4, 9.4, -0.2)], "light": [fold([[1.2, 2], [0.4, 7]]), fold([[-3.6, 2], [-3.2, 7]])]},
         "leg": {"shapes": [full("legs"), band("leather", 7.6, 12, 0.0), band("leather", 7.6, 8.6, 0.22, 0.2)], "light": [fold([[-1, 1], [-0.2, 7]]), fold([[0.8, 0], [1.4, 3]])]}}
    lace = [line("trim", [[-0.9, y], [0.9, y + 0.9]], 0.5, 0.2) for y in (2.4, 4.0, 5.6)]; hang = [fold([[2.4, 8], [2.8, 12]], mirror=True), fold([[2.6, 1.5], [2.0, 6.5]], mirror=True)]; O = {}
    if clothes == "vest":
        O = {"body": {"shapes": [poly("main", [[-12, 0], [-1.9, 0], [-0.5, 3.4], [-0.5, 11], [-1.3, 12], [-12, 12]], 0.08, mirror=True), line("main", [[-2.0, 0], [-0.6, 3.4], [-0.6, 11]], 0.6, 0.32, mirror=True), band("leather", 7.8, 9.2, 0.08, 0.25), poly("gold", [[-0.8, 7.6], [0.8, 7.6], [0.8, 9.4], [-0.8, 9.4]], 0.2), poly("leather", [[2.0, 8.8], [3.8, 8.8], [3.9, 11.2], [1.9, 11.2]], 0.2, 0.3)], "light": hang}}
    elif clothes == "tunic":
        O = {"body": {"shapes": [full("main", 0.06), poly(None, [[-2.0, -1], [2.0, -1], [0, 3.2]]), line("trim", [[-2.3, -0.4], [0, 3.6], [2.3, -0.4]], 0.7, 0.2, 0.2), band("leather", 7.2, 8.4, 0.08, 0.25), poly("gold", [[-0.7, 7.0], [0.7, 7.0], [0.7, 8.6], [-0.7, 8.6]], 0.2)], "light": hang},
             "leg": {"shapes": [band("main", 0, 4.6, 0.02), band("trim", 3.8, 4.6, 0.0, 0.2)], "light": [fold([[-0.6, 1], [-0.2, 4]])]}, "arm": {"shapes": [band("main", 0, 4.4, 0.1), band("trim", 3.6, 4.4, 0.05, 0.2)], "top": [full("main", 0.2)]}}; S["arm"]["shapes"][2] = band("trim", 8.6, 9.4, -0.2)
    elif clothes in ("dress", "gown"):
        front = [poly("trim", [[0.3, 0], [4, 0], [4, 9.6], [0.3, 9.6]], 0.18), line("trim", [[0.3, 9.4], [4, 9.4]], 0.6, -0.15)] if clothes == "dress" else [line("trim", [[2, 0], [2, 12]], 1.0, 0.1, 0.2)]
        O = {"body": {"shapes": [full("main", 0.06), poly(None, [[-2.8, -1], [2.8, -1], [2.2, 1.5], [-2.2, 1.5]]), line("trim", [[-3.0, -0.4], [-2.3, 1.8], [2.3, 1.8], [3.0, -0.4]], 0.7, 0.15, 0.2), poly("leather", [[-2.4, 2.4], [2.4, 2.4], [2.9, 7.4], [-2.9, 7.4]], 0.06, 0.25), *lace, band("trim", 7.4, 8.6, 0.0, 0.25), *([poly("trim", [[-2.9, 8.6], [2.9, 8.6], [2.9, 12], [-2.9, 12]], 0.18)] if clothes == "dress" else [])], "light": hang},
             "arm": {"shapes": [band("main", 0, 4.6, 0.14), band("trim", 4.0, 4.8, 0.0, 0.25)], "top": [full("main", 0.25)], "light": [fold([[0.6, 0.6], [0.2, 4]]), fold([[-1.2, 0.6], [-1.0, 4]])]},
             "leg": {"shapes": [band("main", 0, 11.2, 0.0), band("trim", 10.3, 11.2, 0.0, 0.2), *front], "light": [fold([[-1.2, 1], [-0.8, 10]]), fold([[1.4, 3], [1.7, 9]], 0.1), fold([[-4.4, 1], [-4, 10]]), fold([[6.6, 1], [6.8, 10]])]}}
        S["body"]["shapes"][1] = poly("skin", [[-2.8, 0], [2.8, 0], [2.2, 1.4], [-2.2, 1.4]], 0.12); S["leg"]["shapes"] = [full("main", -0.2), band("leather", 9, 12)]
    elif clothes == "guard":
        S["arm"]["shapes"] = [full("mail"), band("leather", 8.6, 12, 0.1), band("leather", 8.6, 9.6, 0.3, 0.2)]; S["body"]["shapes"] = [full("mail")]; S["leg"]["shapes"] = [full("legs"), band("black", 7.6, 12), band("black", 7.6, 8.6, 0.2, 0.2)]
        O = {"body": {"shapes": [full("mail", 0.0), poly("teal", [[-3.2, 0], [3.2, 0], [3.2, 12], [-3.2, 12]], 0.08), poly("teal", [[8.8, 0], [12, 0], [12, 12], [8.8, 12]], 0.04, mirror=True), poly("cream", [[-1.4, 2.6], [1.4, 2.6], [1.4, 4.8], [0, 6.4], [-1.4, 4.8]], 0.1, 0.25), band("leather", 7.8, 9.2, 0.05, 0.25), poly("steel", [[-0.8, 7.6], [0.8, 7.6], [0.8, 9.4], [-0.8, 9.4]], 0.2)], "light": hang},
             "arm": {"shapes": [band("steel", 0, 3.4, 0.0), band("steel", 2.8, 3.6, -0.25)], "top": [full("steel", 0.1)]}, "leg": {"shapes": [poly("teal", [[-1.4, 0], [3, 0], [3, 5.2], [-1.4, 4.8]], 0.02), poly("teal", [[5, 0], [9, 0], [9, 5.2], [6, 5.2]], 0.0)]}}
    elif clothes == "coat":
        O = {"body": {"shapes": [full("main", 0.04), poly("trim", [[-1.4, 0], [1.4, 0], [1.8, 12], [-1.8, 12]], 0.05), line("gold", [[-1.6, 0], [-1.9, 12]], 0.7, 0.15, 0.25, mirror=True), poly("main", [[-4.6, 0], [-1.8, 0], [-2.2, 3.6], [-4.0, 1.8]], 0.32, 0.25, mirror=True), band("leather", 7.0, 8.4, 0.1, 0.25), poly("gold", [[-0.9, 6.8], [0.9, 6.8], [0.9, 8.6], [-0.9, 8.6]], 0.2), line("leather", [[-3.6, 0], [3.8, 7]], 1.0, 0.18, 0.25), poly("leather", [[2.2, 8.4], [4.4, 8.4], [4.5, 11.4], [2.0, 11.4]], 0.2, 0.3)], "light": hang},
             "arm": {"shapes": [band("main", 0, 9.6, 0.05), band("gold", 7.6, 8.3, 0.0, 0.2), band("main", 8.3, 9.6, 0.24)], "top": [full("main", 0.2)], "light": [fold([[1, 2], [0.2, 7]]), fold([[-3.6, 2], [-3.2, 7]])]},
             "leg": {"shapes": [poly("main", [[-2.0, 0], [0.4, 0], [-0.4, 8.4], [-2, 8.4]], 0.04), poly("main", [[-14, 0], [-2, 0], [-2, 8.4], [-14, 8.4]], 0.0, 0), poly(None, [[0.2, 0], [4.2, 0], [4.2, 12], [-0.6, 12]]), line("gold", [[0.2, 0], [-0.6, 8.4]], 0.7, 0.1, 0.2), line("gold", [[-14, 8.1], [-0.6, 8.1]], 0.7, 0.0, 0.2)]}}
    elif clothes == "gear":
        S["leg"]["shapes"] += [line("leather", [[-9, 3.4], [9, 3.4]], 1.0, 0.1, 0.2)]
        O = {"body": {"shapes": [poly("leather", [[-12, 0.4], [12, 0.4], [12, 9], [-12, 9]], 0.06), poly(None, [[-1.8, -1], [1.8, -1], [0, 2.4]]), line("leather", [[-1.9, 0.2], [0, 2.9], [1.9, 0.2]], 0.6, 0.35), line("leather", [[-6, 4.6], [6, 4.6]], 0.5, -0.25), line("main", [[-4.6, 0], [4.8, 7.6]], 1.3, 0.14, 0.25), poly("steel", [[-1.2, 2.2], [0.4, 2.2], [0.4, 3.8], [-1.2, 3.8]], 0.2, 0.25), band("black", 7.8, 9.2, 0.15, 0.25), poly("gold", [[-0.8, 7.6], [0.8, 7.6], [0.8, 9.4], [-0.8, 9.4]], 0.2), poly("leather", [[-3.9, 8.8], [-1.9, 8.8], [-1.8, 11.4], [-4.0, 11.4]], 0.24, 0.3)], "light": hang},
             "arm": {"shapes": [band("steel", 0, 2.6, 0.04), band("leather", 2.6, 4.2, 0.1, 0.2), band("leather", 8.0, 11, 0.06), band("leather", 8.0, 8.8, 0.3, 0.2)], "top": [full("steel", 0.15)]},
             "leg": {"shapes": [poly("main", [[-6, 0], [0.4, 0], [-0.6, 4.4], [-6, 5.6]], 0.06), band("leather", 7, 12, 0.04), band("leather", 7, 8, 0.28, 0.2), poly("steel", [[-1.3, 5.8], [1.3, 5.8], [1.0, 8.2], [-1.0, 8.2]], 0.1, 0.3)]}}
    L = {"palettes": P, "skin": S, "face": face(f.pop("eyes_", "open"), **f), "colours": tints(skin, *eyes, HAIR[hair_][1]), "outfit": O, "head": {"parts": [*parts]}}
    if slim: L["model"] = "slim"
    if scale: L["scale"] = scale
    if hand: L["hand"] = hand
    return L


BLUE, GREEN, BROWN, GREY, VIOLET = ("#4a86c8", "#24467c"), ("#5fa052", "#2f5a34"), ("#8f5a34", "#4c2b20"), ("#7a8aa0", "#414d63"), ("#8a62c0", "#48307a")
def worn(armour, look):
    """The person in a whole armour set of tools/gen_armor.py, 3D helmet included, instead of loose clothes and hair."""
    return {**{k: v for k, v in look.items() if k not in ("outfit", "head")}, "armour": armour}


FOLK = {
    "townsman_1": lambda: person("fair", "brown", "blue", "cream", "brown", GREEN, parts=[*hair("short", "messy")], mouth="smile"),
    "townsman_2": lambda: person("tan", "black", "mustard", "slate", "slate", BROWN, parts=[*hair("short", None), *cap("legs")], clothes="vest"),
    "townsman_3": lambda: person("ruddy", "grey", "green", "cream", "slate", GREY, parts=[*hair("short", "swept"), *beard()], clothes="tunic", brows="bushy", mouth="none"),
    "townsman_4": lambda: person("brown", "black", "red", "cream", "brown", BROWN, parts=[*hair("short", "bowl"), *beard()], clothes="tunic", mouth="none"),
    "townswoman_1": lambda: person("fair", "ginger", "green", "cream", "slate", GREEN, True, parts=hair("long", "parted"), clothes="dress", eyes_="round", blush=True, lashes=True, mouth="smile"),
    "townswoman_2": lambda: person("brown", "black", "rose", "cream", "slate", BROWN, True, parts=hair("bun", "swept"), clothes="dress", eyes_="round", lashes=True, mouth="smile"),
    "townswoman_3": lambda: person("tan", "brown", "blue", "mustard", "slate", BLUE, True, parts=[*scarf(), plate("fringe", "hair", FRINGE["parted"], "z", 12.2, 0.8, 0.7)], clothes="gown", eyes_="round", lashes=True),
    "townswoman_4": lambda: person("fair", "blond", "purple", "cream", "slate", VIOLET, True, parts=hair("bob", "bowl"), clothes="gown", eyes_="round", blush=True, lashes=True),
    "town_guard_1": lambda: person("fair", "blond", "teal", "slate", "slate", BLUE, parts=kettle(), clothes="guard", hand="guard_spear", eyes_="stern", brows="stern"),
    "town_guard_2": lambda: person("brown", "black", "teal", "slate", "slate", BROWN, parts=[*kettle(), *beard()], clothes="guard", hand="guard_spear", eyes_="stern", brows="stern", mouth="none"),
    "town_guard_3": lambda: person("tan", "ginger", "teal", "slate", "slate", GREEN, True, parts=[*kettle(), box("back", "hair", [3.6, 2.0, 3.0, 12.4, 10.4, 4.4], 0.5, fur=0.13)], clothes="guard", hand="guard_spear", eyes_="stern", lashes=True),
    **{f"secondil_guard_{i}": lambda a=a, k=k: worn("secondil_guard", person(*a, "cream", "slate", "slate", clothes="tunic", hand="guard_spear", eyes_="stern", brows="stern", **k)) for i, (a, k) in enumerate(((("fair", "brown"), dict(eyes=BROWN)), (("tan", "black"), dict(eyes=GREY)), (("brown", "black"), dict(eyes=BROWN, scar=True))), 1)},
    "merchant_1": lambda: person("tan", "black", "purple", "cream", "slate", BROWN, parts=[*hair("short", None), *broad_hat(), *beard()], clothes="coat", mouth="none", hand="merchant_purse"),
    "merchant_2": lambda: person("fair", "plum", "red", "mustard", "brown", VIOLET, True, parts=[*hair("bun", "swept")], clothes="coat", eyes_="round", lashes=True, mouth="smile", hand="merchant_purse"),
    "adventurer_1": lambda: person("fair", "blond", "red", "cream", "slate", BLUE, parts=[*hair("short", "messy"), *band_()], clothes="gear", hand="minecraft:iron_sword", mouth="smile"),
    "adventurer_2": lambda: person("tan", "plum", "blue", "slate", "slate", VIOLET, True, parts=[*hair("tail", "parted")], clothes="gear", hand="minecraft:bow", eyes_="round", lashes=True),
    "adventurer_3": lambda: person("brown", "grey", "green", "brown", "slate", GREEN, parts=[*hood()], clothes="gear", hand="minecraft:iron_axe", eyes_="stern", scar=True),
    "child_1": lambda: person("fair", "ginger", "blue", "cream", "brown", GREEN, True, 0.62, parts=[*hair("short", "messy"), plate("cowlick", "hair", [[7, 12.6], [9, 12.6], [9.6, 14.4], [8.4, 13.8], [7.6, 15.0]], "z", 8, 1.2, 0.7)], clothes="tunic", eyes_="round", freckles=True, blush=True, mouth="open"),
    "child_2": lambda: person("brown", "black", "mustard", "cream", "slate", BROWN, True, 0.6, parts=[*hair("tail", "bowl")], clothes="dress", eyes_="round", blush=True, mouth="open"),
}
# ---------------------------------------------------------------------------- the other quest givers
AUBURN, LILAC, WILD = ["#3a1518", "#66281f", "#96442b", "#bf683a", "#e39a5c"], ["#4a3270", "#7450a4", "#a47fd4", "#cbabee", "#ecdcff"], ["#4a4d5c", "#777b8c", "#a8acba", "#d2d5dd", "#f3f4f7"]


def tail_(x, y0, y1, pal="hair", tie="ribbon"):                 # a braid hanging in front of the shoulder (and its mirror image)
    n = 3; h = (y0 - y1) / n
    return [{"name": f"braid{i}", "pal": pal, "blob": [x, y0 - h * (i + 0.5), 11.9], "r": [1.3 - 0.14 * i, h * 0.52, 1.25 - 0.1 * i], "step": 0.8, "power": 2.6, "base": 0.6} for i in range(n)] + [box("braidtie", tie, [x - 0.9, y1 - 0.5, 11.0, x + 0.9, y1 + 0.4, 12.8], 0.6)]


def under(cut): return [[x, min(y, 10.9)] for x, y in FRINGE[cut]]      # a fringe that ends below a hat


def both(parts): return [{**p, "mirror": True} for p in parts]


def alchemist():
    l = person("fair", "black", "purple", "cream", "slate", ("#e0a030", "#8a5320"), True, parts=[*hair("bob", "parted", top=False), plate("fringe", "hair", under("messy"), "z", 12.5, 1.0, 0.72),
        box("brim", "main", [0.6, 10.9, 0.6, 15.4, 11.7, 15.4], 0.45), box("band", "gold", [3.0, 11.7, 3.0, 13.0, 12.7, 13.0], 0.55), box("cone1", "main", [3.3, 12.7, 3.3, 12.7, 14.4, 12.7], 0.56), box("cone2", "main", [4.4, 14.4, 3.7, 11.6, 16.2, 11.0], 0.6), box("cone3", "main", [5.5, 16.2, 3.2, 10.5, 17.9, 8.6], 0.62), box("tip", "main", [6.6, 17.4, 1.2, 9.4, 19.2, 5.4], 0.66), box("tip2", "main", [7.2, 16.6, -0.4, 8.8, 18.2, 2.0], 0.55),
        box("gt", "gold", [8.7, 8.7, 12.5, 11.1, 9.1, 13.1], 0.7, True), box("gb", "gold", [8.7, 6.4, 12.5, 11.1, 6.8, 13.1], 0.5, True), box("gi", "gold", [8.7, 6.8, 12.5, 9.1, 8.7, 13.1], 0.6, True), box("go", "gold", [10.7, 6.8, 12.5, 11.1, 8.7, 13.1], 0.6, True), box("gm", "gold", [7.3, 7.8, 12.6, 8.7, 8.2, 13.0], 0.6)],
        clothes="gown", eyes_="round", lashes=True, mouth="smile", hand="alchemist_flask")
    l["palettes"].update(aqua=SHARED["aqua"], ruby=SHARED["ruby"], emerald=SHARED["emerald"]); B = l["outfit"]["body"]["shapes"]        # a belt of little bottles
    B += [band("leather", 7.4, 8.8, 0.1, 0.25)] + [poly(c, [[x - 0.5, 8.4], [x + 0.5, 8.4], [x + 0.5, 10.9], [x - 0.5, 10.9]], 0.25, 0.3) for x, c in ((-3.0, "aqua"), (-1.0, "ruby"), (1.0, "emerald"), (3.0, "gold"))] + [line("cream", [[x - 0.4, 8.2], [x + 0.4, 8.2]], 0.6, 0.2) for x in (-3.0, -1.0, 1.0, 3.0)]
    l["outfit"]["leg"]["shapes"].append(line("gold", [[-9, 9.4], [9, 9.4]], 0.6, 0.0, 0.2)); return l


def farmer():
    l = person("tan", "brown", "red", "red", "blue", ("#6a9a4a", "#3a5a2c"), parts=[*hair("short", None), plate("fringe", "hair", [[3.6, 11.4], [12.4, 11.4], [12.4, 9.6], [11.6, 10.6], [9.6, 10.2], [8, 10.8], [6.4, 10.2], [4.4, 10.6], [3.6, 9.6]], "z", 12.4, 0.8, 0.6), box("burns", "hair", [11.7, 4.8, 7.6, 12.6, 8.4, 9.8], 0.5, True),
        {"name": "crown", "pal": "straw", "blob": [8, 12.6, 8], "r": [4.9, 2.8, 4.9], "step": 0.8, "power": 2.7, "base": 0.6, "fur": 0.12}, box("brim", "straw", [0.6, 10.9, 0.6, 15.4, 11.6, 15.4], 0.52, fur=0.12), box("band", "trim", [2.9, 11.6, 2.9, 13.1, 12.6, 13.1], 0.5)],
        clothes="vest", brows="worried", mouth="open", hand="farmer_fork")
    l["palettes"].update(hair=AUBURN, straw=["#6e4420", "#a87530", "#d8a848", "#f0cc70", "#fdeaa6"], denim=CLOTH["blue"]); l["colours"]["b"] = AUBURN[1]
    grid = [line("red2", [[x, 0], [x, 12]], 0.5, 0.0) for x in (-5, -2.5, 0, 2.5, 5, 7.5, 10)] + [line("red2", [[-12, y], [12, y]], 0.5, 0.0) for y in (2, 4.5, 7)]; l["palettes"]["red2"] = ["#2c0c1a", "#50161f", "#7a2a2a", "#9a3f34", "#b85a46"]
    l["skin"]["body"]["shapes"] = [full("main"), *grid, poly("skin", [[-1.6, 0], [1.6, 0], [0, 2]], 0.1)]; l["skin"]["arm"]["shapes"] = [full("main"), *grid, band("skin", 7.6, 12, 0.12), band("main", 6.6, 7.8, 0.25, 0.25)]
    l["skin"]["leg"]["shapes"] = [full("denim"), line("denim", [[2, 0], [2, 9]], 0.5, 0.25), band("leather", 8.6, 12), band("leather", 8.6, 9.5, 0.22, 0.2)]
    l["outfit"] = {"body": {"shapes": [poly("denim", [[-3.1, 2.8], [3.1, 2.8], [3.5, 7], [12, 7.4], [12, 12], [-12, 12], [-12, 7.4], [-3.5, 7]], 0.05), line("denim", [[2.7, 3.4], [3.5, -0.5]], 1.1, 0.12, 0.25, mirror=True), line("denim", [[8.6, -0.5], [12, 7.4]], 1.1, 0.05, 0.25, mirror=True), poly("gold", [[2.2, 3.1], [3.2, 3.1], [3.2, 4.1], [2.2, 4.1]], 0.3, 0.2, mirror=True),
                                      poly("denim", [[-1.7, 4.2], [1.7, 4.2], [1.7, 6.8], [-1.7, 6.8]], 0.24, 0.3), line("denim", [[-3.4, 7.8], [3.4, 7.8]], 0.4, -0.25), poly("straw", [[-1.2, 3.2], [-0.4, 3.0], [-0.2, 4.4], [-1.0, 4.4]], 0.2, 0)]},
                   "leg": {"shapes": [band("denim", 0, 8.4, 0.03), line("denim", [[-8, 7.9], [10, 7.9]], 0.6, 0.28), poly("mustard", [[-1.4, 4.0], [0.8, 4.0], [0.8, 6.2], [-1.4, 6.2]], 0.0, 0.3)], "light": [fold([[1, 1], [0.8, 7]])]}}
    l["palettes"]["mustard"] = CLOTH["mustard"]; return l


def daughter():
    l = person("fair", "ginger", "red", "cream", "slate", ("#6a9a4a", "#3a5a2c"), True, 0.62, parts=[*hair("short", "bowl"), *both(tail_(13.0, 7.0, -0.4)), plate("bow", "ribbon", [[8.2, 13.4], [11.4, 15.6], [11.8, 12.6]], "z", 11.6, 1.2, 0.6, True), box("knot", "ribbon", [7.2, 12.7, 10.8, 8.8, 14.4, 12.6], 0.7)],
               clothes="dress", eyes_="round", freckles=True, blush=True, mouth="smile", hand="cloth_cow")
    l["palettes"].update(hair=AUBURN, ribbon=CLOTH["red"]); l["colours"]["b"] = AUBURN[1]; return l


def marrow():
    l = person("fair", "ginger", "purple", "cream", "slate", ("#5a9a3a", "#2f5a26"), True, parts=[*hair("bun", "swept"), box("curl", "hair", [11.9, 4.4, 9.4, 12.8, 9.6, 11.4], 0.6, True, fur=0.13)], clothes="dress", eyes_="round", freckles=True, blush=True, mouth="open", hand="inn_keys")
    B = l["outfit"]["body"]["shapes"]; i = next(i for i, q in enumerate(B) if q.get("pal") == "leather"); del B[i:i + 4]                                                  # the apron goes up to the chest
    B.insert(i, poly("trim", [[-2.6, 1.8], [2.6, 1.8], [3.0, 7.6], [-3.0, 7.6]], 0.2, 0.25)); B.insert(i + 1, line("trim", [[2.5, 2.2], [3.4, -0.5]], 1.0, 0.1, 0.2, mirror=True)); B.insert(i + 2, line("trim", [[8.4, -0.5], [12, 7.6]], 1.0, 0.0, 0.2, mirror=True))
    B.append(poly("trim", [[0.6, 9.2], [2.4, 9.2], [2.4, 11.2], [0.6, 11.2]], -0.05, 0.25)); return l


def lysa():
    l = person("fair", "plum", "green", "cream", "slate", ("#8a5ac8", "#4c2f86"), True, parts=[*hair("tail", "parted")[:-2], box("backlow", "hair", [3.6, 4.0, 3.0, 12.4, 7.4, 4.6], 0.5, fur=0.13), *tail_(12.7, 6.4, -2.6, tie="main"), plate("leaf", "leaf", [[3.2, 11.0], [3.6, 13.0], [5.4, 14.2], [6.6, 13.6], [6.4, 11.8], [5.0, 10.8]], "z", 13.0, 0.8, 0.65), box("flower", "rose", [5.6, 10.8, 12.8, 7.2, 12.2, 13.7], 0.75)],
               clothes="dress", eyes_="round", blush=True, lashes=True, mouth="smile", hand="flower_basket")
    l["palettes"].update(hair=LILAC, leaf=SHARED["emerald"], rose=CLOTH["rose"], blouse=CLOTH["cream"]); l["colours"]["b"] = LILAC[1]
    for k in ("arm",): l["outfit"][k]["shapes"][0]["pal"] = "blouse"; l["outfit"][k]["top"] = [full("blouse", 0.2)]
    B, L = l["outfit"]["body"]["shapes"], l["outfit"]["leg"]["shapes"]; B[0]["pal"] = "blouse"; B[-1].update(pal="main", level=0.16); B[-2]["pal"] = "leather"                       # cream blouse and skirt, green apron
    L[0]["pal"] = "blouse"; L[1]["pal"] = "main"; L[2].update(pal="main", level=0.1); L[3].update(pal="main"); l["skin"]["leg"]["shapes"][0]["pal"] = "blouse"; i = next(i for i, q in enumerate(B) if q.get("pal") == "leather"); B[i].update(pal="main", level=0.12); return l


def halvor():
    l = person("fair", "blond", "teal", "slate", "slate", ("#4a8ac0", "#27507e"), parts=[plate("fringe", "hair", [[4.2, 11.2], [11.8, 11.2], [11.8, 9.6], [10.6, 10.2], [9.4, 9.5], [8.2, 10.6], [6.8, 9.7], [5.6, 10.4], [4.2, 9.5]], "z", 12.4, 0.8, 0.72), {"name": "top", "pal": "mail", "blob": [8, 11.8, 7.9], "r": [4.9, 1.7, 5.1], "step": 0.7, "power": 3.4, "base": 0.6}, box("back", "mail", [3.2, 2.4, 2.8, 12.8, 12.4, 4.3], 0.46), box("side", "mail", [11.9, 2.4, 3.8, 12.9, 12.4, 12.7], 0.52, True), plate("edge", "mail", [[3.4, 12.6], [12.6, 12.6], [12.6, 10.4], [11.0, 11.4], [5.0, 11.4], [3.4, 10.4]], "z", 13.0, 0.8, 0.66), plate("neck", "mail", [[3.2, 4.4], [8, 4.0], [12.8, 4.4], [13.2, 2.2], [11.0, 1.0], [8, 0.4], [5.0, 1.0], [2.8, 2.2]], "z", 12.4, 1.2, 0.5)],
               clothes="guard", eyes_="tired", mouth="calm", hand="watch_lantern")
    dots = [line("mail", [[x, y], [x + 0.5, y]], 0.5, -0.3) for y in range(0, 12, 2) for x in range(-12, 12, 2)]; O = l["outfit"]                          # rings, and a cloak over the shoulders
    l["skin"]["arm"]["shapes"][1:1] = dots; l["head"]["decals"] = [{"on": ["top", "back", "side", "neck"], "from": v, "line": [[x, y], [x + 0.3, y]], "w": 0.5, "pal": "mail", "level": -0.25} for v in ("front", "sides") for y in (3, 5, 7, 9, 11, 12.4) for x in range(3, 14, 2)]
    O["body"]["shapes"] += [poly("teal", [[3.0, 0], [12, 0], [12, 12], [4.2, 12], [4.0, 4]], -0.08, 0.25, mirror=True), band("teal", 0, 1.6, 0.05, 0.25), poly("gold", [[-0.9, 0.4], [0.9, 0.4], [0.9, 2.2], [-0.9, 2.2]], 0.2, 0.25)]; O["body"]["light"] = [fold([[6.6, 2], [7.0, 12]], mirror=True), fold([[10, 2], [10.4, 12]], mirror=True)]
    O["arm"] = {"shapes": [poly("teal", [[-9, 0], [1.6, 0], [0.4, 6.8], [-3, 7.8], [-9, 7.8]], 0.0), poly("teal", [[1.6, 0], [9, 0], [9, 7.8], [6, 7.8], [3, 4.2]], 0.0, 0), line("teal", [[0.4, 6.6], [-3, 7.6]], 0.6, 0.2)], "top": [full("teal", 0.15)], "light": [fold([[-0.4, 1], [-1.2, 7]]), fold([[-4.4, 1], [-4.2, 7]])]}
    O["leg"]["shapes"].append(poly("teal", [[-10, 0], [-2.6, 0], [-3.0, 8.6], [-10, 9.2]], -0.1, 0.2)); O["leg"]["light"] = [fold([[-5, 1], [-5.2, 9]]), fold([[-8, 1], [-8.4, 9]])]; return l


def borric():
    l = person("ruddy", "grey", "slate", "cream", "brown", ("#6a6a8a", "#3c3c55"), parts=[*hair("short", None), {"name": "puff", "pal": "hair", "blob": [12.7, 8.4, 6.6], "r": [1.8, 3.4, 3.4], "step": 1.0, "power": 2.3, "mirror": True, "base": 0.6, "fur": 0.13}, {"name": "wild", "pal": "hair", "blob": [8, 12.6, 7.4], "r": [5.2, 1.9, 5.2], "step": 0.9, "power": 2.4, "base": 0.62, "fur": 0.13},
        plate("tuft", "hair", [[4.4, 12.8], [3.4, 15.4], [5.8, 14.2], [7.0, 16.2], [8.4, 14.2], [10.8, 15.8], [10.8, 12.8]], "z", 8.4, 2.0, 0.66), plate("lock", "hair", [[3.8, 13.0], [12.2, 13.0], [11.6, 10.0], [10.2, 11.4], [8.6, 9.8], [7.0, 11.4], [5.2, 10.2]], "z", 12.5, 1.0, 0.7), plate("stache", "hair", [[8, 6.4], [10.4, 6.5], [13.2, 5.6], [13.8, 3.8], [12.2, 3.6], [10.4, 4.6], [8, 4.9]], "z", 13.0, 1.4, 0.75, True),
        {"name": "nose", "pal": "nose", "blob": [8, 7.0, 12.8], "r": [1.3, 1.0, 1.2], "step": 0.6, "power": 2.4, "base": 0.65}, plate("brow", "hair", [[8.8, 9.0], [9.4, 10.2], [11.6, 10.4], [12.6, 9.2], [11, 9.2]], "z", 12.5, 1.0, 0.75, True)],
        clothes="coat", eyes_="closed", brows="none", mouth="smile", blush=True, hand="ale_tankard")
    l["palettes"].update(hair=WILD, nose=["#5c1a26", "#96303a", "#cf4c4c", "#ee7a68", "#ffb09a"], main=["#2a2830", "#45414a", "#69626a", "#8d8486", "#b5aba8"], gold=SHARED["leather"], patch=CLOTH["brown"], patch2=CLOTH["mustard"])
    l["outfit"]["body"]["shapes"] += [poly("patch", [[-4.2, 8.8], [-2.2, 8.8], [-2.2, 11.0], [-4.2, 11.0]], 0.1, 0.3), line("cream", [[-4.0, 9.2], [-2.4, 10.6]], 0.4, 0.1), poly("patch2", [[7.0, 3.0], [9.6, 3.0], [9.6, 5.6], [7.0, 5.6]], -0.05, 0.3)]
    l["outfit"]["arm"]["shapes"].append(poly("patch2", [[-5, 4.0], [-2.6, 4.0], [-2.6, 6.2], [-5, 6.2]], 0.0, 0.3)); return l


def bartender():
    slick = [box("crown", "hair", [3.6, 11.0, 3.4, 12.4, 12.9, 12.7], 0.6), box("quiff", "hair", [4.4, 11.6, 11.4, 12.6, 13.9, 13.4], 0.72), box("quiff2", "hair", [4.4, 12.6, 6.4, 12.4, 13.5, 11.6], 0.62), box("back", "hair", [3.4, 6.8, 3.0, 12.6, 12.2, 4.5], 0.5), box("side", "hair", [11.8, 7.8, 4.0, 12.6, 11.6, 9.4], 0.52, True)]
    l = person("tan", "black", "slate", "cream", "slate", ("#7a4c30", "#432719"), parts=[*slick, plate("stache", "hair", [[8, 6.3], [9.6, 6.4], [11.4, 5.6], [12.2, 6.6], [12.0, 5.2], [10.6, 4.9], [8, 5.6]], "z", 12.5, 0.8, 0.6, True), {"name": "bow", "pal": "bow", "plate": [[8, 3.2], [8.6, 3.4], [11.0, 4.4], [11.0, 1.4], [8.6, 2.4], [8, 2.6]], "axis": "z", "at": 12.2, "d": 1.4, "cell": 0.5, "mirror": True, "base": 0.65}],
               clothes="vest", mouth="smile", hand="tavern_bottle")
    l["palettes"].update(trim=WHITE, main=SHARED["blacksteel"], bow=CLOTH["red"], cloth=CLOTH["brown"]); O = l["outfit"]; l["skin"]["body"]["shapes"] = [full("trim")]
    l["head"]["decals"] = [{"on": ["quiff", "quiff2", "crown"], "from": "top", "line": [[x, 4], [x, 13]], "w": 0.5, "pal": "hair", "level": 0.35} for x in (6.2, 9.6)]
    l["skin"]["arm"]["shapes"] = [full("trim"), band("skin", 7.4, 12, 0.12), band("trim", 6.4, 7.6, -0.18), band("main", 3.6, 4.4, 0.1)]
    O["body"]["shapes"] = [poly("main", [[-12, 0], [-2.4, 0], [-0.5, 5.0], [-0.5, 10], [-1.5, 11.4], [-12, 9.8]], 0.12, mirror=True), line("main", [[-2.5, 0], [-0.6, 5.0]], 0.7, 0.38, mirror=True), line("gold", [[-0.9, 6], [-0.4, 6]], 0.6, 0.3), line("gold", [[-0.9, 8], [-0.4, 8]], 0.6, 0.3), line("gold", [[-3.6, 6.4], [-0.9, 7.6]], 0.4, 0.2), band("cloth", 9.6, 12, 0.1, 0.25), poly("trim", [[2.2, 9.8], [4.0, 9.8], [4.2, 12], [2.4, 12]], 0.0, 0.25)]
    O["leg"] = {"shapes": [poly("cloth", [[-2.6, 0], [3, 0], [3, 8.4], [-2.6, 8.4]], 0.1), line("cloth", [[-2.6, 8.0], [3, 8.0]], 0.6, -0.2)], "light": [fold([[0.2, 1], [0.6, 8]])]}; return l


# ---------------------------------------------------------------------------- the gate guards of Thirdrema (after the anime)
RUST, SASH, PLATE, PALE = ["#4a1c1e", "#76332c", "#a0503f", "#bf6b52", "#d88f6e"], ["#241618", "#3c2624", "#573a33", "#705045", "#8d6b5b"], ["#4b525e", "#6d7681", "#8f999e", "#adb6b8", "#ccd3d2"], ["#7e8798", "#acb4c0", "#d2d8dd", "#ebeff0", "#ffffff"]


def thirdrema_guard(skin, hair_, eyes, stache=False, **f):
    """A tall pointed helmet with a pale ridge and a nose guard over a rust-brown cloth hood; grey plate with raised pale lines; round white shoulder plates; a brown sash; a
    long rust-red skirt with a yellow edge, open at the front. Shoulders and skirt are 3D and part of the head's model: a guard never turns its head without its body."""
    hem = lambda side, a, b: [{"on": ["skirt"], "from": side, "line": [[a, -15.3], [b, -15.3]], "w": 1.3, "pal": "yellow", "level": 0.1}]
    parts = [
        {"name": "helmet", "pal": "plate", "rows": [[12.2, 5.0, 5.1, 8, 8], [14.4, 4.2, 4.3, 8, 7.9], [16.2, 3.1, 3.2, 8, 7.8], [17.7, 1.9, 1.9, 8, 7.7], [18.9, 0.8, 0.8, 8, 7.6]], "step": 1.35, "soft": 1, "base": 0.5, "light": 0.3}, box("crown", "plate", [3.0, 9.6, 2.9, 13.0, 12.4, 13.1], 0.5),
        plate("ridge", "pale", [[13.0, 10.4], [13.9, 10.4], [13.8, 12.6], [12.9, 14.8], [11.7, 16.8], [10.2, 18.6], [8.2, 19.5], [8.2, 18.4], [10.4, 16.2], [12.2, 13.0]], "x", 8, 1.5, 0.66),
        box("brow", "pale", [2.8, 9.4, 8.4, 13.2, 10.8, 13.5], 0.6), plate("nose", "pale", [[6.9, 10.6], [9.1, 10.6], [8.8, 7.6], [8, 6.8], [7.2, 7.6]], "z", 13.5, 0.9, 0.72),
        box("nape", "rust", [3.2, 2.6, 2.9, 12.8, 9.9, 4.5], 0.5), box("hood", "rust", [11.9, 2.8, 3.6, 13.0, 9.9, 12.4], 0.56, True), box("cheek", "rust", [11.2, 2.8, 11.6, 12.6, 6.6, 12.9], 0.5, True), box("throat", "rust", [4.0, 2.4, 11.0, 12.0, 3.9, 12.9], 0.4),
        {"name": "shoulder", "pal": "pale", "blob": [14.7, 2.1, 8], "r": [3.2, 2.7, 3.6], "step": 1.5, "power": 2.6, "mirror": True, "base": 0.6, "light": 0.3}, box("rim", "plate", [12.3, -1.3, 4.9, 17.1, -0.4, 11.1], 0.4, True), box("collar", "pale", [11.6, 2.4, 5.0, 12.7, 5.0, 11.0], 0.66, True),
        {"name": "sash", "pal": "sash", "rows": [[-7.8, 5.2, 3.3, 8, 8], [-4.6, 5.2, 3.3, 8, 8]], "step": 1.6, "base": 0.5}, box("buckle", "plate", [6.7, -7.1, 11.1, 9.3, -5.1, 11.8], 0.44),
        {"name": "skirt", "pal": "rust", "rows": [[-16, 6.0, 4.9, 8, 7.8], [-13, 5.6, 4.4, 8, 7.8], [-10, 5.2, 3.8, 8, 7.9], [-7.4, 4.8, 3.1, 8, 8]], "step": 2.9, "base": 0.62, "light": 0.08}]
    if stache: parts.append(plate("stache", "hair", [[8, 6.9], [10.0, 6.6], [11.0, 5.0], [10.2, 4.9], [9.2, 5.7], [8, 5.8]], "z", 12.9, 0.9, 0.62, True))
    decals = [{"on": ["skirt"], "from": "front", "poly": [[7.1, -7.0], [8.9, -7.0], [10.3, -17], [5.7, -17]], "pal": "black", "level": -0.05}, {"on": ["skirt"], "from": "front", "line": [[9.0, -7], [10.5, -17]], "w": 0.9, "pal": "yellow", "level": 0.15}, {"on": ["skirt"], "from": "front", "line": [[7.0, -7], [5.5, -17]], "w": 0.9, "pal": "yellow", "level": 0.15},
              {"on": ["skirt"], "from": "front", "line": [[10.8, -15.3], [15, -15.3]], "w": 1.3, "pal": "yellow", "level": 0.1}, {"on": ["skirt"], "from": "front", "line": [[1, -15.3], [5.2, -15.3]], "w": 1.3, "pal": "yellow", "level": 0.1}, *hem("back", 1, 15), {"on": ["skirt"], "from": "sides", "line": [[1, -15.3], [15, -15.3]], "w": 1.3, "pal": "yellow", "level": 0.1},
              {"on": ["skirt"], "from": "back", "line": [[5.4, -8], [4.6, -14]], "w": 0.7, "pal": "rust", "level": -0.22}, {"on": ["skirt"], "from": "back", "line": [[10.2, -9], [11.2, -14]], "w": 0.7, "pal": "rust", "level": -0.22}, {"on": ["skirt"], "from": "sides", "line": [[6.6, -9], [5.8, -14]], "w": 0.7, "pal": "rust", "level": -0.22},
              {"on": ["shoulder", "shoulder_m"], "from": "front", "line": [[12.0, -0.2], [18.6, -0.2]], "w": 0.6, "pal": "pale", "level": -0.4}, {"on": ["shoulder"], "from": "front", "poly": [[13.0, 2.6], [13.7, 2.6], [13.7, 3.3], [13.0, 3.3]], "pal": "plate", "level": -0.3}, {"on": ["shoulder_m"], "from": "front", "poly": [[2.3, 2.6], [3.0, 2.6], [3.0, 3.3], [2.3, 3.3]], "pal": "plate", "level": -0.3},
              {"on": ["sash"], "from": "front", "line": [[3.4, -5.2], [12.6, -6.8]], "w": 0.6, "pal": "sash", "level": -0.25}, {"on": ["sash"], "from": "back", "line": [[3.4, -6.6], [12.6, -5.2]], "w": 0.6, "pal": "sash", "level": -0.25}]
    L = person(skin, hair_, eyes=eyes, parts=parts, scalp=False, hand="thirdrema_spear", **f); L["head"]["decals"] = decals
    L["palettes"].update(rust=RUST, sash=SASH, plate=PLATE, pale=PALE, yellow=["#7a6a34", "#a8964c", "#d2c474", "#ebe09a", "#fbf6c8"])
    ring = [band("pale", 8.2, 9.2, 0.05, 0.25), band("plate", 9.2, 12, -0.08), *[line("black", [[x, 10.2], [x, 12]], 0.4, 0.1) for x in (-1, 0, 1)]]
    L["skin"].update(body={"shapes": [full("plate")]}, arm={"shapes": [full("plate", 0.02), band("pale", 4.6, 5.4, -0.1, 0.25), *ring], "light": [fold([[-0.6, 5.6], [-0.4, 8]], 0.14)], "bottom": [full("black", 0.1)]},
                     leg={"shapes": [full("black", 0.05), band("plate", 8.6, 12, 0.0), band("plate", 8.6, 9.4, 0.22, 0.25)], "light": [{"at": [0, 10.6], "r": [1.6, 0.8], "k": 0.14}]})
    L["outfit"] = {"body": {"shapes": [full("plate", 0.06), line("pale", [[-4.6, 0.6], [0, 4.0], [4.6, 0.6]], 1.0, 0.1, 0.22), line("pale", [[0, 4.0], [0, 6.6]], 1.0, 0.1, 0.22), line("pale", [[-5, 9.0], [0, 6.4], [5, 9.0]], 1.0, 0.1, 0.22),
                                       line("pale", [[7.6, 3.4], [9.4, 1.6], [12, 1.5]], 1.0, 0.1, 0.22, mirror=True), line("pale", [[7.0, 9.0], [9.6, 7.4], [10.6, 5.6], [12, 5.2]], 1.0, 0.1, 0.22, mirror=True), line("pale", [[4.2, 9.2], [7.0, 9.0]], 1.0, 0.05, 0.22, mirror=True), line("plate", [[12, 1.9], [12, 3.9]], 0.6, -0.3), {"pal": None, "band": [9.4, 12]}],
                            "light": [{"at": [2.3, 3.0], "r": [1.3, 1.6], "k": 0.12, "mirror": True}, {"at": [0, 8.8], "r": [2.2, 1.0], "k": -0.12}]}}
    return L


FOLK.update(thirdrema_guard_1=lambda: thirdrema_guard("tan", "grey", GREY, True, eyes_="stern", brows="bushy", mouth="none"), thirdrema_guard_2=lambda: thirdrema_guard("fair", "brown", GREEN, eyes_="open", brows="worried", mouth="open"))
# (end of the guards of Thirdrema)


LOOKS = {**{f.__name__: f for f in (elder, guard_captain, garren, forgemaster, alchemist, farmer, daughter, marrow, lysa, halvor, borric, bartender)}, **FOLK}


def look(name):
    """Skirts start below the edge of the jacket: two layers in the same place would flicker."""
    l = LOOKS[name]()
    if "leg" in l.get("outfit", {}): l["outfit"]["leg"]["shapes"].append({"pal": None, "band": [0, 1.5]}); l["outfit"]["leg"]["top"] = []
    return l


if __name__ == "__main__":
    import skinpaint
    out = Path(sys.argv[sys.argv.index("--sheet") + 1]); names = [a for a in sys.argv[1:] if a in LOOKS] or list(LOOKS)
    for n in names:
        l = look(n); skinpaint.sheet(l).save(out / f"{n}.png"); h = skinpaint.head(l); print(n, "faces on the head:", sum(len(e["faces"]) for e in h[0]) if h else 0)
