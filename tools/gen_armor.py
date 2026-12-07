"""Writes the worn look of SLF armour: the equipment assets Minecraft draws on the player's body, the textures they use,
3D helmet models (a head-slot item can be any model) and the inventory icons. One function per set.

    python tools/gen_armor.py

How worn armour works in 26.2
  - assets/slf/equipment/<set>.json names the textures for two layers:
      humanoid           helmet (head), chestplate (body and arms) and boots (legs); drawn 1 px out from the skin
      humanoid_leggings  leggings (body and legs);                                   drawn 0.5 px out
  - assets/slf/textures/entity/equipment/<layer>/<set>.png: 64x32, the player skin layout (UV map below)
  - the item gets minecraft:equippable={slot:"chest",asset_id:"slf:<set>"} (give commands, loot, quest rewards)
  - a helmet WITHOUT asset_id is drawn as its item model on the head instead: that is how the 3D masks work. The
    item definition switches on display_context, so the inventory still shows the flat icon.

The art here is drawn by code and is meant to be replaced by hand-made pixel art when someone makes it; keep the file
names and the 64x32 layout. tools/render_armor_preview.py draws a player wearing a set, for checking without a client.
"""
import json, math, os, random
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(REPO, "resource_pack", "assets", "slf")
MC_ITEMS = os.path.join(REPO, "resource_pack", "assets", "minecraft", "items")

# ---------------------------------------------------------------------------- the 64x32 armour UV layout
# Each box: texture offset (u, v) and size (w, h, d). Faces sit around the offset the way Minecraft lays out a cuboid:
#   top (u+d, v, w, d)  bottom (u+d+w, v, w, d)
#   right (u, v+d, d, h)  front (u+d, v+d, w, h)  left (u+d+w, v+d, d, h)  back (u+2d+w, v+d, w, h)
HEAD, BODY, ARM, LEG = (0, 0, 8, 8, 8), (16, 16, 8, 12, 4), (40, 16, 4, 12, 4), (0, 16, 4, 12, 4)


def faces(box):
    u, v, w, h, d = box
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
            "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}


def paint(img, box, fn, only=None):
    """fn(face, x, y, w, h) -> colour or None, for every texel of the box's faces (x across, y down, within the face)."""
    px = img.load()
    for name, (fu, fv, fw, fh) in faces(box).items():
        if only and name not in only: continue
        for y in range(fh):
            for x in range(fw):
                c = fn(name, x, y, fw, fh)
                if c is not None: px[fu + x, fv + y] = c if len(c) == 4 else c + (255,)


def noise(seed):
    r = random.Random(seed)
    grid = {}
    def n(x, y):
        if (x, y) not in grid: grid[(x, y)] = r.random()
        return grid[(x, y)]
    return n


def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------------------- Splitblade leather (隔て刃の皮服)
# Mud Frog skin, as in tools/gen_mob_models.py: glossy teal with a cream band. Stitched panels, a belt (the source set's
# fourth piece, folded into the pants) and frog-eye bumps on the mask.
SB = {"out": (10, 34, 34), "dd": (18, 62, 60), "d": (24, 96, 92), "m": (40, 132, 120), "l": (72, 170, 150), "hl": (110, 204, 180),
      "cream": (206, 214, 170), "cream_d": (168, 176, 132), "stitch": (214, 224, 188),
      "belt": (92, 58, 34), "belt_d": (58, 36, 22), "belt_l": (128, 86, 50), "brass": (212, 172, 74), "brass_d": (150, 112, 44),
      "sole": (44, 34, 28), "sole_l": (70, 56, 44), "eye": (226, 214, 120), "eye_d": (40, 30, 20)}


def frog_leather(seed):
    """Glossy frog skin: calm broad blotches, a few dark spots, the odd highlight. Busy noise reads as dirt at this size."""
    n, s = noise(seed), noise(seed + 1)
    def at(gx, gy):
        v = n(gx // 3, gy // 3)
        spot = s(gx, gy)
        if spot > 0.95: return SB["d"]                           # frog spots
        if spot < 0.03: return SB["hl"]                          # gloss
        return SB["l"] if v > 0.72 else SB["m"]
    return at


def splitblade_humanoid():
    """Vest (body, shoulders) and boots (lower legs) on the outer layer. The head is empty: the mask is a 3D model."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    skin = frog_leather(11)

    def vest(face, x, y, w, h):
        g = skin(x + {"front": 0, "back": 20, "right": 40, "left": 50, "top": 60, "bottom": 70}[face], y)
        if face == "top":   # shoulders seen from above: the collar round the neck hole
            return SB["dd"] if (1 <= x <= w - 2 and 1 <= y <= 2) else SB["l"]
        if face == "bottom": return None
        if y > 8: return None                                               # a short vest: the belt shows below it
        if y == 0: return SB["dd"]                                          # collar edge
        if y == 1: return SB["hl"] if face in ("front", "back") and x % 2 == 0 else SB["l"]
        if y in (4, 5): return SB["cream"] if y == 4 else SB["cream_d"]      # the frog's cream band, round the chest
        if face == "front":
            if x in (3, 4) and y >= 2: return SB["dd"] if (x == 4 or y % 2 == 0) else SB["stitch"]   # centre seam, laced
            if x in (0, w - 1) and y >= 6: return SB["d"]                    # side panels
        if face == "back" and x in (3, 4) and y >= 6: return SB["stitch"] if (x + y) % 2 == 0 else SB["dd"]
        if face in ("left", "right") and y >= 6 and x == 1: return SB["stitch"] if y % 2 else SB["d"]
        if y == 8: return SB["dd"]                                           # hem
        if y == 7: return SB["d"]
        if face in ("left", "right"): return SB["d"] if g == SB["m"] else g  # the sides a shade darker
        return g

    def shoulders(face, x, y, w, h):
        """A sleeveless vest: only shoulder pads on the arms."""
        if face == "bottom": return None
        if face == "top": return SB["l"] if 0 < x < w - 1 and 0 < y < h - 1 else SB["d"]
        if y > 3: return None
        if y == 3: return SB["dd"]
        if y == 2: return SB["stitch"] if x % 2 == 0 else SB["d"]
        return SB["hl"] if y == 0 and face != "back" else SB["m"]

    def boots(face, x, y, w, h):
        if face == "top": return None
        if face == "bottom": return SB["sole"]
        top = h - 5                                                          # boots cover the lower five rows
        if y < top: return None
        if y == top: return SB["cream"]                                      # turned-down cuff
        if y == top + 1: return SB["dd"]
        if y == h - 1: return SB["sole"] if x % 3 else SB["sole_l"]
        if face == "front" and y == h - 2: return SB["d"]                    # toe cap
        if face in ("front", "back") and x == 1 and y < h - 2: return SB["stitch"] if y % 2 == 0 else SB["d"]
        return skin(x + 80, y)

    paint(img, BODY, vest)
    paint(img, ARM, shoulders)
    paint(img, LEG, boots)
    return img


def splitblade_leggings():
    """Pants and the belt (the source set's belt has no slot of its own, so it rides on the pants)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    skin = frog_leather(23)

    def waist(face, x, y, w, h):
        if face in ("top", "bottom"): return None
        if y < h - 3: return None                                            # only the waist shows on the body
        b = y - (h - 3)
        if b == 0: return SB["belt_l"]
        if b == 2: return SB["belt_d"]
        if face == "front" and x in (3, 4): return SB["brass"] if x == 3 else SB["brass_d"]   # buckle
        if face == "back" and x % 3 == 0: return SB["brass_d"]               # rivets
        return SB["belt"]

    def legs(face, x, y, w, h):
        if face == "top": return None
        if face == "bottom": return SB["dd"]
        if y == 0: return SB["belt_d"]
        if y == h - 1: return SB["dd"]                                       # hem (hidden under the boots)
        if face == "front" and y in (5, 6, 7) and 1 <= x <= 2: return (SB["l"], SB["m"], SB["dd"])[y - 5]   # knee pad
        if face in ("left", "right") and x == 2: return SB["stitch"] if y % 2 else SB["d"]                # outer seam
        if face == "back" and y == 1: return SB["d"]
        if y >= 8: return SB["d"] if (x + y) % 5 else SB["dd"]                                             # shin, darker
        g = skin(x + {"front": 0, "back": 10, "right": 20, "left": 30}[face], y)
        return SB["d"] if face in ("left", "right") and g == SB["m"] else g

    paint(img, BODY, waist)
    paint(img, LEG, legs)
    return img


# ---- the mask: a 3D model drawn on the head (head-slot items render as their item model)
MASK_TEX = 32   # texture size; model uv 0-16 maps onto it


def splitblade_mask_texture():
    img = Image.new("RGBA", (MASK_TEX, MASK_TEX), (0, 0, 0, 0)); px = img.load()
    skin = frog_leather(37)
    # front (0,0)-(16,16): the face, with eye slits in the cream band and a stitched mouth seam
    for y in range(16):
        for x in range(16):
            c = skin(x, y)
            if x in (0, 15) or y in (0, 15): c = SB["dd"]
            elif y in (5, 6, 7):
                c = SB["cream"] if y != 7 else SB["cream_d"]
                if y == 6 and (2 <= x <= 5 or 10 <= x <= 13): c = None   # eye slits: the wearer's eyes show through
                if y == 5 and (2 <= x <= 5 or 10 <= x <= 13): c = SB["out"]
            elif y == 4: c = SB["dd"]                                     # brow seam
            elif y == 11 and 3 <= x <= 12: c = SB["dd"]                               # mouth seam
            elif y == 12 and 3 <= x <= 12 and x % 3 == 1: c = SB["stitch"]             # its stitches
            elif y in (8, 9) and x in (7, 8): c = SB["l"] if y == 8 else SB["m"]     # nose ridge
            elif y == 1 and x % 2: c = SB["hl"]
            if c is not None: px[x, y] = c + (255,)
    # sides, back, top (16,0)-(32,16): leather with a stitched seam down the middle and the cream band
    for y in range(16):
        for x in range(16):
            c = skin(x + 16, y)
            if x in (0, 15) or y in (0, 15): c = SB["dd"]
            elif y in (5, 6): c = SB["cream"] if y == 5 else SB["cream_d"]
            elif x == 7: c = SB["stitch"] if y % 2 else SB["dd"]
            px[16 + x, y] = c + (255,)
    # parts (0,16)-(32,32): brow ridge, frog eyes, chin strap
    for y in range(16, 32):
        for x in range(32):
            if x < 16 and y < 20: c = SB["l"] if y == 16 else SB["d"]        # brow ridge
            elif x < 8 and y < 24: c = SB["m"] if y > 20 else SB["hl"]       # eye bump sides / top
            elif 8 <= x < 16 and y < 24: c = SB["eye"] if (x, y) not in ((11, 21), (12, 21)) else SB["eye_d"]   # the eye
            elif x < 16: c = SB["dd"] if y % 2 else SB["d"]                  # chin strap
            else: c = SB["dd"]
            px[x, y] = c + (255,)
    return img


def box_faces(uvs):
    return {f: {"uv": uv, "texture": "#0"} for f, uv in uvs.items()}


def splitblade_mask_model():
    """Model units: a 16-unit cube covers the head with room to spare (the head is about 1.6-14.4)."""
    side = [8, 0, 16, 8]
    els = [
        {"from": [1, 1, 1], "to": [15, 15, 15], "faces": box_faces({"north": [0, 0, 8, 8], "east": side, "south": side, "west": side, "up": side, "down": side})},
        # brow ridge across the face
        {"from": [2, 9.5, 0.4], "to": [14, 10.5, 1], "faces": box_faces({"north": [0, 8, 8, 9], "up": [0, 8, 8, 8.5], "down": [0, 9, 8, 9.5], "east": [0, 8, 1, 9], "west": [0, 8, 1, 9]})},
        # frog eyes on the crown, looking forward
        *[{"from": [x, 15, 3], "to": [x + 3, 17, 6], "faces": box_faces({"north": [4, 10, 8, 12], "south": [0, 10, 4, 12], "east": [0, 10, 4, 12],
                                                                         "west": [0, 10, 4, 12], "up": [0, 9, 4, 10]})} for x in (2.5, 10.5)],
        # chin strap
        {"from": [3, 0.6, 0.6], "to": [13, 2, 1.2], "faces": box_faces({"north": [0, 12, 8, 13], "down": [0, 12, 8, 12.5], "east": [0, 12, 1, 13], "west": [0, 12, 1, 13]})},
    ]
    return {"textures": {"0": "slf:item/splitblade_mask_3d", "particle": "slf:item/splitblade_mask_3d"}, "elements": els,
            "display": {"head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}}}


# ---- inventory icons (16x16)
ICON_SHADE = {"o": SB["out"], "D": SB["dd"], "d": SB["d"], "m": SB["m"], "l": SB["l"], "h": SB["hl"], "c": SB["cream"], "C": SB["cream_d"],
              "s": SB["stitch"], "b": SB["belt"], "B": SB["belt_d"], "y": SB["brass"], "k": SB["sole"], "e": SB["eye"], ".": None}
ICONS = {
    "mask_splitblade": [
        "................",
        "...oo......oo...",
        "..oeeo....oeeo..",
        "..oeDo....oDeo..",
        ".oooooooooooooo.",
        ".ohlllllllllllo.",
        ".ommmmmmmmmmmmo.",
        ".oDDDDDDDDDDDDo.",
        ".occoooccoooccco",
        ".oCCCCCCCCCCCCo.",
        ".ommmmmllmmmmmo.",
        ".odmmmmmmmmmmdo.",
        ".oddDDDDDDDDddo.",
        "..odddddddddddo.",
        "...oooooooooo...",
        "................"],
    "chest_splitblade": [
        "................",
        "..ooo......ooo..",
        ".ohllo....ollho.",
        ".ommmDooooDmmmo.",
        ".odmmmmssmmmmdo.",
        ".oddmmmDsmmmddo.",
        "..occcccccccco..",
        "..oCCCCCCCCCCo..",
        "..ommmmsDmmmmo..",
        "..ommmmDsmmmmo..",
        "..odmmmsDmmmdo..",
        "..odmmmDsmmmdo..",
        "..odddmsDmdddo..",
        "..oDDDDDDDDDDo..",
        "..oooooooooooo..",
        "................"],
    "pants_splitblade": [
        "................",
        "..oooooooooooo..",
        "..oBbbbyybbbBo..",
        "..oBBBBBBBBBBo..",
        "..ommmmmmmmmmo..",
        "..ommmmoommmmo..",
        "..olmmmoommmlo..",
        "..ommmo..ommmo..",
        "..odlmo..omldo..",
        "..odddo..odddo..",
        "..osmmo..ommso..",
        "..ommdo..odmmo..",
        "..osmmo..ommso..",
        "..oDDDo..oDDDo..",
        "..ooooo..ooooo..",
        "................"],
    "boots_splitblade": [
        "................",
        "................",
        "................",
        "................",
        "..ooooo..ooooo..",
        "..occco..occco..",
        "..oDDDo..oDDDo..",
        "..osmmo..ommso..",
        "..ommmo..ommmo..",
        "..osmmo..ommso..",
        "..ommmoo.oommmo.",
        "..omlllmo.ommlo.",
        ".oommmmmo.ommmmo",
        ".okkkkkko.okkkko",
        ".oooooooo.oooooo",
        "................"],
}


def icon(rows):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            c = ICON_SHADE[ch]
            if c: px[x, y] = c + (255,)
    return img


# ---------------------------------------------------------------------------- write everything
def save(img, *parts):
    p = os.path.join(RP, *parts); os.makedirs(os.path.dirname(p), exist_ok=True); img.save(p)


def wj(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(data, indent=1) + "\n")


def set_case(base, when, model):
    """Point the base item's custom_model_data case for `when` at a different model (kept in place, same order)."""
    p = os.path.join(MC_ITEMS, f"{base}.json"); d = json.load(open(p, encoding="utf-8"))
    for c in d["model"]["cases"]:
        if c["when"] == when or (isinstance(c["when"], list) and when in c["when"]): c["model"] = model
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, indent=2) + "\n")


def main():
    save(splitblade_humanoid(), "textures", "entity", "equipment", "humanoid", "splitblade.png")
    save(splitblade_leggings(), "textures", "entity", "equipment", "humanoid_leggings", "splitblade.png")
    wj(os.path.join(RP, "equipment", "splitblade.json"),
       {"layers": {"humanoid": [{"texture": "slf:splitblade"}], "humanoid_leggings": [{"texture": "slf:splitblade"}]}})
    save(splitblade_mask_texture(), "textures", "item", "splitblade_mask_3d.png")
    wj(os.path.join(RP, "models", "item", "splitblade_mask_3d.json"), splitblade_mask_model())
    for name, rows in ICONS.items(): save(icon(rows), "textures", "item", f"{name}.png")
    # the mask shows its flat icon in menus and its 3D model on the head
    set_case("leather_helmet", "slf.mask_splitblade", {"type": "minecraft:select", "property": "minecraft:display_context",
             "cases": [{"when": "gui", "model": {"type": "minecraft:model", "model": "slf:item/mask_splitblade"}},
                       {"when": "head", "model": {"type": "minecraft:model", "model": "slf:item/splitblade_mask_3d"}}],
             "fallback": {"type": "minecraft:model", "model": "slf:item/mask_splitblade"}})
    print("Splitblade: equipment, worn textures, 3D mask, icons")


if __name__ == "__main__":
    main()
