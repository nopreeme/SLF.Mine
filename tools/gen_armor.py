"""Writes the worn look of SLF armour: the equipment assets Minecraft draws on the player's body, the textures they use,
3D helmet models (a head-slot item can be any model) and the inventory icons. One function per set.

    python tools/gen_armor.py

How worn armour works in 26.2
  - assets/slf/equipment/<set>.json names the textures for two layers:
      humanoid           helmet (head), chestplate (body and arms) and boots (legs); drawn 1 px out from the skin
      humanoid_leggings  leggings (body and legs);                                   drawn 0.5 px out
  - assets/slf/textures/entity/equipment/<layer>/<set>.png: the player skin layout, 64x32 or any multiple of it
    (Splitblade is 256x128, four texels to a skin pixel)
  - the item gets minecraft:equippable={slot:"chest",asset_id:"slf:<set>"} (give commands, loot, quest rewards)
  - every set in SETS: its spec has a "helmet" for the 3D one, and may have "wings", a cloak that hangs down the back
  - a helmet WITHOUT asset_id is drawn as its item model on the head instead: that is how the 3D masks work. The
    item definition switches on display_context, so the inventory still shows the flat icon.

The art comes from tools/ref_models/<set>.json, traced from reference shots and painted by the minecraft-model skill
(.claude/skills/minecraft-model), which bakes the textures and icons into tools/ref_models/baked. This script puts those in
the pack. To use art made in an editor instead, save it over the baked PNGs.

After adding a set (its give commands with minecraft:equippable), re-run python tools/gen_showcase.py so the armour
appears in the showcase plaza; tests/test_showcase.py fails until you do.
"""
import json, os, sys
from PIL import Image
from png_out import save_png

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(REPO, "resource_pack", "assets", "slf")
MC_ITEMS = os.path.join(REPO, "resource_pack", "assets", "minecraft", "items")

BAKED = os.path.join(REPO, "tools", "ref_models", "baked")
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "minecraft-model", "scripts"))
import skinpaint  # noqa: E402


# ---------------------------------------------------------------------------- write everything
def save(img, *parts):
    save_png(img, os.path.join(RP, *parts))                  # only when the pixels changed


def wj(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(data, indent=1) + "\n")


def set_case(base, when, model):
    """Point the base item's custom_model_data case for `when` at a different model (kept in place, same order)."""
    p = os.path.join(MC_ITEMS, f"{base}.json"); d = json.load(open(p, encoding="utf-8"))
    for c in d["model"].get("cases", []):
        if c["when"] == when or (isinstance(c["when"], list) and when in c["when"]): c["model"] = model
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, indent=2) + "\n")


def baked(name): return Image.open(os.path.join(BAKED, f"{name}.png")).convert("RGBA")


def set_model(base, when, model):
    """The same, and adds the case if the base item doesn't have it yet."""
    p = os.path.join(MC_ITEMS, f"{base}.json"); d = json.load(open(p, encoding="utf-8")); m = d["model"]
    if m.get("property") != "minecraft:custom_model_data": m = d["model"] = {"type": "minecraft:select", "property": "minecraft:custom_model_data", "cases": [], "fallback": m}
    if not any(when == c["when"] or (isinstance(c["when"], list) and when in c["when"]) for c in m["cases"]): m["cases"].append({"when": when, "model": model})
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(d, indent=2) + "\n")
    set_case(base, when, model)


def helmet_3d(name, item):
    """The 3D helmet of a set ("helmet" in its spec), as slf:item/<set>_mask_3d. slf:<set>_mask_3d is the item model for people who wear it."""
    spec = json.load(open(os.path.join(REPO, "tools", "ref_models", f"{name}.json"), encoding="utf-8")); els, tex = skinpaint.head({"palettes": spec["palettes"], "head": spec["helmet"]}); t = f"slf:item/{name}_mask_3d"
    save(tex, "textures", "item", f"{name}_mask_3d.png")
    wj(os.path.join(RP, "models", "item", f"{name}_mask_3d.json"), {"credit": "SLF.Mine", "textures": {"0": t, "particle": t}, "elements": els, "display": {"head": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1.6] * 3}}})
    flat = {"type": "minecraft:model", "model": f"slf:item/{item}"}      # everywhere but on a head: the icon
    d = {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": "head", "model": {"type": "minecraft:model", "model": t}}, {"when": "gui", "model": flat}], "fallback": flat}
    wj(os.path.join(RP, "items", f"{name}_mask_3d.json"), {"model": d}); return d


PIECES = {"mask": "helmet", "chest": "chestplate", "pants": "leggings", "boots": "boots"}
SETS = {                                                       # spec: {piece: (item, the vanilla item it is based on)}
    "secondil_guard": {p: (f"{p}_secondil_guard", f"iron_{b}") for p, b in PIECES.items()},
    "thirdrema_guard": {p: (f"{p}_thirdrema_guard", f"iron_{b}") for p, b in PIECES.items()},
    "guardian": {"mask": ("helm_guardian", "iron_helmet"), "chest": ("chest_guardian", "iron_chestplate"), "pants": ("legs_guardian", "iron_leggings"), "boots": ("boots_guardian", "iron_boots")},
    "leather": {"mask": ("leather_cap", "leather_helmet"), "chest": ("leather_tunic", "leather_chestplate"), "pants": ("leather_pants", "leather_leggings"), "boots": ("leather_boots", "leather_boots")},
    "battlehorn": {"mask": ("helm_battlehorn", "iron_helmet")},
    "chainmail": {"chest": ("chainmail_chestplate", "chainmail_chestplate")},
    "beginner_leather": {"chest": ("beginner_leather_chestplate", "leather_chestplate")},
    "basic_armor": {"chest": ("basic_armor_piece", "chainmail_chestplate")},
    "basic_iron": {p: (f"basic_iron_{b}", f"iron_{b}") for p, b in PIECES.items()},
    "red_hood": {"mask": ("red_hood", "leather_helmet")},
    "lacedaemon": {"mask": ("helm_lacedaemon", "diamond_helmet"), "pants": ("belt_lacedaemon", "diamond_leggings")},
    "guard_cloak": {"chest": ("guard_cloak", "leather_chestplate")},
}


def armour_set(n, pieces):
    """What tools/ref_models/<n>.json draws: worn textures (also "wings", a cloak down the back), a 3D helmet and an icon for each piece."""
    layers = [layer for layer in ("humanoid", "humanoid_leggings", "wings") if os.path.exists(os.path.join(BAKED, f"{n}_{layer}.png"))]
    for layer in layers: save(baked(f"{n}_{layer}"), "textures", "entity", "equipment", layer, f"{n}.png")
    if layers: wj(os.path.join(RP, "equipment", f"{n}.json"), {"layers": {layer: [{"texture": f"slf:{n}"}] for layer in layers}})
    for piece, (item, base) in pieces.items():
        t = f"slf:item/{item}"; save(baked(f"{piece}_{n}"), "textures", "item", f"{item}.png")
        wj(os.path.join(RP, "models", "item", f"{item}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": t}})
        set_model(base, f"slf.{item}", helmet_3d(n, item) if piece == "mask" else {"type": "minecraft:model", "model": t})
    print(f"{n}: {', '.join([*layers, *(i for i, _ in pieces.values())])}")


def main():
    for layer in ("humanoid", "humanoid_leggings"): save(baked(f"splitblade_{layer}"), "textures", "entity", "equipment", layer, "splitblade.png")
    wj(os.path.join(RP, "equipment", "splitblade.json"),
       {"layers": {"humanoid": [{"texture": "slf:splitblade"}], "humanoid_leggings": [{"texture": "slf:splitblade"}]}})
    for piece in ("mask", "chest", "pants", "boots"): save(baked(f"{piece}_splitblade"), "textures", "item", f"{piece}_splitblade.png")
    set_case("leather_helmet", "slf.mask_splitblade", {"type": "minecraft:model", "model": "slf:item/mask_splitblade"})
    print("Splitblade: equipment, worn textures, icons")
    for n, pieces in SETS.items(): armour_set(n, pieces)


if __name__ == "__main__":
    main()
