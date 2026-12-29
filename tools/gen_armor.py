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
  - a set whose spec has a "helmet" (secondil_guard, thirdrema_guard) gets such a 3D one from helmet_3d()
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


def helmet_3d(name):
    """The 3D helmet of a set ("helmet" in its spec), as slf:item/<set>_mask_3d. slf:<set>_mask_3d is the item model for people who wear it."""
    spec = json.load(open(os.path.join(REPO, "tools", "ref_models", f"{name}.json"), encoding="utf-8")); els, tex = skinpaint.head({"palettes": spec["palettes"], "head": spec["helmet"]}); t = f"slf:item/{name}_mask_3d"
    save(tex, "textures", "item", f"{name}_mask_3d.png")
    wj(os.path.join(RP, "models", "item", f"{name}_mask_3d.json"), {"credit": "SLF.Mine", "textures": {"0": t, "particle": t}, "elements": els, "display": {"head": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1.6] * 3}}})
    flat = {"type": "minecraft:model", "model": f"slf:item/mask_{name}"}      # everywhere but on a head: the icon
    d = {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": "head", "model": {"type": "minecraft:model", "model": t}}, {"when": "gui", "model": flat}], "fallback": flat}
    wj(os.path.join(RP, "items", f"{name}_mask_3d.json"), {"model": d}); return d


def guard_set(n, title):
    """An iron set whose spec, tools/ref_models/<n>.json, has a "helmet": a guard's armour."""
    for layer in ("humanoid", "humanoid_leggings"): save(baked(f"{n}_{layer}"), "textures", "entity", "equipment", layer, f"{n}.png")
    wj(os.path.join(RP, "equipment", f"{n}.json"), {"layers": {layer: [{"texture": f"slf:{n}"}] for layer in ("humanoid", "humanoid_leggings")}})
    helmet = helmet_3d(n)
    for piece, base in (("mask", "helmet"), ("chest", "chestplate"), ("pants", "leggings"), ("boots", "boots")):
        t = f"slf:item/{piece}_{n}"; flat = {"type": "minecraft:model", "model": t}; save(baked(f"{piece}_{n}"), "textures", "item", f"{piece}_{n}.png")
        wj(os.path.join(RP, "models", "item", f"{piece}_{n}.json"), {"parent": "minecraft:item/generated", "textures": {"layer0": t}})
        set_model(f"iron_{base}", f"slf.{piece}_{n}", helmet if piece == "mask" else flat)
    print(f"{title}: equipment, worn textures, 3D helmet, icons")


def main():
    for layer in ("humanoid", "humanoid_leggings"): save(baked(f"splitblade_{layer}"), "textures", "entity", "equipment", layer, "splitblade.png")
    wj(os.path.join(RP, "equipment", "splitblade.json"),
       {"layers": {"humanoid": [{"texture": "slf:splitblade"}], "humanoid_leggings": [{"texture": "slf:splitblade"}]}})
    for piece in ("mask", "chest", "pants", "boots"): save(baked(f"{piece}_splitblade"), "textures", "item", f"{piece}_splitblade.png")
    set_case("leather_helmet", "slf.mask_splitblade", {"type": "minecraft:model", "model": "slf:item/mask_splitblade"})
    print("Splitblade: equipment, worn textures, icons")
    guard_set("secondil_guard", "Secondil guard")
    guard_set("thirdrema_guard", "Thirdrema guard")

if __name__ == "__main__":
    main()
