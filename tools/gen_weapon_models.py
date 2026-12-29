"""How the weapons of tools/weapons.json look, from the finished art in tools/ref_models/baked (the minecraft-model skill): a 3D model in the
hand, a drawn icon in the inventory, on the ground and in frames. Change the weapon's file in tools/ref_models and bake
it again; never edit what this writes.

Two kinds. CMD items are told apart by their custom_model_data text ("slf.<name>"), read by assets/minecraft/items; ITEMS
have an item definition of their own ("slf:<name>"). The bow and its arrows, from tools/items.json, are of the second kind.

Run: python tools/gen_weapon_models.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from gen_weapons import SHIELDS, WEAPONS, model as item_id
from gen_items import ITEMS as OTHER
from png_out import save_png

ROOT = Path(__file__).resolve().parent.parent
RP, BAKED = ROOT / "resource_pack" / "assets", ROOT / "tools" / "ref_models" / "baked"
# item definition: the finished model it uses. The goblins' axe and the Ravenous Serpent Spear (no art) are made in tools/gen_mob_models.py.
ART = {n: w.get("art", item_id(n)) for n, w in WEAPONS.items() if n != "goblin_hand_axe"}
CMD = {n: a for n, a in ART.items() if a and WEAPONS[n].get("cmd")}
ITEMS = {item_id(n): a for n, a in ART.items() if a and not WEAPONS[n].get("cmd")}
RANGED = {i["model"]: i["base"] for i in OTHER.values() if i["kind"] == "ranged"}
DRAW = [("pulling_0", 0), ("pulling_1", 0.65), ("pulling_2", 0.9)]                                               # a bow's models while it is drawn, and from when (the game's own times)
ITEMS.update({n: n for n in RANGED})
SPEARS = {item_id(n) for n, w in WEAPONS.items() if w["base"].endswith("_spear")}                              # they come up slowly when you change to them, as the game's own
FLAT = ["gui", "ground", "fixed", "on_shelf"]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def look(name):
    model = lambda n: {"type": "minecraft:model", "model": f"slf:item/{n}"}
    held = {"type": "minecraft:condition", "property": "minecraft:using_item", "on_true": model(f"{name}_blocking"), "on_false": model(name)} if name in SHIELDS else model(name)
    if RANGED.get(name) == "bow":
        draw = {"type": "minecraft:range_dispatch", "property": "minecraft:use_duration", "scale": 0.05, "fallback": model(f"{name}_{DRAW[0][0]}"), "entries": [{"threshold": at, "model": model(f"{name}_{stage}")} for stage, at in DRAW[1:]]}
        held = {"type": "minecraft:condition", "property": "minecraft:using_item", "on_true": draw, "on_false": held}
    return {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": FLAT, "model": model(f"{name}_icon")}], "fallback": held}


# ---------------------------------------------------------------- shields
def r4(v): return round(float(v), 4)
def Rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def R(rot): return Rx(rot[0]) @ Ry(rot[1]) @ Rz(rot[2])
C = np.array([8.0, 8, 8])

def centered(rot, s, bc, lift=0):
    T = -s * (R(rot) @ (bc - C)) + np.array([0, lift, 0])
    return {"rotation": rot, "translation": [r4(v) for v in T], "scale": [s] * 3}

# Vanilla 26.2 shield hand poses (models/item/shield.json -> shield_blocking.json): (rotation, translation) pairs.
# Vanilla's scale is 1 in third person and 1.25 in first person.
SHIELD_VANILLA = {
    "thirdperson_righthand": (([0, 90, 0], [10, 6, -4]), ([45, 155, 0], [-3.49, 11, -2])),
    "thirdperson_lefthand": (([0, 90, 0], [10, 6, 12]), ([45, 155, 0], [11.51, 7, 2.5])),
    "firstperson_righthand": (([0, 180, 5], [-10, 1.75, -10]), ([0, 180, -5], [-15, 3.25, -11])),
    "firstperson_lefthand": (([0, 180, 5], [10, 0, -10]), ([0, 180, -5], [5, 5, -11])),
}

def applied(rot, t, left):
    """What the game actually applies: the left hand negates x translation and y/z rotation."""
    if left: return R([rot[0], -rot[1], -rot[2]]), np.array([-t[0], t[1], t[2]], float)
    return R(rot), np.array(t, float)

# Our round board is 19 across; vanilla's plate is 12 x 22. In third person the shield is shrunk about the handle, so
# the grip stays in the fist. In first person no arm is drawn and vanilla shows only the top of its tall plate, so
# there the board is shrunk about a point above it, which puts its top edge where the vanilla plate's top edge is.
SHIELD_SIZE = {"third": 0.7, "first": 0.8}
SHIELD_R, VANILLA_TOP = 9.5, 11.0
SHIELD_PIVOT = {"third": np.array([0.0, 0, -2]),   # centre of the vanilla shield's handle, in model pixels
                "first": np.array([0.0, (VANILLA_TOP - SHIELD_SIZE["first"] * SHIELD_R) / (1 - SHIELD_SIZE["first"]), 1.5])}

def shield_pose(rot, t, s_v, left, view):
    """Vanilla's shield pose, with the model shrunk by SHIELD_SIZE about SHIELD_PIVOT."""
    Ra, Ta = applied(rot, t, left); s = s_v * SHIELD_SIZE[view]
    T = Ta + (s_v - s) * (Ra @ (SHIELD_PIVOT[view] - C))
    if left: T = [-T[0], T[1], T[2]]
    return {"rotation": list(rot), "translation": [r4(v) for v in T], "scale": [r4(s)] * 3}

def shield(m, png):
    """A round shield from the minecraft-model skill: brought to the board's size, put where the vanilla board is
    (z 2 to 4), with the handle the fist closes round."""
    P = np.array([p for e in m["elements"] for p in (e["from"], e["to"])], float); lo, hi = P.min(0), P.max(0)
    k = 2 * SHIELD_R / (hi - lo)[:2].max(); mid = (lo + hi) / 2; w, h = Image.open(png).size; x = round((hi - lo)[0] / 2)      # texel x, 0: the rim
    at = lambda p: [r4(v) for v in (np.array(p, float) - mid) * k + (0, 0, 3)]
    els = [{**e, "from": at(e["from"]), "to": at(e["to"])} for e in m["elements"]]
    uv = [r4((x + 0.25) * 16 / w), r4(0.25 * 16 / h), r4((x + 0.75) * 16 / w), r4(0.75 * 16 / h)]
    els.append({"from": [-1, -3, -5], "to": [1, 3, 2.5], "faces": {f: {"uv": uv, "texture": "#0"} for f in ("north", "east", "west", "up", "down")}})
    rest, block = shield_display()
    return {**m, "elements": els, "display": rest}, block

def shield_display():
    rest, block = {}, {}
    for ctx, ((rn, tn), (rb, tb)) in SHIELD_VANILLA.items():
        view = ctx[:5]; s_v = 1.25 if view == "first" else 1; left = ctx.endswith("lefthand")
        rest[ctx], block[ctx] = shield_pose(rn, tn, s_v, left, view), shield_pose(rb, tb, s_v, left, view)
    bc = np.array([0.0, 0, 3])
    rest.update({"ground": centered([0, 0, 0], 0.5, bc, 2), "fixed": centered([0, 180, 0], 0.8, bc), "head": centered([0, 0, 0], 1, bc, 14)})
    return rest, block


def main():
    tex, mod = RP / "slf" / "textures" / "item", RP / "slf" / "models" / "item"
    for name, art in {**CMD, **ITEMS}.items():
        m = json.loads((BAKED / f"{art}.json").read_text(encoding="utf-8")); m["textures"] = {k: f"slf:item/{name}" for k in m["textures"]}
        (mod / f"{name}.json").write_text(json.dumps(m, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        write(mod / f"{name}_icon.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"slf:item/{name}_icon"}})
        save_png(Image.open(BAKED / f"{art}.png").convert("RGBA"), tex / f"{name}.png")
        save_png(Image.open(BAKED / f"{art}_icon.png").convert("RGBA"), tex / f"{name}_icon.png")
    for name in (f"{n}_{stage}" for n, base in RANGED.items() if base == "bow" for stage, _ in DRAW):
        m = json.loads((BAKED / f"{name}.json").read_text(encoding="utf-8")); (mod / f"{name}.json").write_text(json.dumps(m, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        save_png(Image.open(BAKED / f"{name}.png").convert("RGBA"), tex / f"{name}.png")
    for name in SHIELDS:                                                   # put where the vanilla shield is; held differently while blocking
        m, blocking = shield(json.loads((mod / f"{name}.json").read_text(encoding="utf-8")), BAKED / f"{ART[name]}.png")
        (mod / f"{name}.json").write_text(json.dumps(m, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        write(mod / f"{name}_blocking.json", {"parent": f"slf:item/{name}", "display": blocking})
    for name in ITEMS: write(RP / "slf" / "items" / f"{name}.json", {"model": look(name), **({"swap_animation_scale": 1.95} if name in SPEARS else {})})
    for f in sorted((RP / "minecraft" / "items").glob("*_sword.json")):
        d = json.loads(f.read_text(encoding="utf-8")); before = json.dumps(d)
        for case in d["model"].get("cases", []):
            if (n := case["when"].removeprefix("slf.")) in CMD: case["model"] = look(n)
        if json.dumps(d) != before: write(f, d)
    print("wrote", ", ".join({**CMD, **ITEMS}))


if __name__ == "__main__":
    main()
