"""
Mob look models for the resource pack: the Goblin / Redcap Goblin head and the goblin's stone axe.
Also the full-body Vorpal Bunny and Mud Frog (weapons-pack look), each in a standing and a leaping pose.

SLF mobs are vanilla creatures (a data pack can't add creature types). A goblin is a small zombie whose head slot holds
an item with item_model slf:goblin_head: the client draws that 3D model over the zombie's head (any item in the head
slot is drawn there, and it also stops the zombie burning by day). The tunic and bandages are dyed leather armour, set
in data_pack/.../mob/goblin/convert.mcfunction.

Writes:
  resource_pack/assets/slf/textures/item/{goblin_head,goblin_axe}.png
  resource_pack/assets/slf/models/item/{goblin_head,red_hat_goblin_head,goblin_axe}.json
  resource_pack/assets/slf/items/{goblin_head,red_hat_goblin_head,goblin_axe}.json
  and a red "hurt" copy of every mob texture and model (HURT_MODELS, see hurt_texture).

Hurt flash: the client draws vanilla's red hurt flash on a mob's own body only, not on a model in its head slot or on an
item display riding it. So each mob model's item definition picks a red copy of the model while the item's
custom_model_data flag 0 is on, and data_pack/.../mob/flash turns that flag on while the mob is hurt.

Run: python tools/gen_mob_models.py
"""
import json
from pathlib import Path
from PIL import Image
from png_out import save_png

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "resource_pack" / "assets" / "slf"

# ---------------------------------------------------------------- palette (from the anime reference)
SKIN, SKIN_D, SKIN_DD = (110, 115, 80), (88, 93, 62), (66, 70, 46)
WHITE, RED, PUPIL, MOUTH, FANG = (236, 232, 222), (170, 28, 24), (40, 12, 10), (48, 30, 28), (240, 238, 228)
HAT, HAT_D = (168, 36, 30), (120, 24, 20)
WOOD, WOOD_D, STONE, STONE_D, STONE_L, ROPE, ROPE_D = (110, 76, 46), (82, 56, 34), (150, 150, 146), (112, 112, 108), (196, 196, 190), (194, 168, 120), (150, 126, 86)


def head_texture():
    """32x32: four 16x16 tiles. (0,0) face, (16,0) skin, (0,16) ear, (16,16) red hood cloth."""
    im = Image.new("RGBA", (32, 32), SKIN + (255,)); px = im.load()
    def put(x, y, c): px[x, y] = c + (255,)
    # skin tile: mottled
    for x in range(16, 32):
        for y in range(0, 16):
            if (x * 7 + y * 13) % 11 == 0: put(x, y, SKIN_D)
            if (x * 5 + y * 3) % 17 == 0: put(x, y, SKIN_DD)
    # face tile
    for x in range(16):
        for y in range(16):
            if (x * 7 + y * 13) % 13 == 0: put(x, y, SKIN_D)
    for x, y in ((7, 2), (8, 2), (7, 3), (8, 3), (6, 1), (9, 1)): put(x, y, SKIN_DD)       # forehead mark
    for x in range(2, 7): put(x, 4 + (x - 2) // 3, SKIN_DD)                                 # angry brows
    for x in range(9, 14): put(x, 5 - (x - 9) // 3, SKIN_DD)
    for ex in (2, 9):                                                                        # eyes: white, red iris, dark pupil
        for x in range(ex, ex + 5):
            for y in range(6, 9): put(x, y, WHITE)
        for x in range(ex + 1, ex + 4): put(x, 7, RED)
        put(ex + 2, 6, RED); put(ex + 2, 8, RED); put(ex + 2, 7, PUPIL)
        for x in range(ex, ex + 5): put(x, 9, SKIN_D)                                        # lower lid shadow
    put(6, 10, SKIN_DD); put(9, 10, SKIN_DD); put(7, 11, SKIN_D); put(8, 11, SKIN_D)        # snout and nostrils
    for x in range(3, 13): put(x, 12, MOUTH)                                                 # wide grin
    put(2, 11, MOUTH); put(13, 11, MOUTH)
    for x in (4, 11): put(x, 13, FANG)                                                       # fangs
    for x in (6, 9): put(x, 12, FANG)
    for x in range(4, 12): put(x, 14, SKIN_D)                                                # chin
    # ear tile: skin rim, darker inner ear
    for x in range(0, 16):
        for y in range(16, 32):
            if 3 <= x <= 12 and 19 <= y <= 28: put(x, y, SKIN_D)
            if 5 <= x <= 10 and 21 <= y <= 26: put(x, y, SKIN_DD)
    # hat tile: red cloth with folds
    for x in range(16, 32):
        for y in range(16, 32):
            put(x, y, HAT_D if (x + y) % 7 == 0 or y in (20, 27) else HAT)
    return im


def axe_texture():
    """16x16: (0,0)-(7,15) wood, (8,0)-(15,7) stone, (8,8)-(15,15) rope."""
    im = Image.new("RGBA", (16, 16), WOOD + (255,)); px = im.load()
    def put(x, y, c): px[x, y] = c + (255,)
    for x in range(8):
        for y in range(16):
            if x in (0, 7) or (y * 3 + x) % 9 == 0: put(x, y, WOOD_D)
    for x in range(8, 16):
        for y in range(8):
            put(x, y, STONE_L if (x + y) % 5 == 0 else STONE_D if (x * y) % 7 == 3 else STONE)
        for y in range(8, 16):
            put(x, y, ROPE_D if (x + y) % 3 == 0 else ROPE)
    return im


# ---------------------------------------------------------------- models
def faces(uv_all, overrides=None):
    f = {d: {"uv": list(uv_all), "texture": "#0"} for d in ("north", "east", "south", "west", "up", "down")}
    for d, uv in (overrides or {}).items(): f[d] = {"uv": list(uv), "texture": "#0"}
    return f


FACE, SKIN_UV, EAR_UV, HAT_UV = (0, 0, 8, 8), (8, 0, 16, 8), (0, 8, 8, 16), (8, 8, 16, 16)


def ear(side):
    """Long pointed ear, three tapering steps, tilted up 22.5 degrees. side = +1 (east) or -1 (west)."""
    steps = [(6, 5.0), (4, 3.0), (3, 1.5)]   # (length, height) from the head outwards
    out, x = [], 15 if side > 0 else 1
    origin = [15 if side > 0 else 1, 9, 8]
    for length, h in steps:
        x0, x1 = (x, x + length) if side > 0 else (x - length, x)
        y0 = 9.5 - h / 2
        out.append({"from": [x0, y0, 7.5], "to": [x1, y0 + h, 8.5],
                    "rotation": {"angle": 22.5 * side, "axis": "z", "origin": origin},
                    "faces": faces(SKIN_UV, {"north": EAR_UV, "south": EAR_UV})})
        x = x1 if side > 0 else x0
    return out


def head_model(red_hat):
    els = [{"from": [1, 1, 1], "to": [15, 15, 15], "faces": faces(SKIN_UV, {"north": FACE})}] + ear(1) + ear(-1)
    if red_hat:
        # Redcap Goblin (design doc V9): "a deep red hood pulled over its head". The hood covers the top, back and sides of
        # the head, overhangs the brow, drapes over the neck and ends in a drooping point; the ears poke through its sides.
        els += [{"from": [0.5, 14.5, 0.5], "to": [15.5, 16, 15.5], "faces": faces(HAT_UV)},           # crown
                {"from": [0.5, 1, 14.5], "to": [15.5, 16, 15.5], "faces": faces(HAT_UV)},             # back
                {"from": [0.5, 2, 1], "to": [1.5, 16, 15.5], "faces": faces(HAT_UV)},                 # west side
                {"from": [14.5, 2, 1], "to": [15.5, 16, 15.5], "faces": faces(HAT_UV)},               # east side
                {"from": [0.5, 13, 0], "to": [15.5, 16, 1.5], "faces": faces(HAT_UV)},                # brow overhang
                {"from": [1.5, -1.5, 13], "to": [14.5, 1, 15.5], "faces": faces(HAT_UV)},             # drape over the neck
                {"from": [5, 15.5, 12], "to": [11, 17.5, 16], "faces": faces(HAT_UV)},                # hood point...
                {"from": [6.5, 16, 15], "to": [9.5, 17.5, 19.5], "rotation": {"angle": -22.5, "axis": "x", "origin": [8, 16.5, 15]}, "faces": faces(HAT_UV)}]  # ...drooping back
    return {"textures": {"0": "slf:item/goblin_head", "particle": "slf:item/goblin_head"}, "elements": els,
            "display": {"head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}}}


def axe_model():
    rot = {"angle": -45, "axis": "z", "origin": [8, 8, 8]}
    W, S, R = (0, 0, 4, 16), (8, 0, 16, 8), (8, 8, 16, 16)
    els = [{"from": [7.5, 0, 7.5], "to": [8.5, 15, 8.5], "rotation": rot, "faces": faces(W)},                 # haft
           {"from": [7.3, 1, 7.3], "to": [8.7, 3, 8.7], "rotation": rot, "faces": faces(R)},                  # grip wrap
           {"from": [3.5, 10, 7], "to": [7.5, 15, 9], "rotation": rot, "faces": faces(S)},                    # stone blade
           {"from": [2.5, 11, 7.25], "to": [3.5, 14, 8.75], "rotation": rot, "faces": faces(S)},              # blade edge
           {"from": [7.2, 10.5, 7.2], "to": [8.8, 13.5, 8.8], "rotation": rot, "faces": faces(R)}]            # lashing
    # display copied from vanilla item/handheld so it is held like any axe
    return {"textures": {"0": "slf:item/goblin_axe", "particle": "slf:item/goblin_axe"}, "elements": els,
            "display": {"thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
                        "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
                        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
                        "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
                        "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
                        "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]}}}


ORC, ORC_D, ORC_DD, TUSK, ORC_EYE = (78, 102, 58), (60, 80, 44), (42, 58, 30), (232, 222, 196), (226, 178, 40)


def orc_texture():
    """32x32 like the goblin's: (0,0) face, (16,0) skin, (0,16) ear, (16,16) tusk ivory."""
    im = Image.new("RGBA", (32, 32), ORC + (255,)); px = im.load()
    def put(x, y, c): px[x, y] = c + (255,)
    for x in range(32):
        for y in range(16):
            if (x * 7 + y * 13) % 11 == 0: put(x, y, ORC_D)
    for x in range(1, 15): put(x, 4, ORC_DD); put(x, 5, ORC_D)                               # one heavy brow
    for ex in (3, 9):                                                                         # small mean yellow eyes
        for x in range(ex, ex + 4): put(x, 6, ORC_DD)
        put(ex + 1, 7, ORC_EYE); put(ex + 2, 7, ORC_EYE); put(ex + 1, 7, (30, 20, 10))
    for x in (6, 9): put(x, 9, ORC_DD)                                                        # flat nose
    put(7, 9, ORC_D); put(8, 9, ORC_D)
    for x in range(3, 13): put(x, 12, ORC_DD); put(x, 13, ORC_D)                              # wide jaw, underbite
    for x in range(0, 16):
        for y in range(16, 32):
            if 3 <= x <= 12 and 19 <= y <= 28: put(x, y, ORC_D)
    for x in range(16, 32):
        for y in range(16, 32): put(x, y, TUSK if (x + y) % 6 else (200, 190, 160))
    return im


def orc_head_model():
    """Bigger, squarer head than a goblin's, short ears, two tusks jutting up from the jaw."""
    TUSK_UV = (8, 8, 16, 16)
    els = [{"from": [0.5, 0.5, 0.5], "to": [15.5, 15, 15.5], "faces": faces(SKIN_UV, {"north": FACE})},
           {"from": [3, 0, -0.5], "to": [13, 4, 1], "faces": faces(SKIN_UV)},                                     # jutting jaw
           {"from": [3.5, 3, -1.5], "to": [5, 7, 0], "faces": faces(TUSK_UV)},                                    # tusks
           {"from": [11, 3, -1.5], "to": [12.5, 7, 0], "faces": faces(TUSK_UV)}]
    for side in (1, -1):
        x0, x1 = (15.5, 19.5) if side > 0 else (-3.5, 0.5)
        els.append({"from": [x0, 8, 7.5], "to": [x1, 12, 8.5], "rotation": {"angle": 22.5 * side, "axis": "z", "origin": [15.5 if side > 0 else 0.5, 10, 8]},
                    "faces": faces(SKIN_UV, {"north": EAR_UV, "south": EAR_UV})})
    return {"textures": {"0": "slf:item/orc_head", "particle": "slf:item/orc_head"}, "elements": els,
            "display": {"head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}}}


# ---------------------------------------------------------------- the Ravenous Snake (design doc V9, Rampant Forest area boss)
# Matched to the anime reference shots: a near-black, crocodile-like head plated with olive-green scutes, yellow diamond eyes,
# fangs and a forked brown tongue; a wild spiky white mane with two side locks tied by red-brown beads; an olive scaled back
# over a black side stripe and a pale cream segmented belly; the tail ends in a white plume (its poison is purple).
SN, SN_D, SN_L = (96, 108, 46), (52, 60, 24), (132, 146, 64)                    # olive scales
HEAD, HEAD_P = (34, 38, 20), (88, 100, 40)                                      # near-black head, olive plates
BELLY, BELLY_D, STRIPE = (214, 206, 168), (166, 158, 122), (26, 28, 16)
HAIR, HAIR_D = (238, 236, 242), (184, 180, 196)
BEAD, BEAD_L = (128, 44, 32), (196, 108, 92)
EYE, EYE_D, MOUTH_C, TOOTH, TONGUE = (238, 206, 60), (30, 22, 8), (70, 20, 20), (240, 238, 230), (130, 82, 60)
POISON, POISON_D = (150, 60, 180), (100, 30, 130)


def _t(c, r): return (4 * c, 4 * r, 4 * c + 4, 4 * r + 4)    # texture is 64x64: a 4x4 grid of 16 px tiles, 4 uv units each
TOP_UV, SIDE_UV, BELLY_UV, HEAD_UV = _t(0, 0), _t(1, 0), _t(2, 0), _t(3, 0)
HA_UV, EY_UV, BD_UV, MO_UV = _t(0, 1), _t(1, 1), _t(2, 1), _t(3, 1)
TEETH_UV, TONGUE_UV, HAIR2_UV, PO_UV = _t(0, 2), _t(1, 2), _t(2, 2), _t(3, 2)


def snake_texture():
    im = Image.new("RGBA", (64, 64), SN + (255,)); px = im.load()
    def tile(c, r, fn):
        for x in range(16):
            for y in range(16): px[16 * c + x, 16 * r + y] = fn(x, y) + (255,)
    def scales(x, y):                                                           # overlapping olive scales
        row = y // 3; xx = (x + 2 * (row % 2)) % 4
        return SN_D if y % 3 == 0 or xx == 0 else SN_L if xx == 1 and y % 3 == 1 else SN
    tile(0, 0, scales)
    tile(1, 0, lambda x, y: scales(x, y) if y < 8 else STRIPE if y < 12 else (BELLY_D if y == 12 else BELLY))   # back, black stripe, belly
    tile(2, 0, lambda x, y: BELLY_D if y % 4 == 0 else BELLY)                   # ventral plates
    def scutes(x, y):                                                           # dark head, irregular olive scutes
        row = y // 5; xx = (x + 3 * (row % 2)) % 7
        return HEAD_P if (1 <= xx <= 4 and 1 <= y % 5 <= 3) else HEAD
    tile(3, 0, scutes)
    tile(0, 1, lambda x, y: HAIR_D if (x + y // 3) % 4 == 0 else HAIR)           # white strands
    tile(1, 1, lambda x, y: (EYE_D if 7 <= x <= 8 else EYE) if abs(x - 7.5) + abs(y - 7.5) <= 6 else HEAD)   # yellow diamond, slit
    tile(2, 1, lambda x, y: BEAD_L if (x - 5) ** 2 + (y - 5) ** 2 < 6 else BEAD)
    tile(3, 1, lambda x, y: MOUTH_C)
    tile(0, 2, lambda x, y: TOOTH)
    tile(1, 2, lambda x, y: TONGUE if x % 5 else (100, 60, 44))
    tile(2, 2, lambda x, y: HAIR_D if x % 3 else HAIR)
    tile(3, 2, lambda x, y: POISON_D if (x + y) % 3 == 0 else POISON)
    return im


def snake_faces(top=TOP_UV, side=SIDE_UV, bottom=BELLY_UV):
    f = {d: {"uv": list(side), "texture": "#0"} for d in ("north", "east", "south", "west")}
    f["up"] = {"uv": list(top), "texture": "#0"}; f["down"] = {"uv": list(bottom), "texture": "#0"}
    return f


def _rx(a, o): return {"angle": a, "axis": "x", "origin": o}


def snake_head_model():
    """Snout along +z. (An item display shows a model turned 180 degrees, so body.mcfunction turns each part back.)"""
    H = snake_faces(HEAD_UV, HEAD_UV, BELLY_UV)
    els = [{"from": [3, 1, 0], "to": [13, 9, 10], "faces": H},                                       # skull
           {"from": [4, 1, 10], "to": [12, 6.5, 19], "faces": H},                                    # long, crocodile-like snout
           {"from": [3.5, 8.5, 6], "to": [6.5, 9.5, 11], "faces": faces(HEAD_UV)},                   # brow ridges
           {"from": [9.5, 8.5, 6], "to": [12.5, 9.5, 11], "faces": faces(HEAD_UV)},
           {"from": [2.7, 6.2, 7], "to": [3.1, 8.6, 10], "faces": faces(EY_UV)},                     # yellow diamond eyes
           {"from": [12.9, 6.2, 7], "to": [13.3, 8.6, 10], "faces": faces(EY_UV)},
           {"from": [3.9, 2.6, 10], "to": [12.1, 3.1, 19.1], "faces": faces(MO_UV)},                 # jaw line
           {"from": [4.6, 1.2, 16.5], "to": [5.6, 2.8, 17.5], "faces": faces(TEETH_UV)},             # fangs
           {"from": [10.4, 1.2, 16.5], "to": [11.4, 2.8, 17.5], "faces": faces(TEETH_UV)},
           {"from": [7.5, 2, 19], "to": [8.5, 2.6, 23.5], "faces": faces(TONGUE_UV)},                # forked tongue
           {"from": [6.4, 2, 23], "to": [7.6, 2.6, 25.5], "faces": faces(TONGUE_UV)},
           {"from": [8.4, 2, 23], "to": [9.6, 2.6, 25.5], "faces": faces(TONGUE_UV)},
           # the mane: a wild white crest swept back over the neck, with spikes
           {"from": [2, 8.5, -4], "to": [14, 12, 8], "faces": faces(HA_UV)},
           {"from": [3, 6, -9], "to": [13, 11, -3], "faces": faces(HAIR2_UV)},
           {"from": [3.5, 11, 1], "to": [6, 17, 4], "rotation": _rx(-22.5, [5, 11, 2]), "faces": faces(HA_UV)},
           {"from": [6.8, 11, 2], "to": [9.2, 19, 5], "rotation": _rx(-22.5, [8, 11, 3]), "faces": faces(HA_UV)},
           {"from": [10, 11, 1], "to": [12.5, 17, 4], "rotation": _rx(-22.5, [11, 11, 2]), "faces": faces(HA_UV)},
           {"from": [5, 10, -6], "to": [11, 15, -2], "rotation": _rx(22.5, [8, 10, -4]), "faces": faces(HA_UV)}]
    for x0, x1 in ((0.2, 2.7), (13.3, 15.8)):                                                       # side locks tied with beads
        els += [{"from": [x0, 2, 3], "to": [x1, 9, 6.5], "faces": faces(HA_UV)},
                {"from": [x0 - 0.4, 1, 3.5], "to": [x1 + 0.4, 2.8, 6], "faces": faces(BD_UV)},
                {"from": [x0 + 0.4, -1.5, 3.8], "to": [x1 - 0.4, 1, 5.7], "faces": faces(HA_UV)}]                # short tip below the bead
    return {"textures": {"0": "slf:item/ravenous_snake", "particle": "slf:item/ravenous_snake"}, "elements": els}


def snake_body_model():
    return {"textures": {"0": "slf:item/ravenous_snake", "particle": "slf:item/ravenous_snake"},
            "elements": [{"from": [3, 1, 1], "to": [13, 9.5, 15], "faces": snake_faces()}]}


def snake_tail_model():
    """Tapering tail ending in a white plume (the lock that opens like a flower), pointing along -z."""
    return {"textures": {"0": "slf:item/ravenous_snake", "particle": "slf:item/ravenous_snake"},
            "elements": [{"from": [4, 2, 4], "to": [12, 8.5, 16], "faces": snake_faces()},
                         {"from": [5.5, 3, -2], "to": [10.5, 7.5, 4], "faces": snake_faces()},
                         {"from": [6.5, 3.5, -6], "to": [9.5, 6.5, -2], "faces": snake_faces()},
                         {"from": [5, 2.5, -12], "to": [11, 8.5, -6], "faces": faces(HA_UV)},           # the white plume
                         {"from": [4, 6, -15], "to": [6.5, 12, -9], "rotation": _rx(22.5, [5, 7, -10]), "faces": faces(HA_UV)},
                         {"from": [9.5, 6, -15], "to": [12, 12, -9], "rotation": _rx(22.5, [11, 7, -10]), "faces": faces(HA_UV)},
                         {"from": [6.8, 7, -16], "to": [9.2, 13, -10], "rotation": _rx(22.5, [8, 8, -11]), "faces": faces(HAIR2_UV)},
                         {"from": [6.5, 0.5, -15], "to": [9.5, 3.5, -10], "rotation": _rx(-22.5, [8, 3, -11]), "faces": faces(HA_UV)}]}


def item_icon(name, draw):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); draw(im.load()); save_png(im, RP / "textures" / "item" / f"{name}.png")
    return {"parent": "minecraft:item/generated", "textures": {"layer0": f"slf:item/{name}"}}


def draw_scale(px):
    for x in range(3, 13):
        for y in range(3, 13):
            px[x, y] = (SN_D if x in (3, 12) or y in (3, 12) else SN_L if x + y < 12 else SN) + (255,)


def draw_hair(px):
    for y in range(1, 15):
        for x in range(6 + (y > 8), 10 - (y > 11)):
            px[x + (y // 5) - 1, y] = (HAIR_D if (x + y) % 3 == 0 else HAIR) + (255,)
    for x in range(6, 10):
        for y in (5, 6): px[x, y] = BEAD + (255,)


# ---------------------------------------------------------------- the Mud Digger (design doc V9, Diremarsh area boss)
# "A large chimera with the head, tail, and dorsal fins of a great white shark, the body and limbs of a mole with abnormally
# long legs and webbed feet, and a catfish's whiskers. Dark green with splotches of light green; clear cold blue eyes."
MD, MD_D, MD_L, MD_BELLY, MD_EYE, MD_TOOTH, MD_WHISK = (46, 78, 46), (32, 56, 32), (104, 150, 80), (150, 170, 130), (120, 200, 240), (236, 236, 228), (24, 30, 24)
MD_SKIN, MD_BELLY_UV, MD_EYE_UV, MD_TEETH_UV, MD_WHISK_UV = (0, 0, 8, 8), (8, 0, 16, 8), (0, 8, 4, 12), (8, 8, 12, 12), (12, 8, 16, 12)


def digger_texture():
    im = Image.new("RGBA", (32, 32), MD + (255,)); px = im.load()
    def put(x, y, c): px[x, y] = c + (255,)
    for x in range(16):
        for y in range(16):
            if (x * 5 + y * 3) % 13 < 3 or (x - 9) ** 2 + (y - 5) ** 2 < 5: put(x, y, MD_L)          # light green splotches
            elif (x + y * 7) % 11 == 0: put(x, y, MD_D)
    for x in range(16, 32):
        for y in range(16): put(x, y, MD_BELLY)
    for x in range(8):
        for y in range(16, 24): put(x, y, MD_EYE if 2 <= x <= 5 and 18 <= y <= 21 else MD_D)
    for x in range(16, 24):
        for y in range(16, 24): put(x, y, MD_TOOTH if (x + (y > 19)) % 2 else (90, 30, 30))
    for x in range(24, 32):
        for y in range(16, 24): put(x, y, MD_WHISK)
    return im


def digger_model():
    """Snout along +z (turned 180 degrees by the item display, like the snake). About 16 x 15 x 30 units before scaling."""
    S, B = MD_SKIN, MD_BELLY_UV
    def box(f, t, uv=S, rot=None, down=None):
        e = {"from": f, "to": t, "faces": faces(uv)}
        if down: e["faces"]["down"] = {"uv": list(down), "texture": "#0"}
        if rot: e["rotation"] = rot
        return e
    els = [box([3, 6, 1], [13, 12, 13], down=B),                                      # mole body
           box([3.5, 6.5, 13], [12.5, 12, 20], down=B),                               # shark head
           box([5, 6.5, 20], [11, 10.5, 24], down=B),                                 # snout
           box([5.2, 6, 19.5], [10.8, 7, 23.5], MD_TEETH_UV),                         # jaw full of teeth
           box([3.2, 9.5, 16.5], [3.5, 11, 18.5], MD_EYE_UV), box([12.5, 9.5, 16.5], [12.8, 11, 18.5], MD_EYE_UV),   # cold blue eyes
           box([4.5, 7.5, 22], [5, 8, 29], MD_WHISK_UV), box([11, 7.5, 22], [11.5, 8, 29], MD_WHISK_UV),             # catfish whiskers
           box([7.5, 12, 4], [8.5, 17, 10], rot={"angle": -22.5, "axis": "x", "origin": [8, 12, 7]}),               # dorsal fin
           box([6, 7, -5], [10, 11, 1]),                                               # tail
           box([7.5, 5, -10], [8.5, 15, -4], rot={"angle": 22.5, "axis": "x", "origin": [8, 10, -5]})]              # shark tail fin
    for lx in (3, 11):                                                                # long mole legs on webbed feet
        for lz in (2.5, 9.5):
            els += [box([lx, 0.5, lz], [lx + 2, 6.5, lz + 2]), box([lx - 0.75, 0, lz - 1.25], [lx + 2.75, 0.5, lz + 3], MD_BELLY_UV)]
    return {"textures": {"0": "slf:item/mud_digger", "particle": "slf:item/mud_digger"}, "elements": els}


def draw_tooth(px):
    for y in range(2, 14):
        w_ = max(1, (14 - y) // 3)
        for x in range(8 - w_, 8 + w_): px[x, y] = (MD_TOOTH if x > 6 else (200, 200, 190)) + (255,)


def draw_fang(px):
    """Ravenous Fang (貪食の牙): a long curved ivory fang with a dark root."""
    for y in range(1, 15):
        w_ = max(1, (15 - y) // 4)
        cx = 6 + (y * y) // 40
        for x in range(cx - w_, cx + w_ + 1):
            if 0 <= x < 16: px[x, y] = ((90, 70, 60) if y < 3 else (236, 230, 210) if x < cx else (200, 192, 170)) + (255,)


def draw_neckband(px):
    """Rabbit Neckband (兎の首巻布): a red cloth scarf, looped, with a hanging tail."""
    RED, DARK, LIGHT = (178, 34, 40), (120, 20, 26), (214, 70, 70)
    for x in range(2, 14):
        for y in range(4, 8): px[x, y] = (DARK if y == 7 or x in (2, 13) else LIGHT if y == 4 else RED) + (255,)
    for y in range(8, 15):
        for x in range(9, 12): px[x, y] = (DARK if x == 11 or y == 14 else RED) + (255,)


def draw_hide(px):
    for x in range(2, 14):
        for y in range(3, 13):
            px[x, y] = (MD_L if (x * 5 + y * 3) % 13 < 3 else MD_D if x in (2, 13) or y in (3, 12) else MD) + (255,)


def draw_purse(px):
    """Mahni Purse: a tied brown pouch with a gold coin peeking out."""
    for y in range(5, 15):
        half = 3 + min(y - 5, 14 - y, 2)
        for x in range(8 - half, 8 + half): px[x, y] = ((122, 82, 46) if (x + y) % 5 else (98, 64, 34)) + (255,)
    for x in range(6, 10): px[x, 5] = (70, 46, 24, 255)                       # drawstring
    for x in range(7, 11):
        for y in range(1, 5):
            if (x - 8.5) ** 2 + (y - 2.5) ** 2 <= 3: px[x, y] = ((240, 200, 70) if x < 10 else (200, 160, 40)) + (255,)


def draw_herb(px):
    """Wild Herb: a small green sprig with three leaves."""
    G, GD = (90, 160, 60), (56, 112, 40)
    for y in range(5, 15): px[8, y] = GD + (255,)
    for cx, cy in ((5, 6), (11, 7), (7, 3), (10, 11), (5, 11)):
        for x in range(cx - 2, cx + 2):
            for y in range(cy - 1, cy + 2):
                if 0 <= x < 16 and 0 <= y < 16: px[x, y] = (G if (x + y) % 3 else GD) + (255,)


def draw_package(px):
    """Sealed Beef Package: a paper-wrapped parcel tied with string, a red wax seal."""
    for x in range(2, 14):
        for y in range(4, 13): px[x, y] = ((214, 196, 160) if (x + y) % 6 else (190, 170, 130)) + (255,)
    for x in range(2, 14): px[x, 8] = (120, 90, 50, 255)
    for y in range(4, 13): px[8, y] = (120, 90, 50, 255)
    for x, y in ((7, 7), (8, 7), (9, 7), (7, 8), (9, 8), (7, 9), (8, 9), (9, 9)): px[x, y] = (170, 30, 30, 255)


def draw_antidote_bundle(px):
    """Antidote Bundle: three green vials tied together."""
    for vx in (4, 7, 10):
        for y in range(5, 14):
            for x in range(vx, vx + 2): px[x, y] = ((80, 190, 90) if y > 7 else (210, 230, 220)) + (255,)
        px[vx, 4] = px[vx + 1, 4] = (130, 90, 50, 255)
    for x in range(3, 13): px[x, 10] = (200, 170, 110, 255)


def draw_journal(px):
    """Tomic's Journal: a battered, mud-stained brown book."""
    for x in range(3, 13):
        for y in range(2, 14):
            px[x, y] = ((96, 64, 40) if x > 3 else (60, 40, 26)) + (255,)
    for y in range(3, 13): px[12, y] = (220, 210, 180, 255)                      # page edges
    for x, y in ((5, 9), (6, 10), (9, 4), (10, 5), (7, 12)): px[x, y] = (70, 60, 40, 255)   # mud
    for x in range(6, 10): px[x, 6] = (200, 170, 90, 255)                         # title band


def draw_vambraces(px):
    """Garren's Plated Vambraces: two iron forearm plates with gold rivets."""
    for vx in (3, 9):
        for x in range(vx, vx + 4):
            for y in range(3, 14): px[x, y] = ((180, 184, 190) if (y % 4) else (130, 134, 140)) + (255,)
        px[vx + 1, 5] = px[vx + 2, 11] = (220, 180, 60, 255)


def draw_letter(px):
    """A Sealed Letter: a folded envelope with a red wax seal."""
    for x in range(2, 14):
        for y in range(4, 12): px[x, y] = (236, 228, 204, 255)
    for i in range(6):
        px[2 + i, 4 + i] = px[13 - i, 4 + i] = (180, 170, 140, 255)
    for x, y in ((7, 9), (8, 9), (7, 10), (8, 10)): px[x, y] = (170, 30, 30, 255)


# ================================================================ full-body mobs, in the weapons pack's look
# Chunky cuboids, one flat colour per material, three tones by face (top lit, sides mid, underside and back dark): the
# scheme of weapons/tools/mp.py, kept separate here because the weapons pack is standalone. A model is a list of boxes
# B(x0, y0, z0, w, h, d, material, rot); it faces +z (the item display turns it round, like the snake and Mud Digger),
# stands on y = 0 and is centred on x = z = 8. Each model rides its invisible vanilla mob: see mob/body/*.mcfunction.
MOB_MATS = {
    "fur":     (170, 158, 150), "fur_d":  (134, 122, 118), "white":  (240, 236, 228), "pink":   (224, 160, 160),
    "eye_red": (196, 30, 44),   "pupil":  (40, 10, 16),    "glint":  (255, 244, 244), "scarf":  (146, 40, 56),
    "scarf_d": (104, 26, 44),   "grip":   (70, 40, 40),    "blade":  (190, 36, 44),   "blade_l": (236, 96, 84),
    "teal":    (40, 132, 120),  "teal_d": (24, 96, 92),    "teal_l": (110, 204, 180), "cream":  (206, 214, 170),
    "eye_y":   (236, 226, 150), "lid":    (60, 70, 60),    "mud":    (98, 78, 58),    "mud_d":  (70, 54, 42),
}
MOB_TONES = {"lit": 1.1, "mid": 0.94, "dark": 0.76}
MOB_FACE_TONE = {"up": "lit", "south": "mid", "east": "mid", "west": "mid", "north": "dark", "down": "dark"}


def mob_atlas():
    """256x256, a 16x16 px tile per (material, tone), filled row by row (see _mob_tile)."""
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); px = im.load()
    for r, col in enumerate(MOB_MATS.values()):
        for c, k in enumerate(MOB_TONES.values()):
            shade = tuple(min(255, int(v * k)) for v in col) + (255,)
            tx, ty = _mob_tile(r, c)
            for x in range(16):
                for y in range(16): px[tx * 16 + x, ty * 16 + y] = shade
    return im


def _mob_tile(mat, tone):
    i = mat * len(MOB_TONES) + tone
    return i % 16, i // 16


def B(x0, y0, z0, w, h, d, m, rot=None):
    """One box. rot = (axis, angle, pivot) turns it about one axis."""
    r = list(MOB_MATS).index(m)
    fs = {}
    for f, tone in MOB_FACE_TONE.items():
        c = list(MOB_TONES).index(tone)
        tx, ty = _mob_tile(r, c)
        fs[f] = {"uv": [tx + 0.25, ty + 0.25, tx + 0.75, ty + 0.75], "texture": "#0"}
    e = {"from": [round(x0, 3), round(y0, 3), round(z0, 3)], "to": [round(x0 + w, 3), round(y0 + h, 3), round(z0 + d, 3)], "faces": fs}
    if rot: e["rotation"] = {"angle": rot[1], "axis": rot[0], "origin": [round(v, 3) for v in rot[2]]}
    return e


def mob_model(els):
    for e in els: assert all(-16 <= v <= 32 for v in e["from"] + e["to"]), e
    return {"credit": "SLF.Mine mobs", "texture_size": [256, 256],
            "textures": {"0": "slf:item/mob_atlas", "particle": "slf:item/mob_atlas"}, "elements": els}


def vorpal_bunny_model(leap=False):
    """After the anime design: a warm-grey rabbit standing upright, white paws and feet, long ears with pink insides, big red
    eyes, a maroon scarf trailing behind, a crimson knife in its right paw. leap = the pose while it is off the ground."""
    leg = 55 if leap else 0          # legs kicked back
    ear = -50 if leap else -8        # ears swept back
    els = [B(4, 4, 4.8, 8, 4.6, 6, "fur"), B(4.8, 8.6, 5.3, 6.4, 4.2, 5, "fur"),                  # pear-shaped body
           B(5.4, 4.6, 10.6, 5.2, 5.6, 0.5, "white"),                                           # pale belly
           B(6.4, 4.6, 2.6, 3.2, 3.2, 2.6, "white"),                                            # tail
           B(4, 13.4, 4.4, 8, 6.4, 7, "fur"),                                                   # head
           B(6, 13.8, 11.2, 4, 2.6, 1, "white"), B(7.4, 15.8, 12, 1.2, 0.9, 0.5, "pink"),       # muzzle, nose
           B(4.2, 12, 4.4, 7.6, 2.4, 6.6, "scarf"), B(3.8, 12.4, 6, 8.4, 1.6, 3.4, "scarf_d")]  # scarf round the neck
    for x in (4.3, 9.6):                                                                        # eyes
        els += [B(x, 15.4, 11.2, 2.1, 2.6, 0.5, "eye_red"), B(x + 0.55, 15.9, 11.5, 1, 1.5, 0.4, "pupil"),
                B(x + 0.3, 17.1, 11.6, 0.7, 0.6, 0.4, "glint")]
    for x, lean in ((4.5, 12), (9.3, -24)):                                                     # ears: one up, one cocked out
        px = x + 1.1
        els += [B(x, 19.2, 6.6, 2.2, 8.5, 1.3, "fur", ("x", ear, [px, 19.6, 7.2])) if leap else B(x, 19.2, 6.6, 2.2, 8.5, 1.3, "fur", ("z", lean, [px, 19.6, 7.2])),
                B(x + 0.45, 20.2, 7.8, 1.3, 6.4, 0.3, "pink", ("x", ear, [px, 19.6, 7.2])) if leap else B(x + 0.45, 20.2, 7.8, 1.3, 6.4, 0.3, "pink", ("z", lean, [px, 19.6, 7.2]))]
    for x in (4.2, 8.6):                                                                        # thighs and long white feet
        hip = [x + 1.6, 4.6, 7.5]
        els += [B(x, 1.4, 5.6, 3.2, 3.6, 4.4, "fur_d", ("x", leg, hip)), B(x + 0.2, 0, 6.6, 2.8, 1.5, 5.6, "white", ("x", leg, hip))]
    # left arm (its own left = +x): tucked against the chest, white paw
    els += [B(11, 8.4, 7.4, 1.6, 3.6, 1.8, "fur", ("x", -35 if not leap else -70, [11.8, 11.6, 8.2])),
            B(11, 7.2, 7.6, 1.6, 1.3, 1.9, "white", ("x", -35 if not leap else -70, [11.8, 11.6, 8.2]))]
    # right arm (-x) held out and down, with the knife: dark wrapped grip, crimson blade pointing forward and down
    a = -30 if not leap else -75; sh = [4.2, 11.6, 8.2]
    els += [B(3.4, 7.6, 7.4, 1.6, 4.4, 1.8, "fur", ("x", a, sh)), B(3.4, 6.4, 7.6, 1.6, 1.3, 1.9, "white", ("x", a, sh)),
            B(3.7, 5.6, 6.2, 1, 1, 3.6, "grip", ("x", a, sh)), B(3.6, 5.4, 9.6, 1.2, 1.4, 0.6, "pupil", ("x", a, sh)),
            B(3.9, 5.2, 10.2, 0.6, 1.8, 6.5, "blade", ("x", a, sh)), B(3.9, 5.2, 10.2, 0.65, 0.6, 6.5, "blade_l", ("x", a, sh)),
            B(3.9, 5.6, 16.7, 0.6, 1, 1.4, "blade", ("x", a, sh))]
    # the scarf's tail streaming out behind
    drop = 0 if leap else 1.3                                                                   # hangs in steps when standing
    els += [B(9.4, 11.8, -1, 3.2, 2.4, 6, "scarf"), B(9.8, 11.8 - drop, -6.6, 2.6, 2.2, 6, "scarf_d"),
            B(10.2, 11.9 - 2 * drop, -11.2, 1.8, 1.7, 5, "scarf")]
    return mob_model(els)


def mud_frog_model(leap=False):
    """After the anime shot: a squat, glossy teal frog, a cream band running through sleepy pale-yellow eyes and round its
    sides, cream belly and lip, mud smeared over its back. leap = hind legs stretched out (also its swimming pose)."""
    els = [B(2.5, 1, 2, 11, 7.2, 11, "teal"), B(3.5, 8.2, 3, 9, 1.8, 9, "teal"),                # body and domed back
           B(3, 1, 13, 10, 3.6, 1.4, "teal"), B(3.4, 4.6, 13, 9.2, 2.4, 1, "teal"),            # face
           B(3, 0.4, 2.6, 10, 0.6, 11.4, "cream"),                                             # belly
           B(3.2, 2.6, 14.3, 9.6, 0.5, 0.25, "cream"),                                         # lip line
           B(2.2, 4.7, 8.6, 11.6, 1.3, 5.6, "cream"),                                          # the band through the eyes
           B(6.9, 6.6, 14, 0.5, 0.4, 0.2, "teal_d"), B(8.6, 6.6, 14, 0.5, 0.4, 0.2, "teal_d"), # nostrils
           B(4.2, 10, 8.6, 2.8, 0.3, 1.2, "teal_l"), B(10.4, 9.2, 5, 1.2, 0.4, 2.4, "teal_l"), # glossy highlights
           B(4.6, 9.9, 3.6, 3.6, 0.6, 3, "mud"), B(8.6, 9.9, 6.4, 2.6, 0.5, 2.8, "mud_d"),      # mud on its back
           B(2.2, 6, 3, 0.5, 2.2, 3.4, "mud"), B(13.3, 5.4, 6, 0.5, 2.6, 2.6, "mud_d"), B(6, 8.1, 1.7, 4, 1.4, 0.5, "mud")]
    for x in (1.3, 12.3):                                                                       # bulging eyes, half shut
        els += [B(x, 4.4, 10.6, 2.4, 2.6, 2.8, "eye_y"), B(x - 0.1, 6, 10.5, 2.6, 1.1, 3, "teal_d"),
                B(x - 0.1, 5.2, 10.9, 2.6, 0.5, 2.6, "lid")]
    for x in (0.9, 12.7):
        if leap:                                                                                # hind legs trailing, front legs reaching
            els += [B(x, 1.6, -4.5, 2.4, 2.4, 8, "teal_d"), B(x - 0.2, 1.2, -8.5, 2.8, 1, 4.4, "teal"),
                    B(x + 0.6, 1.2, 12.6, 1.8, 1.8, 4.2, "teal")]
        else:                                                                                   # folded hind legs, planted front feet
            els += [B(x, 0.6, 1.6, 2.4, 4.6, 6.2, "teal_d"), B(x - 0.4, 0, 5.4, 2.8, 1, 4.6, "teal"),
                    B(x + 0.6, 0, 11, 1.8, 3.6, 2.2, "teal"), B(x + 0.3, 0, 12.4, 2.4, 0.8, 2.6, "teal_d")]
    return mob_model(els)


# ---------------------------------------------------------------- the Colossi's drops (from the series)
def tome(cover, cover_d, trim, emblem):
    """A Tome of Truth (世界の真理書): a thick bound volume, cover colour per edition, gold trim, an emblem on the front.
    emblem: [(x, y, colour)]."""
    def draw(px):
        for y in range(2, 15):
            for x in range(3, 13):
                c = cover_d if x == 3 or y == 14 else trim if x == 4 or y in (2, 13) else cover
                px[x, y] = c + (255,)
        for y in range(3, 14): px[13, y] = (236, 228, 200, 255)                     # page edges
        for y in range(4, 13, 2): px[13, y] = (200, 190, 160, 255)
        for x, y, c in emblem: px[x, y] = c + (255,)
    return draw


STEEL, GOLD, HILT = (220, 224, 232), (222, 182, 76), (40, 30, 30)
TOMBGUARD_EMBLEM = ([(11 - i, 4 + i, STEEL) for i in range(5)]                     # Wethermon's katana, on the diagonal
                    + [(6, 8, GOLD), (5, 7, GOLD), (7, 9, GOLD)] + [(5, 9, HILT), (6, 10, HILT), (5, 10, HILT)])
TEAL = (96, 220, 210)
ABYSS_EMBLEM = [(x, y, TEAL) for x, y in ((6, 7), (7, 6), (8, 6), (9, 6), (10, 7), (6, 9), (7, 10), (8, 10), (9, 10), (10, 9),
                                          (5, 8), (11, 8), (8, 8))]                     # an eye from the deep
draw_tome_tombguard = tome((112, 22, 26), (66, 10, 14), GOLD, TOMBGUARD_EMBLEM)
draw_tome_abyss = tome((22, 40, 98), (10, 20, 56), TEAL, ABYSS_EMBLEM)


def draw_inventoria_key(px):
    """Inventoria Key: an ornate golden key with a ring bow and a blue gem."""
    G, GD, GL, GEM = (226, 184, 64), (160, 118, 30), (250, 226, 130), (70, 140, 230)
    for x in range(2, 8):
        for y in range(2, 8):
            d = (x - 4.5) ** 2 + (y - 4.5) ** 2
            if 3.5 <= d <= 8: px[x, y] = (GL if x + y < 8 else G if x + y < 11 else GD) + (255,)
    px[4, 4] = px[5, 4] = px[4, 5] = px[5, 5] = GEM + (255,)
    for i in range(7, 14): px[i, i] = G + (255,); px[i - 1, i] = GD + (255,)          # the shaft, on the diagonal
    for x, y in ((11, 13), (12, 12), (10, 12), (13, 10), (12, 10)): px[x, y] = GD + (255,)   # the bit
    px[13, 11] = G + (255,)


def draw_ether_reactor(px):
    """Non-Standard Ether Reactor (Damaged): a metal canister, a cyan ether core, and a crack through it."""
    M, MD, ML, CORE, CORE_L, CRACK = (140, 146, 156), (86, 90, 100), (196, 200, 208), (40, 200, 220), (180, 250, 255), (30, 30, 36)
    for y in range(2, 15):
        for x in range(4, 12):
            px[x, y] = (MD if x in (4, 11) or y in (2, 14) else ML if x == 5 else M) + (255,)
    for y in (4, 12):
        for x in range(3, 13): px[x, y] = MD + (255,)
    for y in range(6, 11):
        for x in range(6, 10): px[x, y] = (CORE_L if (x, y) in ((7, 7), (8, 8)) else CORE) + (255,)
    for x, y in ((9, 2), (9, 3), (8, 4), (8, 5), (9, 6), (8, 7), (9, 8), (10, 9), (10, 10), (9, 11)): px[x, y] = CRACK + (255,)


def draw_brooch(px):
    """Brooch of Faraway Prayer: an oval pale-blue stone in a silver setting, a small star on it."""
    S, SD, ST, STL, STAR = (200, 204, 214), (120, 124, 138), (120, 170, 220), (176, 214, 246), (250, 250, 236)
    for x in range(2, 14):
        for y in range(3, 13):
            d = ((x - 7.5) / 5.5) ** 2 + ((y - 7.5) / 4.5) ** 2
            if d <= 1: px[x, y] = (SD if d > 0.72 and x + y > 15 else S if d > 0.6 else STL if x + y < 13 else ST) + (255,)
    for x, y in ((7, 6), (7, 7), (7, 8), (6, 7), (8, 7)): px[x, y] = STAR + (255,)
    for x in range(6, 10): px[x, 13] = SD + (255,)                                     # the pin


def draw_warning_bell(px):
    """Abyssal Warning Bell: a dark sea-blue bell, a teal glow along its lip and clapper."""
    B, BD, BL, GLOW = (36, 58, 104), (20, 32, 64), (70, 100, 160), (96, 230, 210)
    rows = {1: (7, 8), 2: (6, 9), 3: (5, 10), 4: (5, 10), 5: (5, 10), 6: (5, 10), 7: (5, 10), 8: (4, 11), 9: (3, 12), 10: (2, 13)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1): px[x, y] = (BD if x in (a, b) or y == 1 else BL if x <= a + 1 else B) + (255,)
    for x in range(2, 14): px[x, 11] = GLOW + (255,)
    px[7, 12] = px[8, 12] = px[7, 13] = px[8, 13] = GLOW + (255,)

# ---------------------------------------------------------------- the Ravenous Serpent Spear (貪食の蛇槍)
# A spear made from the Ravenous Snake: its fang for the head, with a purple venom groove; a collar of olive scales with
# a lock of its white mane for a tassel; a scale-wrapped shaft. A vanilla spear underneath (26.2), so like the vanilla
# ones it has a 16 px icon and a 32 px in-hand sprite drawn on the diagonal (head at the top left in hand, top right as an icon).
def serpent_spear(size=32):
    head, hw, wide = 11, 1, 4.6
    IVORY, IVORY_D, OUTLINE = (236, 230, 210), (196, 186, 160), (70, 60, 52)
    def draw(px):
        def put(x, y, c):
            if 0 <= x < size and 0 <= y < size: px[x, y] = c + (255,)
        for x in range(size):
            for y in range(size):
                t, sx = (x + y) / 2, x - y                                   # along the spear, across it
                if t < head:                                                 # the fang: widest near its base, curving
                    w = wide * min(1, (t + 0.5) / (head * 0.6)) * (1 if t < head - 1.5 else 0.6)
                    off = (head - t) ** 2 / (head * 9.0)
                    d = sx + off
                    if abs(d) <= w:
                        c = OUTLINE if abs(d) > w - 1 and t > 1 else IVORY if d < 0 else IVORY_D
                        if abs(d) < 0.6 and 2 < t < head - 2: c = POISON
                        put(x, y, c)
                elif t < head + 2:                    # the scale collar
                    if abs(sx) <= hw + 1: put(x, y, SN_L if sx < 0 else SN_D if abs(sx) == hw + 1 else SN)
                elif abs(sx) <= hw:                                          # the shaft, wrapped in scales
                    band = int(t) % 3
                    c = STRIPE if t > size - 2 else SN_L if sx == -hw and band != 2 else SN_D if band == 2 or sx == hw else SN
                    put(x, y, c)
        cx = head + 1                                                       # a lock of white mane hangs under the collar
        put(cx - 1, cx + 1, BEAD); put(cx - 2, cx + 1, BEAD_L)
        for k in range(1, 6):
            put(cx - 2, cx + 1 + k, HAIR if k % 2 else HAIR_D)
            put(cx - 1, cx + 1 + k, HAIR_D if k % 2 else HAIR)
    return draw


SPEAR_ICON = ["..............oI",
              "............oIIo",
              "...........oIpio",
              "..........oIpio.",
              ".........oIpio..",
              "........oIpio...",
              "........oIio....",
              "......sLSs......",
              "......LSsB......",
              ".....LSs.H......",
              "....LSs..H......",
              "...LSs...h......",
              "..LSs...........",
              ".LSs............",
              "LSs.............",
              "kk.............."]


def draw_serpent_spear_icon(px):
    """The 16 px icon, placed by hand (the drawn-on-the-diagonal version is too muddy at this size); head top right."""
    pal = {"o": (70, 60, 52), "I": (236, 230, 210), "i": (196, 186, 160), "p": POISON, "S": SN, "s": SN_D, "L": SN_L,
           "B": BEAD, "H": HAIR, "h": HAIR_D, "k": STRIPE}
    for y, row in enumerate(SPEAR_ICON):
        for x, ch in enumerate(row):
            if ch in pal: px[x, y] = pal[ch] + (255,)


def spear_in_hand():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); serpent_spear(32)(im.load())
    save_png(im, RP / "textures" / "item" / "ravenous_serpent_spear_in_hand.png")
    return {"parent": "minecraft:item/spear_in_hand", "textures": {"layer0": "slf:item/ravenous_serpent_spear_in_hand"}}


# ---------------------------------------------------------------- hurt flash
# The models a mob wears or is drawn with; each gets a "<name>_hurt" twin drawn with red copies of its textures.
HURT_MODELS = ("goblin_head", "red_hat_goblin_head", "orc_head", "ravenous_snake_head", "ravenous_snake_body", "ravenous_snake_tail",
               "mud_digger", "vorpal_bunny", "vorpal_bunny_leap", "mud_frog", "mud_frog_leap")
MOB_TEXTURES = {"goblin_head": head_texture, "orc_head": orc_texture, "ravenous_snake": snake_texture, "mud_digger": digger_texture,
                "mob_atlas": mob_atlas}


def hurt_texture(im):
    """Vanilla's hurt flash: the overlay texture is red at alpha 0xB2, and the entity shader mixes the colour 30% of the way to red."""
    out = im.copy(); px = out.load()
    for x in range(out.width):
        for y in range(out.height):
            r, g, b, a = px[x, y]
            px[x, y] = (round(r * 0.698 + 255 * 0.302), round(g * 0.698), round(b * 0.698), a)
    return out


def hurt_model(m):
    return {**m, "textures": {k: f"{v}_hurt" for k, v in m["textures"].items()}}


def main():
    (RP / "textures" / "item").mkdir(parents=True, exist_ok=True)
    save_png(axe_texture(), RP / "textures" / "item" / "goblin_axe.png")
    for name, draw in MOB_TEXTURES.items():
        im = draw()
        save_png(im, RP / "textures" / "item" / f"{name}.png")
        save_png(hurt_texture(im), RP / "textures" / "item" / f"{name}_hurt.png")
    models = {"goblin_head": head_model(False), "red_hat_goblin_head": head_model(True), "goblin_axe": axe_model(), "orc_head": orc_head_model(),
              "ravenous_snake_head": snake_head_model(), "ravenous_snake_body": snake_body_model(), "ravenous_snake_tail": snake_tail_model(),
              "devourers_scale": item_icon("devourers_scale", draw_scale), "python_white_hair": item_icon("python_white_hair", draw_hair),
              "mud_digger": digger_model(), "mud_digger_tooth": item_icon("mud_digger_tooth", draw_tooth), "digger_hide": item_icon("digger_hide", draw_hide),
              "ravenous_fang": item_icon("ravenous_fang", draw_fang), "rabbit_neckband": item_icon("rabbit_neckband", draw_neckband),
              "mahni_purse": item_icon("mahni_purse", draw_purse), "wild_herb": item_icon("wild_herb", draw_herb), "beef_package": item_icon("beef_package", draw_package), "antidote_bundle": item_icon("antidote_bundle", draw_antidote_bundle), "tomic_journal": item_icon("tomic_journal", draw_journal), "plated_vambraces": item_icon("plated_vambraces", draw_vambraces), "sealed_letter": item_icon("sealed_letter", draw_letter),
              "tome_of_truth_tombguard": item_icon("tome_of_truth_tombguard", draw_tome_tombguard), "tome_of_truth_abyss": item_icon("tome_of_truth_abyss", draw_tome_abyss),
              "inventoria_key": item_icon("inventoria_key", draw_inventoria_key), "ether_reactor": item_icon("ether_reactor", draw_ether_reactor),
              "brooch_of_faraway_prayer": item_icon("brooch_of_faraway_prayer", draw_brooch), "abyssal_warning_bell": item_icon("abyssal_warning_bell", draw_warning_bell),
              "ravenous_serpent_spear": item_icon("ravenous_serpent_spear", draw_serpent_spear_icon),
              "ravenous_serpent_spear_in_hand": spear_in_hand(),
              "vorpal_bunny": vorpal_bunny_model(), "vorpal_bunny_leap": vorpal_bunny_model(True),
              "mud_frog": mud_frog_model(), "mud_frog_leap": mud_frog_model(True)}
    (RP / "items").mkdir(parents=True, exist_ok=True)
    for name, m in models.items():
        (RP / "models" / "item" / f"{name}.json").write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")
        look = {"type": "minecraft:model", "model": f"slf:item/{name}"}
        if name in HURT_MODELS:
            (RP / "models" / "item" / f"{name}_hurt.json").write_text(json.dumps(hurt_model(m), indent=1) + "\n", encoding="utf-8", newline="\n")
            look = {"type": "minecraft:condition", "property": "minecraft:custom_model_data", "index": 0,
                    "on_true": {"type": "minecraft:model", "model": f"slf:item/{name}_hurt"}, "on_false": look}
        (RP / "items" / f"{name}.json").write_text(json.dumps({"model": look}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (RP / "items" / "ravenous_serpent_spear_in_hand.json").unlink(missing_ok=True)
    (RP / "items" / "ravenous_serpent_spear.json").write_text(json.dumps({"model": {
        "type": "minecraft:select", "property": "minecraft:display_context",
        "cases": [{"when": ["gui", "ground", "fixed", "on_shelf"], "model": {"type": "minecraft:model", "model": "slf:item/ravenous_serpent_spear"}}],
        "fallback": {"type": "minecraft:model", "model": "slf:item/ravenous_serpent_spear_in_hand"}}, "swap_animation_scale": 1.95}, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    print("wrote", ", ".join(models))


if __name__ == "__main__":
    main()
