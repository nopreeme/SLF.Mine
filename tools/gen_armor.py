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

The art is drawn pixel by pixel as letter grids (one palette letter per pixel), from reference shots of each set. To
use art made in an editor instead, save it over the PNGs and drop the set from main(); keep the names and the 64x32 layout. tools/render_armor_preview.py draws a player wearing a set, for checking without a client.

After adding a set (its give commands with minecraft:equippable), re-run python tools/gen_showcase.py so the armour
appears in the showcase plaza; tests/test_showcase.py fails until you do.
"""
import json, os
from PIL import Image
from png_out import save_png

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








# ---------------------------------------------------------------------------- Splitblade leather (隔て刃の皮服)
# From the anime (episode 2, the tailor in Secondil): a dark green leather bodysuit to the knees and wrists with white
# side lines and black bands, fingerless gloves, a belt with a silver buckle, sandals, and a wrestling mask: dark green,
# a white band across the eyes, black teardrop eye holes, a wide mouth hole. Every pixel is placed by hand (grids below).
SB = {"K": (18, 22, 24), "H": (84, 128, 100), "h": (64, 106, 88), "M": (46, 86, 74), "S": (32, 62, 58), "D": (22, 42, 42),
      "W": (226, 230, 214), "w": (182, 192, 178), "B": (40, 34, 30), "b": (66, 56, 48), "A": (198, 202, 206), "a": (128, 132, 140),
      "N": (82, 58, 40), "n": (52, 36, 26)}


def draw(img, region, rows, pal=SB):
    """Hand-drawn pixels: one string per row, one palette letter per pixel, '.' transparent."""
    px = img.load(); fu, fv, fw, fh = region
    assert len(rows) == fh and all(len(r) == fw for r in rows), (region, rows)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".": px[fu + x, fv + y] = pal[ch] + (255,)


def draw_box(img, box, **faces_rows):
    reg = faces(box)
    for face, rows in faces_rows.items(): draw(img, reg[face], rows)


def splitblade_humanoid():
    """Outer layer: the mask (head), the suit's torso and sleeves with gloves (chest), the sandals (boots)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    draw_box(img, HEAD,
        front=["SMhHHhMS",
               "MMMhhMMM",
               "WWWWWWWW",            # the white band, dipping between the eyes
               "WKKWWKKW",
               "MKKWWKKM",
               "SMKwwKMS",            # teardrop eyes
               "SMMKKMMS",            # the mouth, an arch
               "DSKKKKSD"],
        right=["SMhhhhMS", "MMMhMMMM", "WWWWWWWW", "wwwwwwww", "MMMMMMMM", "SMMMMMMS", "SSMMMMSS", "DSSSSSSD"],
        left=["SMhhhhMS", "MMMMhMMM", "WWWWWWWW", "wwwwwwww", "MMMMMMMM", "SMMMMMMS", "SSMMMMSS", "DSSSSSSD"],
        back=["SMMKKMMS",            # laced up the back, like a wrestling mask
              "MMWKKWMM",
              "WWWKKWWW",
              "wwWKKWww",
              "MMWKKWMM",
              "SMMKKMMS",
              "SSWKKWSS",
              "DSSKKSSD"],
        top=["SMMMMMMS", "MhhhhhhM", "MhHHHHhM", "MhHHHHhM", "MhHHHHhM", "MhhHHhhM", "MMhhhhMM", "SMMMMMMS"])
    draw_box(img, BODY,                                       # the suit stops above the belt (it rides on the pants)
        front=["SMMMMMMS",            # rows 0-1 hide under the mask, columns 0 and 7 behind the sleeves
               "MMhHHhMM",
               "KKKKKKKK",
               "SWhHHhWS",
               "SWhHHhWS",
               "KKKKKKKK",
               "SWMMMMWS",
               "SWMMMMWS",
               "DwSMMSwD",
               "........", "........", "........"],
        back=["SMMMMMMS", "MMMhhMMM", "KKKKKKKK", "SWMhhMWS", "SWMMMMWS", "KKKKKKKK", "SWMhhMWS", "SWMMMMWS", "DwSSSSwD",
              "........", "........", "........"],
        right=["SMMS", "MhMS", "KKKK", "MWMS", "MWMS", "KKKK", "SWMS", "SWSD", "DwDD", "....", "....", "...."],
        left=["SMMS", "SMhM", "KKKK", "SMWM", "SMWM", "KKKK", "SMWS", "DSWS", "DDwD", "....", "....", "...."],
        top=["ShHHHHhS", "MhH..HhM", "MhH..HhM", "ShHHHHhS"])
    arm = ["hHHh", "MhhM", "MhhM", "MhMM", "MMMM", "MMMS", "SMMS", "SMMS", "SSMS", "KKKK", "DSSD", "DDDD"]   # sleeve, cuff, glove
    draw_box(img, ARM, front=arm, right=["hHHh", "MhhM", "MhhM", "MMhM", "MMMS", "MMMS", "SMMS", "SMMS", "SSSD", "KKKK", "DSSD", "DDDD"],
             left=["MhhM", "SMMS", "SMMS", "SMMS", "SMMS", "SMMS", "SSMS", "SSSS", "DSSD", "KKKK", "DDDD", "DDDD"],
             back=["MhhM", "SMMS", "SMMS", "SMMS", "SMMS", "SMMS", "SSSS", "SSSS", "DSSD", "KKKK", "DDDD", "DDDD"],
             top=["hHHh", "HHHH", "HHHH", "hHHh"])
    blank = ["...."] * 8
    draw_box(img, LEG,                                        # sandals: an ankle strap, a toe strap, the sole
        front=blank + ["nNNn", ".nn.", "NNNN", "nnnn"],
        back=blank + ["nNNn", ".nn.", ".nn.", "nnnn"],
        right=blank + ["nNNn", "....", "..NN", "nnnn"],
        left=blank + ["nNNn", "....", "NN..", "nnnn"],
        bottom=["nnnn", "nNNn", "nNNn", "nnnn"])
    return img


def splitblade_leggings():
    """Inner layer: the belt (silver buckle) and the suit's legs, down to the knees."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    gap = ["........"] * 9
    draw_box(img, BODY,
        front=gap + ["BbBAABbB", "BBBaaBBB", "SMMMMMMS"],
        back=gap + ["BbBbBbBb", "BBBBBBBB", "SMMMMMMS"],
        right=["...."] * 9 + ["BbBb", "BBBB", "SMMS"],
        left=["...."] * 9 + ["bBbB", "BBBB", "SMMS"])
    bare = ["...."] * 5
    draw_box(img, LEG,
        front=["WhhM", "WhHM", "WhhM", "WMMM", "wMMS", "wMMS", "KKKK"] + bare,     # the white line runs on down the thigh
        right=["MWMS", "MWMS", "MWMS", "MWMS", "SWMS", "SWSS", "KKKK"] + bare,     # the white side line, down the thigh
        left=["SMMD", "SMMD", "SMMD", "SMSD", "SSSD", "SSSD", "KKKK"] + bare,
        back=["SMMS", "SMMS", "SMMS", "SSMS", "SSSS", "DSSD", "KKKK"] + bare)
    return img


# ---- inventory icons (16x16)
ICONS = {
    "mask_splitblade": [
        "................",
        ".....DSSSSD.....",
        "...DSMhHHhMSD...",
        "..DMMhHHHHhMMD..",
        "..SMMMhhhhMMMS..",
        ".DWWWWWMMWWWWWD.",
        ".DWKKKWWWWKKKWD.",
        ".DWKKKWWWWKKKWD.",
        ".DMMKKMwwMKKMMD.",
        ".DSMMKMMMMKMMSD.",
        ".DSMMMMMMMMMMSD.",
        ".DSMMKKKKKKMMSD.",
        "..DSMKKKKKKMSD..",
        "..DDSSMKKMSSDD..",
        "....DDDDDDDD....",
        "................"],
    "chest_splitblade": [
        "................",
        "..DDDD....DDDD..",
        ".DhHHhDDDDhHHhD.",
        ".DMhhMMMMMMhhMD.",
        ".DKKKKKKKKKKKKD.",
        ".DMMWMhHHhMWMMD.",
        ".DSMWMhHHhMWMSD.",
        ".DKKKKKKKKKKKKD.",
        ".DSD.WMhhMW.DSD.",
        ".DSD.WMMMMW.DSD.",
        ".DSD.WSMMSW.DSD.",
        ".DKD.WSMMSW.DKD.",
        ".DDD.wDSSDw.DDD.",
        ".....DDDDDD.....",
        "................",
        "................"],
    "pants_splitblade": [
        "................",
        "................",
        "..DDDDDDDDDDDD..",
        "..DBbBBAABBbBD..",
        "..DBBBBaaBBBBD..",
        "..DMhHHMMHHhMD..",
        "..DWhHMDDMHhWD..",
        "..DWMMD..DMMWD..",
        "..DWMMD..DMMWD..",
        "..DWMSD..DSMWD..",
        "..DSMSD..DSMSD..",
        "..DKKKD..DKKKD..",
        "..DDDDD..DDDDD..",
        "................",
        "................",
        "................"],
    "boots_splitblade": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "...nNNn...nNNn..",
        "...n..n...n..n..",
        "....nn.....nn...",
        "....nn.....nn...",
        "....nn.....nn...",
        "..NNNNNn.NNNNNn.",
        "..N....N.N....N.",
        ".nnnnnnnnnnnnnnn",
        ".NnnnnnN.NnnnnnN",
        "................",
        "................"],
}


def icon(rows):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw(img, (0, 0, 16, 16), rows)
    return img


# ---------------------------------------------------------------------------- write everything
def save(img, *parts):
    save_png(img, os.path.join(RP, *parts))                  # only when the pixels changed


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
    for name, rows in ICONS.items(): save(icon(rows), "textures", "item", f"{name}.png")
    set_case("leather_helmet", "slf.mask_splitblade", {"type": "minecraft:model", "model": "slf:item/mask_splitblade"})
    print("Splitblade: equipment, worn textures, icons")

if __name__ == "__main__":
    main()
