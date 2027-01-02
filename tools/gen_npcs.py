"""People for the towns: puts the looks of tools/npc_looks.py in the packs and writes the functions that make each person.

    python tools/gen_npcs.py

A person is a mannequin (the player's own body shape): the skin comes from its profile, the loose clothes are armour, the 3D hair, beard
or helmet is an item worn on the head, and what they carry is an item in the hand. slf:npc/body/<id> (which must not call upkeep: upkeep calls it) makes one where it runs and keeps the
way the caller faces; slf:npc/place/<id> is the command for admins. A mannequin doesn't answer a right click, so slf:npc/upkeep keeps an
invisible click area (an interaction entity) around every one of them. The rabbits of Rabituza are in tools/rabbit_npcs.py.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS)); sys.path.insert(0, str(ROOT / ".claude" / "skills" / "minecraft-model" / "scripts"))
from png_out import save_png  # noqa: E402
import npc_looks, rabbit_npcs, refmodel, skinpaint  # noqa: E402

A = ROOT / "resource_pack" / "assets" / "slf"; FN = ROOT / "data_pack" / "data" / "slf" / "function" / "npc"
# id: (name over the head, its colour, the looks it is picked from)
PEOPLE = {"elder": ("Town Elder", "gold", ["elder"]), "guard_captain": ("Guard Captain", "aqua", ["guard_captain"]), "garren": ("Garren", "gold", ["garren"]), "forgemaster": ("Forgemaster", "aqua", ["forgemaster"]),
          "alchemist": ("Local Alchemist", "light_purple", ["alchemist"]), "farmer": ("Distressed Farmer", "yellow", ["farmer"]), "daughter": ("Farmer's Daughter", "light_purple", ["daughter"]), "marrow": ("Innkeeper Marrow", "gold", ["marrow"]),
          "lysa": ("Lysa", "light_purple", ["lysa"]), "halvor": ("Guard Halvor", "aqua", ["halvor"]), "borric": ("Old Borric", "gray", ["borric"]), "bartender": ("Bartender", "yellow", ["bartender"]),
          "gardener": ("Skill Gardener", "gold", ["townswoman_2"])}      # merges skills and sells scrolls (gen_skill_pruning.py, gen_skill_scrolls.py)
NAMES = ("garren", "lysa", "borric", "halvor", "marrow")          # called by name: no "the"
KEEP = {"daughter": ["# (whose quest she belongs to)", "execute as @e[type=minecraft:villager,tag=slf.npc.daughter] at @s run scoreboard players operation @n[type=minecraft:mannequin,tag=slf.npc.daughter] slf.pid = @s slf.pid"]}
ATTENTION = ("thirdrema_guard",)                                  # they keep facing the way they were placed (npc/look): 3D shoulders and skirt
QUEST_ONLY = ("daughter",)                                     # placed by her quest (quest/herd/camp), not by a command
# General townsfolk: no quest, one of these lines at random. Their name only shows in chat, so the quest givers stand out.
FOLK = {
    "townsman": ("Townsman", "gray", ["Morning. Mind the well, the rope is new and it bites.", "They say a great wolf walks the hills at night. I say I'm home by sundown.", "The goblins took my neighbour's boots. Just the boots.",
                                     "If you're after armor, Secondil has the man for it. Doesn't smile much.", "My back says rain. My wife says I'm just lazy.", "Good weather for a walk. Bad woods for one."]),
    "townswoman": ("Townswoman", "gray", ["You're one of the pioneers! You all have the same look. Lost.", "The Elder's knee aches before rain. Better than any almanac.", "If a rabbit looks at you a little too long, run.",
                                         "Lysa's herbs will fix a cough. They will not fix stupid, so be careful out there.", "I bake on Fridays. Come by, if you're still alive.", "Funny. Your kind never seems to stay dead."]),
    "town_guard": ("Town Guard", "aqua", ["Keep your blade sheathed inside the walls.", "Redcaps come out of the reeds after dark. Stay on the road.", "Quiet watch. I like a quiet watch.", "The Captain inspects at dawn. My boots are clean. Are yours?",
                                         "Seen something large in the marsh? Then don't go back for a second look."]),
    # The gates of Thirdrema. In the anime they stop whoever looks odd: a bird mask, no shirt, a rabbit on the shoulder.
    "thirdrema_guard": ("Thirdrema Guard", "aqua", ["Hang on a minute! ...No, it's nothing. The mask gave me a fright.", "Welcome to Thirdrema. Mind the stairs. There are a lot of stairs.", "The Upper Tier is for level 30 and above. I don't make the rules.",
                                                   "You may pass. Your outfit, though... never mind. You may pass.", "Nothing on top, a bird on the head. And that's only this morning.", "The spear is heavier than it looks. So is the helmet."]),
    "merchant": ("Merchant", "yellow", ["Everything's for sale, friend, except the hat.", "The road through the Diremarsh ruined two carts and one good pair of shoes.", "Buy low, sell high, sleep with one eye open.", "A Vorpal Soul? Put it away before someone sees it!",
                                       "I'm sold out today. The caravan is late again. It's always late."]),
    "adventurer": ("Adventurer", "green", ["Dodge first, hit second. Took me forty tries to learn that.", "Watch its shoulders, not its weapon. That's when you move.", "I met a black wolf by moonlight. I still have the marks.", "There's a digger in the mud that swallows people whole. Ask me how I know.",
                                          "Level up before you head for Secondil. Trust me.", "I heard of a hunter who fights in nothing but a bird mask. Nobody's that good."]),
    "child": ("Child", "yellow", ["Are you a real pioneer? Can I hold the sword? Pleeease?", "I'm going to fight a dragon when I'm big. Or bake bread.", "I saw a bunny with a KNIFE!", "Tag! You're it!", "The Guard Captain smiled once. I saw it."]),
    "secondil_guard": ("Secondil Guard", "aqua", ["Welcome to Secondil. Mind the stairs, there are a lot of them.", "The helmet is heavy. The hat before it was worse.", "If you want plate like mine, ask Garren. Ask nicely.",
                                                 "West gate for the marsh, east gate for the forest. Pick the dry one.", "All quiet. I polish this every morning, you know."]),
}
for _k, (_n, _c, _) in FOLK.items(): PEOPLE[_k] = (_n, _c, [l for l in npc_looks.FOLK if l.rsplit("_", 1)[0] == _k])


def write(path, text): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text, encoding="utf-8", newline="\n")
def dump(path, obj): write(path, json.dumps(obj) + "\n")


def head_display(size=1.6):
    """The cube 4..12 of the model sits exactly on the head; the face looks to the front."""
    return {"head": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [size] * 3}}


def art(name, look):
    save_png(skinpaint.skin(look), A / "textures" / "entity" / "npc" / f"{name}.png")
    o, h = skinpaint.outfit(look), skinpaint.head(look)
    if o:
        save_png(o, A / "textures" / "entity" / "equipment" / "humanoid" / f"npc_{name}.png")
        dump(A / "equipment" / f"npc_{name}.json", {"layers": {"humanoid": [{"texture": f"slf:npc_{name}"}]}})
    if h:
        t = f"slf:item/npc/{name}_head"; save_png(h[1], A / "textures" / "item" / "npc" / f"{name}_head.png")
        dump(A / "models" / "item" / "npc" / f"{name}_head.json", {"credit": "SLF.Mine", "textures": {"0": t, "particle": t}, "elements": h[0], "display": head_display()})
        dump(A / "items" / "npc" / f"{name}_head.json", {"model": {"type": "minecraft:model", "model": t}})


def prop(name):
    spec = refmodel.load(TOOLS / "ref_models" / f"{name}.json"); b = refmodel.build(spec); t = f"slf:item/npc/{name}"
    save_png(b["texture"], A / "textures" / "item" / "npc" / f"{name}.png"); dump(A / "models" / "item" / "npc" / f"{name}.json", refmodel.item_model(spec, b, t))
    dump(A / "items" / "npc" / f"{name}.json", {"model": {"type": "minecraft:model", "model": t}})


def nbt(who, name, colour, lname, look):
    item = lambda model, extra="": f'{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"{model}"{extra}}}}}'
    eq = []
    if "head" in look: eq.append(f"head:{item(f'slf:npc/{lname}_head')}")
    if "outfit" in look:
        for slot in ("chest", "feet"): eq.append(f"{slot}:{item('slf:nothing', f',{chr(34)}minecraft:equippable{chr(34)}:{{slot:{chr(34)}{slot}{chr(34)},asset_id:{chr(34)}slf:npc_{lname}{chr(34)}}}')}")
    if "armour" in look:                                       # a set of tools/gen_armor.py: its 3D helmet, then the worn textures
        worn = look["armour"]; eq.append(f"head:{item(f'slf:{worn}_mask_3d')}")
        for slot in ("chest", "legs", "feet"): eq.append(f"{slot}:{item('slf:nothing', f',{chr(34)}minecraft:equippable{chr(34)}:{{slot:{chr(34)}{slot}{chr(34)},asset_id:{chr(34)}slf:{worn}{chr(34)}}}')}")
    hand = look.get("hand")
    if hand: eq.append("mainhand:" + (f'{{id:"{hand}",count:1}}' if hand.startswith("minecraft:") else item(f"slf:npc/{hand}")))
    model = ',model:"slim"' if look.get("model") == "slim" else ""; size = f',attributes:[{{id:"minecraft:scale",base:{look["scale"]}d}}]' if "scale" in look else ""
    folk = ('"slf.npc_folk",' if who in FOLK else "") + ('"slf.npc_attention",' if who in ATTENTION else "")
    return (f'{{Tags:["slf.npc","slf.npc.{who}","slf.npc_person",{folk}"slf.npc_new"],immovable:1b,hide_description:1b,Invulnerable:1b,Silent:1b,CustomNameVisible:{0 if who in FOLK else 1}b,CustomName:{{text:"{name}",color:"{colour}"}},'
            f'profile:{{texture:"slf:entity/npc/{lname}"{model}}},equipment:{{{",".join(eq)}}}{size}}}')


def functions():
    for who, (name, colour, looks) in PEOPLE.items():
        L = [f"# GENERATED by tools/gen_npcs.py: edit that (and tools/npc_looks.py), not this file.", f"# {name}, here, facing the way the caller faces."]
        summon = [f"summon minecraft:mannequin ~ ~ ~ {nbt(who, name, colour, n, npc_looks.look(n))}" for n in looks]
        if len(looks) == 1: L += summon
        else: L += [f"execute store result score #look slf.timer run random value 1..{len(looks)}"] + [f"execute if score #look slf.timer matches {i} run {s}" for i, s in enumerate(summon, 1)]
        L += ["execute as @e[tag=slf.npc_new] run rotate @s ~ 0", "tag @e[tag=slf.npc_new] remove slf.npc_new"]
        write(FN / "body" / f"{who}.mcfunction", "\n".join(L) + "\n")
        if who in QUEST_ONLY: continue
        write(FN / "place" / f"{who}.mcfunction", f"# GENERATED by tools/gen_npcs.py. Places {name if who in NAMES else 'a ' + name if len(looks) > 1 else 'the ' + name} here, facing the nearest player (admins: /function slf:npc/place/{who}).\n"
              f"# NPCs stand still, can't be hurt and never despawn; right-clicking one talks to it (advancement slf:npc/talk).\n"
              f"execute if entity @p[distance=..16] facing entity @p[distance=..16] feet run function slf:npc/body/{who}\nexecute unless entity @p[distance=..16] run function slf:npc/body/{who}\nfunction slf:npc/upkeep\n")
    L = ["# GENERATED by tools/gen_npcs.py. People placed as villagers before they had their own bodies get them, facing the same way."]
    L += [f"execute as @e[type=minecraft:villager,tag=slf.npc.{who}] at @s run function slf:npc/body/{who}\n{chr(10).join(keep) + chr(10) if (keep := KEEP.get(who)) else ''}kill @e[type=minecraft:villager,tag=slf.npc.{who}]" for who in PEOPLE if who not in FOLK]
    for who, (name, colour, lines) in FOLK.items():
        T = [f"# GENERATED by tools/gen_npcs.py. {name}: one of these lines at random.", f"execute store result score #line slf.timer run random value 1..{len(lines)}"]
        T += [f"execute if score #line slf.timer matches {i} run function slf:dialog/say/{who}_{i}" for i in range(1, len(lines) + 1)]
        write(FN / f"{who}.mcfunction", "\n".join(T) + "\n")
    write(FN / "folk.mcfunction", "# GENERATED by tools/gen_npcs.py. As a player: the general townsperson they clicked (slf.talking) says something.\n" + "".join(f"execute if entity @e[tag=slf.talking,tag=slf.npc.{w}] run function slf:npc/{w}\n" for w in (*FOLK, *rabbit_npcs.PEOPLE)))
    write(FN / "convert.mcfunction", "\n".join(L) + "\n")


def main():
    looks = [n for _, _, ls in PEOPLE.values() for n in ls]
    for n in looks: art(n, npc_looks.look(n))
    for p in sorted({h for n in looks if (h := npc_looks.look(n).get("hand", "minecraft:")) and not h.startswith("minecraft:")}): prop(p)
    functions(); rabbit_npcs.main(); print(len(PEOPLE), "people,", len(looks), "looks")


if __name__ == "__main__":
    main()
