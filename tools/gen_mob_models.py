"""
Mob look models for the resource pack: the full-body Goblin, Redcap Goblin, Orc, Vorpal Bunny and Mud Frog, the Ravenous
Snake (head, body and tail) and the Mud Digger, and icons for what they drop.

SLF mobs are vanilla creatures (a data pack can't add creature types). The full-body mobs are invisible vanilla ones with
one 3D model (an item display) riding them, placed and posed by data_pack/.../mob/body (the bosses: mob/boss). The models come from
tools/ref_models (the minecraft-model skill); every pose, or every moving part, is a model of its own
on one shared texture (POSES).

Writes into resource_pack/assets/slf: textures/item, models/item and items, and for every mob model a red "hurt" copy.

Hurt flash: the client draws vanilla's red hurt flash on a mob's own body only, not on an item display riding it. So each
mob model's item definition picks a red copy of the model while the item's custom_model_data flag 0 is on, and
data_pack/.../mob/flash turns that flag on while the mob is hurt.

Run: python tools/gen_mob_models.py
"""
import json, sys
from pathlib import Path
from PIL import Image
from png_out import save_png

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "resource_pack" / "assets" / "slf"

# ---------------------------------------------------------------- the Ravenous Snake (design doc V9, Rampant Forest area boss)
# Its body comes from tools/ref_models; these are the colours of the things it drops.
SN, SN_D, SN_L = (96, 108, 46), (52, 60, 24), (132, 146, 64)                    # olive scales
HAIR, HAIR_D = (238, 236, 242), (184, 180, 196)
BEAD = (128, 44, 32)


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
# Its body comes from tools/ref_models too.
MD, MD_D, MD_L, MD_TOOTH = (46, 78, 46), (32, 56, 32), (104, 150, 80), (236, 236, 228)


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


def draw_fin(px):
    """Arctus Regalecus Flamehair Fin: rays of red membrane like burning hair, on a strip of silver-blue scales."""
    R, RD, RL, O, S, SD = (206, 44, 48), (138, 22, 40), (238, 92, 60), (255, 170, 84), (150, 190, 214), (78, 112, 150)
    tops = (9, 6, 7, 3, 5, 1, 3, 1, 4, 2, 6, 5, 9)
    for i, top in enumerate(tops):
        for y in range(top, 13 - (i in (0, 12))): px[i + 1, y] = (O if y == top else RL if y == top + 1 else RD if i % 2 else R) + (255,)
    for x in range(2, 13): px[x, 12] = (S if x % 3 else SD) + (255,); px[x, 13] = SD + (255,)


def draw_mirror_bone(px):
    """Mirror Bone: a pale plate of skull, polished like a mirror on its face, with a chipped edge."""
    B, BD, BL, M, MD, G = (222, 220, 206), (150, 146, 142), (246, 244, 234), (120, 178, 214), (58, 92, 150), (232, 250, 255)
    rows = {1: (6, 9), 2: (4, 11), 3: (3, 12), 4: (2, 13), 5: (2, 13), 6: (2, 13), 7: (2, 13), 8: (3, 13), 9: (3, 12), 10: (4, 12), 11: (5, 11), 12: (5, 9), 13: (6, 8)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            edge = x in (a, b) or y in (1, 13) or not (rows.get(y - 1, (99, 0))[0] <= x <= rows.get(y - 1, (99, 0))[1]) or not (rows.get(y + 1, (99, 0))[0] <= x <= rows.get(y + 1, (99, 0))[1])
            inner = a + 2 <= x <= b - 2 and 3 <= y <= 11
            px[x, y] = ((BL if x + y < 11 else BD) if edge else (G if (x + y) in (11, 12) else M if x + y < 16 else MD) if inner else B) + (255,)


def draw_black_fang(px):
    """Lycagon's Fang: a curved black fang, violet light along its edge and in its root."""
    for y in range(1, 15):
        w_ = max(0, (16 - y) // 4); cx = 5 + (y * y) // 34
        for x in range(cx - w_, cx + w_ + 1):
            if 0 <= x < 16: px[x, y] = ((112, 60, 190) if y < 3 else (176, 112, 255) if x == cx - w_ else (62, 48, 92) if x < cx else (26, 20, 42)) + (255,)


BEETLE = {"k": (4, 12, 38), "d": (10, 46, 92), "m": (20, 84, 146), "l": (60, 146, 200), "h": (150, 214, 242), "a": (120, 170, 196), "b": (178, 214, 224)}


BEE = {"k": (34, 28, 34), "w": (240, 244, 236), "s": (168, 190, 190), "y": (232, 206, 82), "h": (250, 238, 160), "g": (166, 134, 44), "l": (214, 226, 230), "m": (150, 170, 182), "d": (96, 114, 130), "o": (222, 108, 48), "r": (146, 54, 28)}


def draw_rows(rows, pal=BEETLE):
    def draw(px):
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != ".": px[x, y] = pal[c] + (255,)
    return draw


# Quad Beetle Horn: the forked end of the great horn, broken off below
draw_beetle_horn = draw_rows(["................", "..k..........k..", "..kk........kk..", "..khk......kmk..", "...khk....kmk...", "...khmk..kmdk...", "...khlmkkmmdk...", "....khlmmmdk....", "....khlmmmdk....", ".....khlmdk.....", ".....khlmdk.....", ".....khmmdk.....", "......khmddk....", "......kmkmdk....", ".......k.kk.....", "................"])
# Empire Bee: pollen hair
draw_bee_pollen_hair = draw_rows(["................", "....k..k..k.....", "...kwkkwkkwk....", "..kwwykwwkywk...", "...kwwwwywwwwk..", "..kwywwwwwwykk..", ".kwwwwywwwwwwk..", "..kwwwwwwywwk...", ".kwywwwwwwwwwk..", "..kwwwywwwyywk..", "..kkwwwwwwwwk...", "...kwwwywwwyk...", "....kswwswsk....", ".....kskksk.....", "......k..k......", "................"], BEE)
# Empire Bee: stinger
draw_bee_stinger = draw_rows(["................", "............kk..", "...........klk..", "..........kldk..", ".........kldk...", "......k.klmdk...", ".....klkllmk....", "......klllmdk...", ".....klllmdkmk..", "....kklllmdkkk..", "...klklmmdk.....", "...kkllmddk.....", "....klmmdk......", "....kddkk.......", ".....kk.........", "................"], BEE)
# Empire Bee: mandible
draw_bee_mandible = draw_rows(["................", "......kkkkk.....", "....kkhhhyyk....", "...khhyyyyggk...", "..khyyyyggkk....", "..khyyggkk......", ".khyygkk........", ".khyygkykk......", ".khyyyyygk......", ".khyyygkk.......", "..khyygk........", "..khyyggk.......", "...khyyggkk.....", "....kkyyygggk...", "......kkkkkk....", "................"], BEE)
# Empire Bee: queen stinger
draw_bee_queen_stinger = draw_rows(["..............k.", ".............klk", "............klk.", "..........kkldk.", ".........klkldk.", ".........kllmk..", ".......kkllmdk..", ".......kkllmdk..", "......kllmmdk...", ".....kollmdkk...", "....koooomdk....", "...kyyooorrk....", "..koyyyorrk.....", "..kooyyyrk......", "...kroork.......", "....kkkk........"], BEE)
# Crystal Scorpion: facets of crystal, each a polygon in one shade; whatever touches them from outside becomes the dark outline
CRYSTAL = {"k": (22, 44, 84), "d": (58, 108, 172), "m": (110, 166, 218), "l": (176, 216, 246), "h": (228, 244, 255), "w": (255, 255, 255)}


def draw_facets(*facets, pal=None):
    def draw(px):
        on = {}
        for shade, *pts in facets:
            for y in range(16):
                for x in range(16):
                    c, a, b = False, x + .5, y + .5
                    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                        if (y0 > b) != (y1 > b) and a < (x1 - x0) * (b - y0) / (y1 - y0) + x0: c = not c
                    if c: on[x, y] = shade
        for (x, y) in list(on):
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in on and 0 <= q[0] < 16 and 0 <= q[1] < 16: px[q] = (pal or CRYSTAL)["k"] + (255,)
        for q, shade in on.items(): px[q] = (pal or CRYSTAL)[shade] + (255,)
    return draw


draw_crystal_carapace = draw_facets(("l", (2, 4), (8, 1), (8, 8), (4, 10)), ("m", (8, 1), (14, 4), (12, 10), (8, 8)), ("d", (4, 10), (8, 8), (12, 10), (8, 15)), ("h", (3, 4.5), (8, 2), (8, 4), (4, 6.5)), ("w", (5, 4), (7, 3), (6, 7), (5, 7)), ("m", (4, 10), (8, 8), (8, 15)))
draw_crystal_pincer = draw_facets(("l", (4, 15), (2, 8), (5, 3), (12, 1), (8, 5), (6, 9)), ("m", (4, 15), (6, 9), (8, 5), (12, 1), (9, 7), (7, 11)), ("h", (3, 8), (6, 3.5), (9, 2.5), (5, 7), (4, 11)), ("m", (8, 14), (9, 9), (13, 4), (14, 7), (12, 11)), ("d", (8, 14), (12, 9), (14, 6), (12, 11)))
draw_crystal_leg = draw_facets(("m", (4, 7), (13, 3), (14, 6), (6, 10)), ("l", (4, 7), (13, 3), (13, 4.4), (5, 8.4)), ("l", (2, 15), (3, 7), (7, 8), (5, 12)), ("h", (2.4, 14), (3, 7), (5, 8), (4, 11)), ("w", (3, 8), (2, 1), (4, 3), (6.4, 7.6)), ("m", (4.4, 7.8), (3.6, 3), (6.4, 7.6)))
draw_crystal_claw = draw_facets(("l", (3, 2), (8, 1), (12, 5), (13, 9), (10, 15), (9, 10), (7, 7)), ("h", (4, 2.4), (8, 1.6), (11, 5), (10, 8), (7, 4.6)), ("d", (3, 2), (7, 7), (9, 10), (10, 15), (10, 9), (8, 5)), ("w", (6, 2), (8, 2), (9, 4), (8, 4)))
draw_crystal_stinger = draw_facets(("m", (14, 2), (13, 7), (8, 11), (2, 15), (7, 7), (9, 3)), ("l", (14, 2), (9, 3), (7, 7), (2, 15), (8, 9)), ("h", (12, 3), (9, 4), (7.6, 7), (5, 11), (9, 7)), ("w", (12, 3), (10, 3.6), (9, 6)), ("d", (13, 7), (8, 11), (2, 15), (9, 9)), ("l", (6, 2), (10, 3), (8, 5.4)), ("m", (15, 9), (12.6, 6), (11, 8.6)))
# Golden Scorpion: the same in amber
AMBER = {"k": (62, 20, 4), "d": (150, 62, 6), "m": (208, 118, 12), "l": (244, 184, 32), "h": (255, 226, 104), "w": (255, 251, 226)}
draw_gleaming_crystal_stinger = draw_facets(("l", (2, 3), (6, 1), (11, 3), (9, 8), (4, 8)), ("m", (4, 8), (9, 8), (13, 14), (8, 11)), ("h", (6, 1), (11, 3), (12, 8), (14, 15), (9, 8)), ("d", (3, 5), (6, 6), (7, 10), (4, 8)), ("w", (6, 2), (9, 3), (8, 5), (6, 4)), ("d", (9, 9), (12, 12), (10, 12)), pal=AMBER)
draw_reaping_crystal_claw = draw_facets(("l", (1, 14), (1, 8), (4, 3), (10, 1), (15, 3), (9, 5), (6, 9), (4, 14)), ("m", (4, 14), (6, 9), (9, 5), (15, 3), (10, 7), (7, 12)), ("h", (2, 8), (5, 3.6), (10, 1.6), (6, 5), (3, 10)), ("d", (3, 11), (5, 9), (5, 13)), ("m", (8, 15), (9, 11), (14, 8), (12, 13)), ("w", (5, 4), (8, 2), (7, 4)), pal=AMBER)
draw_darkening_crystal_shell = draw_facets(("l", (1, 5), (8, 1), (8, 9), (3, 11)), ("m", (8, 1), (15, 5), (13, 11), (8, 9)), ("d", (3, 11), (8, 9), (13, 11), (8, 15)), ("h", (2, 5.4), (8, 2), (8, 4.6), (3, 8)), ("d", (10, 4), (13, 6), (11, 9)), ("w", (5, 4.4), (8, 2.6), (7, 5)), ("m", (3, 11), (8, 9), (8, 15)), pal=AMBER)
draw_whipping_crystal_tail = draw_facets(("l", (1, 15), (2, 10), (6, 10), (5, 14)), ("m", (4, 10), (3, 6), (7, 5), (8, 9)), ("l", (6, 6), (7, 2), (11, 2), (10, 6)), ("m", (10, 5), (11, 1), (15, 3), (13, 7)), ("h", (2, 14), (2.6, 10.6), (4, 10.6), (3.4, 14)), ("h", (7, 5), (7.6, 2.6), (9.4, 2.6), (9, 5)), ("d", (5, 9), (5, 6), (7, 7)), ("w", (12, 2), (14, 3), (12.4, 4)), pal=AMBER)
draw_crystal_lifecore = draw_facets(("m", (8, 1), (13, 5), (13, 11), (8, 15), (3, 11), (3, 5)), ("l", (8, 1), (13, 5), (8, 8), (3, 5)), ("d", (3, 11), (8, 8), (13, 11), (8, 15)), ("h", (8, 4), (11, 7), (8, 12), (5, 7)), ("w", (8, 5.4), (9.6, 7.4), (8, 10), (6.4, 7.4)), pal=AMBER)
# The Humming Lich's: a splinter of bone with the miasma still in its cracks
GRUDGE = {"k": (34, 20, 44), "d": (120, 104, 120), "m": (178, 166, 168), "l": (222, 214, 206), "h": (250, 246, 234), "w": (188, 92, 236)}
draw_grudge_bone_shard = draw_facets(("l", (2, 15), (3, 9), (8, 3), (14, 1), (10, 7), (6, 13)), ("m", (6, 13), (10, 7), (14, 1), (13, 6), (9, 12)), ("h", (3, 13), (4, 9), (9, 4), (12, 2.4), (7, 8)), ("d", (9, 12), (13, 6), (14, 9), (11, 13)), ("w", (5, 12), (7, 8), (8, 8.6), (6.4, 11)), ("w", (8.6, 6.6), (11, 4), (10, 7)), pal=GRUDGE)
# Mandible: a crescent with a tooth inside
draw_mandible = draw_rows(["................", "......kkkk......", "....kkhhlmkk....", "...khhllmmmdk...", "..khlmmmmkkkk...", "..khlmmkk.......", ".khlmmk.........", ".khlmdkkk.......", ".khlmmmdk.......", ".khlmmdk........", ".kklmmdk........", "..klmmddk.......", "..kkmmmddkk.....", "...kkmmmdddkk...", "....kkkmmddkkk..", ".......kkkkk...."])
# Elytron: a clear wing with dark veins
draw_elytron = draw_rows(["................", "...........kkk..", ".........kkbbak.", ".......kkbbabak.", "......kbbbabbak.", ".....kbbbabbbak.", "....kbbbabbakk..", "...kbbbabbakbk..", "...kbbabbakbak..", "..kbbabbakbak...", "..kbabbakbak....", "..kabbakbak.....", ".kdbbakaak......", ".kdkaakkk.......", ".kdkkk..........", "..kk............"])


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


# ================================================================ full-body mobs, made from reference art
# The Vorpal Bunny and the Mud Frog are designed in tools/ref_models/<name>.json and baked with the minecraft-model skill
# (.claude/skills/minecraft-model): change them there, never here. Each model faces +z (the item display turns it round,
# like the snake and Mud Digger), stands on y = 0 and is centred on x = z = 8; it rides its invisible vanilla mob
# (mob/body/*.mcfunction). <name>_leap is the same mob in the air, on the same texture.
BAKED = Path(__file__).resolve().parent / "ref_models" / "baked"


def baked_model(name): return json.loads((BAKED / f"{name}.json").read_text(encoding="utf-8"))
def baked_texture(name): return Image.open(BAKED / f"{name}.png").convert("RGBA")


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
# A spear made from the Ravenous Snake: its fang for the blade, its head for the socket, its mane and bead below. A vanilla
# spear underneath (26.2), held in the vanilla spear pose. Designed in tools/ref_models/ravenous_serpent_spear.json and
# baked with the minecraft-model skill; change it there, never here.
def goblin_axe_in_hand():
    """The Goblin Hand Axe players can win: the same axe the goblin's model holds."""
    save_png(baked_texture("goblin_axe"), RP / "textures" / "item" / "goblin_axe_in_hand.png")
    save_png(baked_texture("goblin_axe_icon"), RP / "textures" / "item" / "goblin_axe.png")
    return baked_model("goblin_axe")


def spear_icon():
    save_png(baked_texture("ravenous_serpent_spear_icon"), RP / "textures" / "item" / "ravenous_serpent_spear.png")
    return {"parent": "minecraft:item/generated", "textures": {"layer0": "slf:item/ravenous_serpent_spear"}}


def spear_in_hand():
    save_png(baked_texture("ravenous_serpent_spear"), RP / "textures" / "item" / "ravenous_serpent_spear_in_hand.png")
    return baked_model("ravenous_serpent_spear")


# ---------------------------------------------------------------- the Solo Killer's Trophy
# The Mud Digger's head on a wooden shield, for whoever beat it alone: hung in an item frame it looks out from the wall. Its
# head and jaw are the boss's own (tools/ref_models/mud_digger.json); the shield is drawn here. The icon is a picture of the same shape.
PLAQUE = [(1, 19), (-1, 17), (-2, 3), (-1, 1), (1, -1), (4, -3), (6, -4)]          # each step: left edge, and how far down it goes (from y 21)
WOOD, GOLD = ("#38262b", "#5a3a30", "#83573a", "#ad7c4c", "#d3a86c"), ("#5e2f1c", "#a65f1f", "#e09a2b", "#f8cd4e", "#fff2a6")


def plaque():
    """(elements, texture) of the shield: wood with a gold rim, two pixels a unit."""
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    im = Image.new("RGBA", (64, 64)); px = im.load(); top, els = 21, []
    left = {}                                                                     # row (half units, from the top) -> left edge
    y = top
    for x, low in PLAQUE:
        for r in range((top - y) * 2, (top - low) * 2): left[r] = x
        y = low
    inside = lambda c, r: r in left and (left[r] + 2) * 2 <= c < (18 - left[r]) * 2         # c: half units from x -2
    for r in left:
        for c in range(40):
            if not inside(c, r): continue
            d = next(k for k in range(1, 5) if k == 4 or not all(inside(c + i, r + j) for i in range(-k, k + 1) for j in range(-k, k + 1)))
            up = not inside(c, r - 1) or not inside(c - 1, r)
            px[c, r] = rgb(GOLD[3 if up else 2] if d == 1 else GOLD[1] if d == 2 else WOOD[1] if d == 3 or c % 10 == 0 else WOOD[3] if c % 10 == 1 else WOOD[2])
    for i, h in enumerate(GOLD[:4]): px[60, i] = rgb(h)                            # the edges: plain gold
    edge = [15, 0.5, 15.25, 0.75]; y = top
    for x, low in PLAQUE:
        a, b = (x + 2) * 2 / 4, (18 - x) * 2 / 4; v0, v1 = (top - y) * 2 / 4, (top - low) * 2 / 4
        f = {"south": {"uv": [a, v0, b, v1], "texture": "#1"}, "north": {"uv": [b, v0, a, v1], "texture": "#1"}}
        els.append({"from": [x, low, 5.7], "to": [16 - x, y, 7.7], "faces": {**f, **{s: {"uv": edge, "texture": "#1"} for s in ("east", "west", "up", "down")}}}); y = low
    return els, im


def trophy():
    head, jaw = baked_model("mud_digger_head")["elements"], baked_model("mud_digger_jaw")["elements"]
    bones = json.loads((BAKED.parent / "mud_digger.json").read_text(encoding="utf-8"))["rig"]["bones"]
    at = [j - h for j, h in zip(bones["jaw"]["pivot"], bones["head"]["pivot"])]    # each part is drawn around its own joint
    def moved(e, d):
        m = lambda p: [round(a + b, 3) for a, b in zip(p, d)]
        return {**e, "from": m(e["from"]), "to": m(e["to"]), **({"rotation": {**e["rotation"], "origin": m(e["rotation"]["origin"])}} if "rotation" in e else {})}
    wood, im = plaque(); save_png(im, RP / "textures" / "item" / "solo_killers_trophy_shield.png")
    els = wood + head + [moved(e, at) for e in jaw]
    save_png(trophy_icon(els, im), RP / "textures" / "item" / "solo_killers_trophy.png")
    hand = {"thirdperson": {"rotation": [90, 180, 0], "translation": [0, 3, 1], "scale": [0.4] * 3}, "firstperson": {"rotation": [0, -20, 0], "translation": [0, 4, 0], "scale": [0.25] * 3}}
    return {"credit": "SLF.Mine", "textures": {"0": "slf:item/mud_digger", "1": "slf:item/solo_killers_trophy_shield", "particle": "slf:item/mud_digger"},
            "display": {"fixed": {"rotation": [0, 180, 0], "translation": [0, -4, -6], "scale": [1.5] * 3},
                        "ground": {"translation": [0, 3, 0], "scale": [0.5] * 3}, "head": {"translation": [0, 14, 0]},
                        **{f"{p}_{s}hand": look for p, look in hand.items() for s in ("left", "right")}}, "elements": els}


def trophy_icon(els, shield):
    """32 x 32: the model seen a little from the side, drawn four times as big, each pixel taking its commonest colour."""
    sys.path.insert(0, str(ROOT / ".claude" / "skills" / "minecraft-model" / "scripts")); import sheet
    skin = baked_texture("mud_digger"); both = Image.new("RGBA", (skin.width * 2, skin.height)); both.paste(skin, (0, 0)); both.paste(shield.resize((skin.width, skin.height), Image.NEAREST), (skin.width, 0))
    def side(f): u0, v0, u1, v1 = f["uv"]; k = 8 if f["texture"] == "#1" else 0; return {**f, "uv": [u0 / 2 + k, v0, u1 / 2 + k, v1]}
    key = (1, 254, 1); big = sheet.render([{**e, "faces": {n: side(f) for n, f in e["faces"].items()}} for e in els], both, -30, 10, scale=4.2, size=(128, 128), bg=key)
    out = Image.new("RGBA", (32, 32)); px = out.load()
    for y in range(32):
        for x in range(32):
            c = [p for p in (big.getpixel((x * 4 + i, y * 4 + j)) for j in range(4) for i in range(4)) if p != key]
            if len(c) >= 8: px[x, y] = max(sorted(set(c)), key=c.count) + (255,)
    return out


# ---------------------------------------------------------------- hurt flash
# The models a mob wears or is drawn with; each gets a "<name>_hurt" twin drawn with red copies of its textures.
BONES = ("_body", "_head", "_arm", "_arm_m", "_leg", "_leg_m")                    # split into moving parts (tools/gen_mob_anim.py)
POSES = {"goblin": BONES, "goblin_chief": BONES, "red_hat_goblin": BONES, "orc": BONES, "vorpal_bunny": ("", "_leap"), "mud_frog": ("", "_leap"),
         "almiraj": ("_body", "_head", "_ears", "_fore", "_hind"),
         "ground_sheep": ("_body", "_head", "_jaw", "_fore", "_fore_m", "_hind", "_hind_m"),
         "empire_bee": ("_body", "_wing", "_wing_m"), "empire_bee_worker": ("_body", "_wing", "_wing_m"), "empire_bee_queen": ("_body", "_abd", "_head", "_wing", "_wing_m", "_legs"),
         "golden_scorpion": ("_body", "_tail", "_sting", "_claw", "_claw_m", "_legs", "_legs_m"),
         "crystal_scorpion": ("_body", "_tail", "_sting", "_claw", "_claw_m", "_legs", "_legs_m"),
         "wyvern_zombie": ("_body", "_head", "_tail", "_arm", "_arm_m", "_leg", "_leg_m"),
         "general_dullahan": ("_body", "_neck", "_knight", "_arm", "_arm_m", "_tail", "_fore", "_fore_m", "_hind", "_hind_m"),
         "quad_beetle": ("_body", "_head", "_pin", "_pin_m", "_case", "_case_m", "_legs", "_legs_m"),
         # the bosses, in parts too (mob/boss/ravenous_snake, mud_digger)
         "ravenous_snake_head": ("_neck", "_head", "_jaw", "_tongue", "_fang", "_lfang"), "ravenous_snake_body": ("",),
         "ravenous_snake_tail": ("_tail", "_t1", "_t2", "_t2_m", "_t3", "_t3_m", "_fan", "_fan_m"),
         "humming_lich": ("_body", "_skirt", "_hem", "_head", "_hair", "_arm", "_arm_m"),
         "humming_lich_shade": ("_body", "_head", "_arm", "_arm_m", "_sword", "_spear", "_axe", "_bow", "_scythe", "_hammer"),
         "mud_digger": ("_body", "_head", "_jaw", "_fore", "_fore_m", "_hind", "_hind_m", "_tail"),
         # the Colossi (mob/boss/lycagon, wethermon)
         "lycagon": ("_body", "_aura", "_head", "_eyes", "_jaw", "_fore", "_fore_m", "_wrist", "_wrist_m", "_hind", "_hind_m", "_foot", "_foot_m", "_tail", "_tip", "_pool"),
         "wethermon": ("_body", "_hips", "_head", "_eyes", "_ribbon", "_arm", "_arm_m", "_fore", "_fore_m", "_leg", "_leg_m", "_shin", "_shin_m", "_blade"),
         "ctarnidd": ("_body", "_mantle", "_head", "_eyes", "_beard", "_arm", "_arm_m", "_fore", "_fore_m", "_bands", "_bands_m", "_ten", "_end"),
         "siegwurm": ("_body", "_neck", "_head", "_eyes", "_jaw", "_wing", "_wing_m", "_wtip", "_wtip_m", "_hwing", "_hwing_m", "_fore", "_fore_m", "_hind", "_hind_m", "_tail", "_tip")}
HURT_MODELS = tuple(n + p for n, ps in POSES.items() for p in ps)
MOB_TEXTURES = {n: (lambda n=n: baked_texture(n)) for n in POSES}


def hurt_texture(im):
    """Vanilla's hurt flash: the overlay texture is red at alpha 0xB2, and the entity shader mixes the colour 30% of the way to red."""
    out = im.copy(); px = out.load()
    for x in range(out.width):
        for y in range(out.height):
            r, g, b, a = px[x, y]
            px[x, y] = (round(r * 0.698 + 255 * 0.302), round(g * 0.698), round(b * 0.698), a)
    return out


def hurt_model(name, m):                                   # the same shape (its parent's) with red textures
    return {"parent": f"slf:item/{name}", "textures": {k: f"{v}_hurt" for k, v in m["textures"].items()}}


def main():
    (RP / "textures" / "item").mkdir(parents=True, exist_ok=True)
    for name, draw in MOB_TEXTURES.items():
        im = draw()
        save_png(im, RP / "textures" / "item" / f"{name}.png")
        save_png(hurt_texture(im), RP / "textures" / "item" / f"{name}_hurt.png")
    models = {"devourers_scale": item_icon("devourers_scale", draw_scale), "python_white_hair": item_icon("python_white_hair", draw_hair),
              "mud_digger_tooth": item_icon("mud_digger_tooth", draw_tooth), "digger_hide": item_icon("digger_hide", draw_hide),
              "ravenous_fang": item_icon("ravenous_fang", draw_fang), "rabbit_neckband": item_icon("rabbit_neckband", draw_neckband),
              "flamehair_fin": item_icon("flamehair_fin", draw_fin), "mirror_bone": item_icon("mirror_bone", draw_mirror_bone), "lycagons_fang": item_icon("lycagons_fang", draw_black_fang),
              "empire_bee_pollen_hair": item_icon("empire_bee_pollen_hair", draw_bee_pollen_hair), "empire_bee_stinger": item_icon("empire_bee_stinger", draw_bee_stinger), "empire_bee_mandible": item_icon("empire_bee_mandible", draw_bee_mandible), "empire_bee_queen_stinger": item_icon("empire_bee_queen_stinger", draw_bee_queen_stinger),
              "grudge_bone_shard": item_icon("grudge_bone_shard", draw_grudge_bone_shard),
              "gleaming_crystal_stinger": item_icon("gleaming_crystal_stinger", draw_gleaming_crystal_stinger), "reaping_crystal_claw": item_icon("reaping_crystal_claw", draw_reaping_crystal_claw), "darkening_crystal_shell": item_icon("darkening_crystal_shell", draw_darkening_crystal_shell), "whipping_crystal_tail": item_icon("whipping_crystal_tail", draw_whipping_crystal_tail), "crystal_lifecore": item_icon("crystal_lifecore", draw_crystal_lifecore),
              "crystal_scorpion_carapace": item_icon("crystal_scorpion_carapace", draw_crystal_carapace), "crystal_pincer": item_icon("crystal_pincer", draw_crystal_pincer), "crystal_leg": item_icon("crystal_leg", draw_crystal_leg), "crystal_claw": item_icon("crystal_claw", draw_crystal_claw), "crystal_scorpion_stinger": item_icon("crystal_scorpion_stinger", draw_crystal_stinger),
              "quad_beetle_horn": item_icon("quad_beetle_horn", draw_beetle_horn), "quad_beetle_mandible": item_icon("quad_beetle_mandible", draw_mandible), "quad_beetle_elytron": item_icon("quad_beetle_elytron", draw_elytron),
              "mahni_purse": item_icon("mahni_purse", draw_purse), "wild_herb": item_icon("wild_herb", draw_herb), "beef_package": item_icon("beef_package", draw_package), "antidote_bundle": item_icon("antidote_bundle", draw_antidote_bundle), "tomic_journal": item_icon("tomic_journal", draw_journal), "plated_vambraces": item_icon("plated_vambraces", draw_vambraces), "sealed_letter": item_icon("sealed_letter", draw_letter),
              "tome_of_truth_tombguard": item_icon("tome_of_truth_tombguard", draw_tome_tombguard), "tome_of_truth_abyss": item_icon("tome_of_truth_abyss", draw_tome_abyss),
              "inventoria_key": item_icon("inventoria_key", draw_inventoria_key), "ether_reactor": item_icon("ether_reactor", draw_ether_reactor),
              "brooch_of_faraway_prayer": item_icon("brooch_of_faraway_prayer", draw_brooch), "abyssal_warning_bell": item_icon("abyssal_warning_bell", draw_warning_bell),
              "solo_killers_trophy": trophy(), "solo_killers_trophy_icon": {"parent": "minecraft:item/generated", "textures": {"layer0": "slf:item/solo_killers_trophy"}},
              "ravenous_serpent_spear": spear_icon(),
              "ravenous_serpent_spear_in_hand": spear_in_hand(),
              "goblin_axe": {"parent": "minecraft:item/generated", "textures": {"layer0": "slf:item/goblin_axe"}}, "goblin_axe_in_hand": goblin_axe_in_hand(),
              **{n + p: baked_model(n + p) for n, ps in POSES.items() for p in ps}}
    (RP / "items").mkdir(parents=True, exist_ok=True)
    for name, m in models.items():
        (RP / "models" / "item" / f"{name}.json").write_text((json.dumps(m, separators=(",", ":")) if len(m.get("elements", ())) > 99 else json.dumps(m, indent=1)) + "\n", encoding="utf-8", newline="\n")
        look = {"type": "minecraft:model", "model": f"slf:item/{name}"}
        if name in HURT_MODELS:
            (RP / "models" / "item" / f"{name}_hurt.json").write_text(json.dumps(hurt_model(name, m), indent=1) + "\n", encoding="utf-8", newline="\n")
            look = {"type": "minecraft:condition", "property": "minecraft:custom_model_data", "index": 0,
                    "on_true": {"type": "minecraft:model", "model": f"slf:item/{name}_hurt"}, "on_false": look}
        (RP / "items" / f"{name}.json").write_text(json.dumps({"model": look}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, extra in (("ravenous_serpent_spear", {"swap_animation_scale": 1.95}), ("goblin_axe", {})):   # a flat icon in the inventory, 3D in the hand
        (RP / "items" / f"{name}_in_hand.json").unlink(missing_ok=True)
        (RP / "items" / f"{name}.json").write_text(json.dumps({"model": {
            "type": "minecraft:select", "property": "minecraft:display_context",
            "cases": [{"when": ["gui", "ground", "fixed", "on_shelf"], "model": {"type": "minecraft:model", "model": f"slf:item/{name}"}}],
            "fallback": {"type": "minecraft:model", "model": f"slf:item/{name}_in_hand"}}, **extra}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (RP / "items" / "solo_killers_trophy_icon.json").unlink(missing_ok=True)           # a picture in the inventory, the head itself everywhere else
    (RP / "items" / "solo_killers_trophy.json").write_text(json.dumps({"model": {
        "type": "minecraft:select", "property": "minecraft:display_context",
        "cases": [{"when": "gui", "model": {"type": "minecraft:model", "model": "slf:item/solo_killers_trophy_icon"}}],
        "fallback": {"type": "minecraft:model", "model": "slf:item/solo_killers_trophy"}}}, indent=1) + "\n", encoding="utf-8", newline="\n")
    # what the invisible mobs wear and hold: something on the head keeps a zombie from burning by day, but nobody should see it
    (RP / "items" / "nothing.json").write_text(json.dumps({"model": {"type": "minecraft:empty"}}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("wrote", ", ".join(models))


if __name__ == "__main__":
    main()
