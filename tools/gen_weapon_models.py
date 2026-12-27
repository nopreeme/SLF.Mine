"""The main pack's weapons, from the finished art in tools/ref_models/baked (the minecraft-model skill): a 3D model in the
hand, a drawn icon in the inventory, on the ground and in frames. Change the weapon's file in tools/ref_models and bake
it again; never edit what this writes.

Two kinds. CMD items are told apart by their custom_model_data text ("slf.<name>"), read by assets/minecraft/items; ITEMS
have an item definition of their own ("slf:<name>"). The 3D weapons pack (weapons/) shows the same models.

Run: python tools/gen_weapon_models.py
"""
import json, sys
from pathlib import Path
from PIL import Image
from png_out import save_png

ROOT = Path(__file__).resolve().parent.parent
RP, BAKED = ROOT / "resource_pack" / "assets", ROOT / "tools" / "ref_models" / "baked"
# item in this pack: the finished model it uses. Mercenary Twin Blades v2 and Togetsu: Waning v2 keep their own hand-made models.
CMD = {"wethermon_katana": "wethermon_katana", "crescent_blade": "crescent_blade", "gilta_brille": "gilta_brille", "rust_saber": "rust_saber",
       "whalelore_goldsheen": "whalelore", "whalelore_netherlight": "whalelore_twin", "mercenary_twin_blades_v1": "mercenary_blade",
       "togetsu_waxing": "togetsu", "togetsu_waning": "togetsu_twin"}
ITEMS = {"redcap_axe": "redcap_axe", "vorpal_chopper": "vorpal_chopper",
         **{n: n for n in ("iron_dagger", "iron_sword", "iron_hammer", "wood_staff", "wood_shield", "fossil_rod", "marsh_dagger")},       # what Secondil's forgemaster sells and makes
         **{f"{n}_pickaxe": f"{n}_pickaxe" for n in ("miner", "reinforced", "silver", "marshcoffin")}}
SHIELDS = ("wood_shield",)                    # held differently while blocking
FLAT = ["gui", "ground", "fixed", "on_shelf"]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def look(name):
    model = lambda n: {"type": "minecraft:model", "model": f"slf:item/{n}"}
    held = {"type": "minecraft:condition", "property": "minecraft:using_item", "on_true": model(f"{name}_blocking"), "on_false": model(name)} if name in SHIELDS else model(name)
    return {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": FLAT, "model": model(f"{name}_icon")}], "fallback": held}


def main():
    tex, mod = RP / "slf" / "textures" / "item", RP / "slf" / "models" / "item"
    for name, art in {**CMD, **ITEMS}.items():
        m = json.loads((BAKED / f"{art}.json").read_text(encoding="utf-8")); m["textures"] = {k: f"slf:item/{name}" for k in m["textures"]}
        (mod / f"{name}.json").write_text(json.dumps(m, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        write(mod / f"{name}_icon.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"slf:item/{name}_icon"}})
        save_png(Image.open(BAKED / f"{art}.png").convert("RGBA"), tex / f"{name}.png")
        save_png(Image.open(BAKED / f"{art}_icon.png").convert("RGBA"), tex / f"{name}_icon.png")
    for name in SHIELDS:                                                   # put where the vanilla shield is, by the weapons pack's own code
        sys.path.insert(0, str(ROOT / "weapons" / "tools")); import java_build
        m, blocking = java_build.baked_shield(json.loads((mod / f"{name}.json").read_text(encoding="utf-8")), BAKED / f"{name}.png")
        (mod / f"{name}.json").write_text(json.dumps(m, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        write(mod / f"{name}_blocking.json", {"parent": f"slf:item/{name}", "display": blocking})
    for name in ITEMS: write(RP / "slf" / "items" / f"{name}.json", {"model": look(name)})
    for f in sorted((RP / "minecraft" / "items").glob("*_sword.json")):
        d = json.loads(f.read_text(encoding="utf-8")); before = json.dumps(d)
        for case in d["model"].get("cases", []):
            if (n := case["when"].removeprefix("slf.")) in CMD: case["model"] = look(n)
        if json.dumps(d) != before: write(f, d)
    print("wrote", ", ".join({**CMD, **ITEMS}))


if __name__ == "__main__":
    main()
