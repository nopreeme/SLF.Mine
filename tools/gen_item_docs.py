"""
Writes ITEMS.md: every item in the SLF packs - its name, icon, base item, stats, description, where it comes from, and the
command that gives it. Everything is read from the packs themselves (give commands, loot tables, quest and shop functions,
the resource pack's models and the lang file), so re-run it after adding or changing an item:

    python tools/gen_item_docs.py

tests/test_test_suite.py fails while ITEMS.md is out of date.
"""
import json, re
from pathlib import Path

import gen_armor_items
import gen_items
import gen_weapons

ROOT = Path(__file__).resolve().parent.parent
DP = ROOT / "data_pack" / "data" / "slf"
GIVE = DP / "function" / "give"
RP = ROOT / "resource_pack" / "assets"
LANG = json.loads((RP / "slf" / "lang" / "en_us.json").read_text(encoding="utf-8"))
OUT = ROOT / "ITEMS.md"

# ------------------------------------------------------------------ names for the places an item comes from
MOBS = {"vorpal_bunny": "Vorpal Bunny", "almiraj": "Almiraj", "goblin": "Goblin", "goblin_chief": "Goblin Chief", "red_hat_goblin": "Redcap Goblin", "orc": "Orc", "mud_frog": "Mud Frog", "ground_sheep": "Ground Sheep", "quad_beetle": "Quad Beetle",
        "general_dullahan": "General Dullahan", "wyvern_zombie": "Wyvern Zombie", "crystal_scorpion": "Crystal Scorpion", "golden_scorpion": "Golden Scorpion", "empire_bee_worker": "Empire Bee Worker", "empire_bee_hunter": "Empire Bee Hunter", "empire_bee_queen": "Empire Bee Queen",
        "ravenous_snake": "the Ravenous Snake (area boss)", "mud_digger": "the Mud Digger (area boss)", "humming_lich": "the Humming Lich (area boss)", "lycagon": "Lycagon the Nightslayer (boss)",
        "gray": "Gray Ore vein", "silver": "Silver Ore vein", "fossil": "Marshcoffin Fossil vein",
        "wethermon": "Wethermon the Tombguard (boss)", "wezaemon": "Wethermon the Tombguard (boss)",
        "ctarnidd": "Ctarnidd of the Abyss (boss)", "siegwurm": "Siegwurm the Sky Ruler (boss)"}
QUESTS = {"awaken": "A Pioneer's Awakening", "outskirts": "Clearing the Outskirts", "brute": "The Brute Threat", "herd": "The Missing Herd",
          "serpent": "The Serpent's Shadow", "guardian": "The Rampant Forest Guardian", "delivery": "Secondil Supply Delivery", "bed": "A Soft Bed at Last",
          "slept": "A Soft Bed at Last", "antidote": "Antidote Run", "watch": "The Night Watch", "bar": "Bar Talk", "pickaxe": "The Iron Pickaxe",
          "splitblade": "Splitblade Set", "splitblade_check": "Splitblade Set", "pickaxe_check": "The Iron Pickaxe", "miner": "The Missing Miner",
          "reeds": "Red Hoods in the Reeds", "thirdrema": "Path to Thirdrema", "fellow_survivor": "Fellow Survivor (Wanderer)",
          "letter_start": "A Brother's Letter (Wanderer)", "letter_turn_in": "A Brother's Letter (Wanderer)", "site": "The Missing Miner",
          "tick": "Red Hoods in the Reeds", "journal_item": "The Missing Miner", "camp": "The Missing Herd",
          "book": "Every Magician Needs a Book (Emul)", "soul": "Someone Stronger (Vysache)", "horn": "What It Wants to Be (Bilac)"}
# Items that are the project's own rather than from Shangri-La Frontier (give command name). Marked * in the tables.
ORIGINAL = {"rust_saber", "crescent_blade", "goblin_hand_axe", "redcap_axe", "garrens_pickaxe", "reinforced_pickaxe", "silver_pickaxe", "marshcoffin_pickaxe", "basic_iron_helmet", "basic_iron_chestplate", "basic_iron_leggings", "basic_iron_boots", "solo_killers_trophy",
            "plated_vambraces", "guard_cloak", "mud_digger_tooth", "digger_hide", "seiten_memory", "antidote", "health_potion",
            "fresh_baked_bread", "garrens_full_meal", "stew", "strong_ale", "sealed_letter", "antidote_bundle", "tomic_journal",
            "sigil_banner", "wild_herb"}
# Weapons that evolve or were reforged in the series (give command name -> note)
EVOLVES = {"togetsu_waxing": "Evolves into Whalelore", "togetsu_waning": "Evolves into Whalelore",
           "whalelore_goldsheen": "Togetsu, evolved", "whalelore_netherlight": "Togetsu, evolved",
           "marsh_dagger": "Evolves into Ducusram"}
SECTIONS = ["Weapons", "Armour and accessories", "Skill books", "Consumables", "Materials and trophies", "Quest items", "Currency"]


def text_of(snbt_or_json):
    """The display text of an item_name / lore entry, from SNBT or JSON."""
    m = re.search(r'translate"?\s*:\s*"([^"]+)"', snbt_or_json)
    if m: return LANG.get(m.group(1), m.group(1))
    m = re.search(r'text"?\s*:\s*"((?:[^"\\]|\\.)*)"', snbt_or_json)
    return m.group(1).replace("\\'", "'") if m else None


LEATHER = ("leather_cap", "leather_tunic", "leather_pants", "leather_boots")      # give/armor_leather_full gives all four
LISTED = {**gen_weapons.WEAPONS, **gen_armor_items.ARMOR, **gen_items.ITEMS}
KIND = {"material": "Materials and trophies", "trophy": "Materials and trophies", "quest": "Quest items", "food": "Consumables", "book": "Skill books", "currency": "Currency", "ranged": "Weapons"}


def parse_give(line):
    """{base, key, name, lore, enchantments, attributes, extras} from one '/give @s item[components] n' line."""
    m = re.match(r"give @s (?:minecraft:)?([a-z_]+)(?:\[(.*)\])?(?:\s+\d+)?$", line.strip())
    if not m: return None
    base, comps = m.group(1), m.group(2) or ""; ours = re.search(r'slf:\{(?:weapon|armor|item):"([a-z0-9_]+)"', comps)
    it = {"base": base, "key": None, "name": None, "lore": [], "enchantments": {}, "attributes": [], "extras": []}
    k = re.search(r'custom_model_data=\{strings:\["([^"]+)"\]\}', comps) or re.search(r'item_model="([^"]+)"', comps)
    if k: it["key"] = k.group(1)
    n = re.search(r'item_name=(\{[^}]*\}|"[^"]*")', comps)
    if n: it["name"] = (text_of(n.group(1)) or "").replace('\\"', '"') or None if n.group(1).startswith("{") else n.group(1).strip('"')
    lore = re.search(r"lore=\[(.*?)\](?:,minecraft:|,[a-z_]+=|$)", comps)
    if lore: it["lore"] = [t.replace("\\'", "'") for t in re.findall(r'text:"((?:[^"\\]|\\.)*)"', lore.group(1))]
    if ours: w = LISTED[ours[1]]; it["name"] = w["name"]; it["lore"] = [*w.get("lore", ()), *w.get("effect", ())]      # not the numbers: they have a column
    for e, lv in re.findall(r'"minecraft:([a-z_]+)":(\d+)', (re.search(r"enchantments=\{([^}]*)\}", comps) or [None, ""])[1] if re.search(r"enchantments=\{", comps) else ""):
        it["enchantments"][e] = int(lv)
    for typ, amt, slot in re.findall(r'type:"minecraft:([a-z_]+)",id:"[^"]+",amount:(-?[\d.]+),operation:"[a-z_]+",slot:"([a-z]+)"', comps):
        it["attributes"].append((typ, float(amt), slot))
    if "potion_contents" in comps:
        p = re.search(r'potion:"minecraft:([a-z_]+)"', comps)
        effects = re.findall(r'id:"minecraft:([a-z_]+)",duration:(\d+)', comps)
        it["extras"].append("potion: " + (p.group(1).replace("_", " ") if p else ", ".join(f"{e.replace('_', ' ')} {int(d) // 20}s" for e, d in effects)))
    if "on_consume_effects" in comps:
        it["extras"].append("when eaten: " + ", ".join(f"{e.replace('_', ' ')} {int(a) + 1}" for e, a in re.findall(r'id:"minecraft:([a-z_]+)",amplifier:(\d+)', comps)))
    if "dyed_color" in comps: it["extras"].append("dyed")
    if "banner_patterns" in comps: it["extras"].append("banner with an unknown sigil")
    if re.search(r"minecraft:damage=[1-9]", comps): it["extras"].append("worn out")
    return it


def parse_loot_item(path):
    """An item from a one-entry loot table (used where a give is 'loot give')."""
    d = json.loads(path.read_text(encoding="utf-8"))
    e = d["pools"][0]["entries"][0]; comps = e["functions"][0]["components"]
    return {"base": e["name"].split(":")[1], "key": comps.get("minecraft:item_model"), "name": comps["minecraft:item_name"]["text"] if "minecraft:item_name" in comps else
            comps.get("minecraft:written_book_content", {}).get("title"), "lore": [l["text"] for l in comps.get("minecraft:lore", [])],
            "enchantments": {}, "attributes": [], "extras": ["a readable book"] if "minecraft:written_book_content" in comps else []}


# ------------------------------------------------------------------ icons
def model_texture(models_root, model_id):
    p = models_root / model_id.split(":")[0] / "models" / (model_id.split(":")[1] + ".json")
    if not p.exists(): return None
    tex = json.loads(p.read_text(encoding="utf-8")).get("textures", {})
    t = tex.get("layer0") or tex.get("0") or next(iter(tex.values()), None)
    if not t or t.startswith("#"): return None
    f = models_root / t.split(":")[0] / "textures" / (t.split(":")[1] + ".png")
    return f if f.exists() else None


def gui_model(node):
    """The model the inventory shows: a display_context switch's gui case if there is one."""
    if node.get("type", "").endswith("select") and node.get("property", "").endswith("display_context"):
        for c in node["cases"]:
            if "gui" in (c["when"] if isinstance(c["when"], list) else [c["when"]]): return gui_model(c["model"])
        return gui_model(node["fallback"])
    if node.get("type", "").endswith("model"): return node["model"]
    return None


def icon_for(item, rp_root=RP):
    key = item["key"]
    if not key: return None
    if key.startswith("slf:"):                                                    # item_model
        d = rp_root / "slf" / "items" / (key[4:] + ".json")
        if d.exists(): return model_texture(rp_root, gui_model(json.loads(d.read_text(encoding="utf-8"))["model"]))
        return None
    defs = rp_root / "minecraft" / "items" / (item["base"] + ".json")             # custom_model_data string
    if not defs.exists(): return None
    for c in json.loads(defs.read_text(encoding="utf-8"))["model"].get("cases", []):
        if key in (c["when"] if isinstance(c["when"], list) else [c["when"]]):
            return model_texture(rp_root, gui_model(c["model"]))
    return None


# ------------------------------------------------------------------ where an item comes from
def chance_in(loot, key):
    """The drop chance (and player-kill rule) of the pool holding this item, as text."""
    for pool in loot.get("pools", []):
        if key in json.dumps(pool):
            parts = []
            entry = next((e for e in pool.get("entries", []) if key in json.dumps(e)), {})
            for cond in pool.get("conditions", []) + entry.get("conditions", []):
                if cond["condition"].endswith("random_chance"): parts.append(f"{cond['chance'] * 100:g}%")
                if cond["condition"].endswith("killed_by_player"): parts.append("player kills")
            r = pool.get("rolls")
            if isinstance(r, dict): parts.insert(0, f"{r['min']}-{r['max']}")
            return ", ".join(parts) or "always"
    return ""


FOUND = {"tomic_journal": "Found at Tomic's dig site (The Missing Miner)", "sigil_banner": "Left at the Redcap camp (Red Hoods in the Reeds)"}


SHOP = {"alchemist": "Firstia's alchemist", "lysa": "Lysa (florist)", "bartender": "the Bartender", "garren": "Garren (armour shop)", "forgemaster": "Secondil's forgemaster", "bilac": "Bilac (Rabituza)"}
SHOP_ITEMS = {str(i["id"]): (SHOP[s.get("at", k)], i) for k, s in json.loads((ROOT / "tools" / "shops.json").read_text(encoding="utf-8"))["shops"].items() for i in s["items"]}


def in_words(needs):
    names = {"gray_ore": ("Gray Ore", "Gray Ore"), "silver_ore": ("Silver Ore", "Silver Ore"), "marshcoffin_fossil": ("Marshcoffin Fossil", "Marshcoffin Fossils"),
             "stone": ("Stone", "Stone"), "mud_frog_skin": ("Mud Frog Skin", "Mud Frog Skins"), "rabbit_neckband": ("Rabbit Neckband", "Rabbit Neckbands"),
             "marsh_dagger@3": ("Marsh Dagger (Version 3)", "Marsh Daggers (Version 3)"), **{g: (gen_items.ITEMS[g]["name"], {"python_white_hair": "Python White Hair", "mud_digger_tooth": "Mud Digger Teeth"}.get(g, gen_items.ITEMS[g]["name"] + "s")) for g in needs
             if g in ("mud_digger_tooth", "digger_hide", "ravenous_fang", "python_white_hair", "lycagons_fang", "flamehair_fin", "mirror_bone")}}
    return ", ".join(f"{n} {names[g][n > 1]}" for g, n in needs.items())


def sources(item, give=None):
    """give: the item's give function, so quest rewards that call it (function slf:give/<name>) count too."""
    key, out = item["key"], []
    if not key and item["name"]:                                             # a plain vanilla item: find it by its name
        key = None; names = (f'text:"{item["name"]}"', f'"text": "{item["name"]}"', f'"{item["name"]}"')
    else:
        names = None
    if not key and not names: return out
    for f in sorted(DP.rglob("*")):
        if not f.is_file() or "give" in f.parts or "test" in f.parts: continue
        text = f.read_text(encoding="utf-8", errors="replace")
        calls = give is not None and re.search(rf"function slf:give/{'(?:armor_leather_full|' + give + ')' if give in LEATHER else give}\b", text)
        if key and key not in text and not calls: continue
        if names and not any(n in text for n in names) and not calls: continue
        rel = f.relative_to(DP).as_posix(); stem = f.stem
        if rel.startswith("loot_table/"):
            if rel.startswith("loot_table/quest/"): out.append(FOUND.get(stem, "Quest item")); continue
            mob = MOBS.get(stem.replace("_drops", "").replace("boss/", ""), stem.replace("_drops", "").replace("_", " "))
            out.append(f"Drop: {mob} ({chance_in(json.loads(text), key or names[1])})")
        elif rel.startswith("function/shop/item/"):
            who, it = SHOP_ITEMS[stem]; cost = f"{it['price']} Mahni"
            if "needs" not in it: out.append(f"Shop: {who}, {cost}")
            elif it["give"] == give: out.append(f"Made by {who} from {in_words(it['needs'])} and {cost}")
            else: out.append(f"{who} makes {it['name']} from it")
        elif rel.startswith("function/shop/raise/"): out.append(f"{SHOP['forgemaster']} raises weapons with it")
        elif rel.startswith(("function/shop/", "function/mob/marsh_dagger/")): continue
        elif rel.startswith("function/quest/garren/spear"):                     # Garren makes the Ravenous Serpent Spear
            out.append("Made by Garren (Secondil) from a Ravenous Fang, 2 Devourer's Scales, a Python White Hair and 100 Mahni"
                       if give == "ravenous_serpent_spear" else "Used for the Ravenous Serpent Spear (Garren)")
        elif rel.startswith(("function/quest/", "function/wanderer/")) and stem not in ("log",):
            q = QUESTS.get(stem) or QUESTS.get(f.parent.name) or stem.replace("_", " ")
            if "start" in f.parts: out.append(f"Given when you accept {q}")
            elif "turn_in" in f.parts and not calls and not any(re.search(r"\bgive @s\b", l) for l in text.splitlines() if any(n in l for n in names or (key,))): out.append(f"Used in {q}")
            else: out.append(f"Quest reward: {q}")
        elif rel.startswith("function/mob/boss/") and stem == "spoils" and calls:      # a Colossus's drops from the series
            line = next(l for l in text.splitlines() if re.search(rf"function slf:give/{give}\b", l))
            who = "to one of the participants" if "slf.spoils_pick" in line else "everyone in the fight"
            out.append(f"Drop: {MOBS.get(f.parent.name, f.parent.name)} ({who})")
        elif rel == "function/mob/boss/mud_digger/solo.mcfunction": out.append("Beat the Mud Digger alone (once per player)")
        elif rel.startswith("function/class/grant/"): out.append(f"Starting gear: {stem.replace('_', ' ').title()}")
        elif rel.startswith("function/mob/body/"): out.append(f"Carried by {MOBS[{'redcap': 'red_hat_goblin'}.get(stem, stem)]}")
        elif rel.startswith("function/mob/"): out.append(f"Carried by {MOBS.get(f.parent.name, f.parent.name.replace('_', ' '))}")
        elif rel.startswith("function/skills/learn/"): out.append("Teaches its skill when picked up")
        elif rel.startswith("function/quest/garren/"): out.append(f"Used in {QUESTS.get(stem, stem)}")
    if item["key"] in ("slf.mud_frog_skin",): out.append("Used in Splitblade Set (Garren)")
    seen = []
    return [s for s in out if not (s in seen or seen.append(s))]


# ------------------------------------------------------------------ categories and stats
def section(item, srcs, stem=None):
    if stem in gen_weapons.WEAPONS: return "Weapons"
    if stem in gen_items.ITEMS: return KIND[gen_items.ITEMS[stem]["kind"]]
    b, k = item["base"], item["key"] or ""
    if k == "slf:mahni_purse": return "Currency"
    if b == "enchanted_book" or "skill" in k: return "Skill books"
    if any(b.endswith(s) for s in ("_sword", "_spear", "_axe", "_pickaxe", "mace", "trident", "bow")) or "dagger" in k: return "Weapons"
    if any(b.endswith(s) for s in ("_helmet", "_chestplate", "_leggings", "_boots")) or "vambraces" in k: return "Armour and accessories"
    if b in ("potion", "honey_bottle", "mushroom_stew", "bread", "milk_bucket"): return "Consumables"
    if any(s.startswith(("Given when", "Quest reward", "Used in A Pioneer")) for s in srcs) and not any(s.startswith(("Drop", "Shop")) for s in srcs): return "Quest items"
    if b in ("black_banner", "written_book") or k in ("slf:beef_package", "slf:sealed_letter", "slf:antidote_bundle", "slf:tomic_journal"): return "Quest items"
    return "Materials and trophies"


def stats(item):
    parts = []
    for typ, amt, slot in item["attributes"]:
        if typ == "attack_damage": parts.append(f"damage {amt + 1:g}")
        elif typ == "attack_speed": parts.append(f"speed {amt + 4:g}")
        else: parts.append(f"{'+' if amt >= 0 else ''}{amt * 100:g}% {typ.replace('_', ' ')}" if abs(amt) < 1 else f"+{amt:g} {typ.replace('_', ' ')}" + (f" ({slot})" if slot not in ("mainhand", "any") else ""))
    parts += [f"{e.replace('_', ' ').title()} {lv}" for e, lv in item["enchantments"].items()]
    return ", ".join(parts + item["extras"])


def row(item, srcs, command, rp_root=RP, stem=None):
    icon = icon_for(item, rp_root)
    img = f'<img src="{icon.relative_to(ROOT).as_posix()}" width="32" alt="">' if icon else ""
    name = item["name"] or item["key"] or item["base"]
    mark = " \\*" if stem in ORIGINAL else ""
    rarity = f"**{gen_weapons.RARITIES[LISTED[stem]['rarity']]['name']}**" if stem in LISTED else ""
    desc = " / ".join(item["lore"] + ([f"*{EVOLVES[stem]}*"] if stem in EVOLVES else []))
    where = "<br>".join(srcs) if srcs else "*Not obtainable in survival yet* (give command only)"
    return f"| {img} | **{name}**{mark} | {item['base'].replace('_', ' ')} | {', '.join(x for x in (rarity, stats(item)) if x) or '-'} | {desc or '-'} | {where} | `{command}` |"


def main():
    groups = {s: [] for s in SECTIONS}
    count = 0
    for f in sorted(GIVE.glob("*.mcfunction")):
        lines = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        if len(lines) != 1: continue                                       # helpers that give several items
        line = lines[0]
        if line.startswith("loot give"):
            item = parse_loot_item(DP / "loot_table" / (line.split("slf:")[1].strip() + ".json"))
        else:
            item = parse_give(line)
        if not item: continue
        srcs = sources(item, f.stem)
        groups[section(item, srcs, f.stem)].append((item["name"] or f.stem, row(item, srcs, f"/function slf:give/{f.stem}", stem=f.stem), f.stem))
        count += 1
    unobtainable = sum(r.count("Not obtainable in survival yet") for s in SECTIONS for _, r, _ in groups[s])
    header = "| | Item | Base | Stats | Description | Where it comes from | Give command |\n|---|---|---|---|---|---|---|"
    out = ["# SLF items", "",
           f"Every item in the pack: {count}. Generated by `tools/gen_item_docs.py` from the pack itself - don't edit this",
           "file by hand; re-run the tool after changing an item. Weapons and armour are listed by rarity; their numbers are in `tools/weapons.json` and `tools/armor.json`, everything else is in `tools/items.json`.", "",
           "*Give commands* need OP. `/function slf:test/menu` has kits with most of them. *Stats* show weapon damage and attack speed",
           "the way the game's tooltip does, plus enchantments and other modifiers. Items without a custom icon use the vanilla",
           "item's look.", "",
           f"**{unobtainable} items are not obtainable in survival yet**: they exist in the packs but no monster, quest or shop gives",
           "them. They're marked in the tables below.", "",
           "\\* the project's own: not from Shangri-La Frontier (quest rewards, shop goods and gear made for this pack).", ""]
    order = {n: list(gen_weapons.RARITIES).index(w["rarity"]) for n, w in LISTED.items()}
    for s in SECTIONS:
        if not groups[s]: continue
        out += [f"## {s} ({len(groups[s])})", "", header] + [r for _, r, _ in sorted(groups[s], key=lambda x: (order.get(x[2], 0), x[0].lower()))] + [""]
    OUT.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"ITEMS.md: {count} items")


if __name__ == "__main__":
    main()
