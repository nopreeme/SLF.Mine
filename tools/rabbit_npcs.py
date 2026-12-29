"""The people of Rabituza: rabbits, so they can't be mannequins like everyone else. tools/gen_npcs.py calls this.

Each look is a spec in tools/ref_models with a "rig": body, head and (Emul, Bilac) an arm, one item display each. The body is the person: it has the
slf.npc tags, turns to whoever comes close and carries the arm and the name. The head is an entity of its own at the neck, so that it can look
up at a tall player. slf:npc/rabbit/parts runs every second and gives a body whatever it lacks; parts without a body go.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "minecraft-model" / "scripts"))
from png_out import save_png  # noqa: E402
import mobmodel, refmodel, rig  # noqa: E402

A = ROOT / "resource_pack" / "assets" / "slf"; FN = ROOT / "data_pack" / "data" / "slf" / "function" / "npc"
# id: (name, colour, looks, what they say)
PEOPLE = {
    "emul": ("Emul", "aqua", ["emul"], ["Hello, hello! Emul, magician of Rabituza, at your service!", "The hat stays on. A magician without a hat is just a rabbit in a nice coat.", "Papa looks scary, but he saved me the big carrot at breakfast. Don't tell him I told you.",
                                       "I know a spell for that! ...I know a spell for most things, actually.", "If you go out to fight, take me along! I'm small. I fit on a shoulder.", "Mind the bunnies with the knives out there. Those cousins never learned any manners."]),
    "vysache": ("Vysache", "gold", ["vysache"], ["Hmph. Sit, if you're staying. You're blocking the light.", "I've seen plenty of strong fighters. The ones worth a drink are those who run at something they can't beat.", "Show me your blade. ...You've been swinging it, not using it. There's a difference.",
                                                 "My daughter talks about you. That makes you my business now.", "The scar? I was young, and it was fast. I'm still here. It isn't.", "Nobody in this town goes hungry, and nobody raises a hand to my children. Those are the rules. Easy enough?"]),
    "bilac": ("Bilac", "#ff8a38", ["bilac"], ["Bilac. I'm the smith here. If it's got an edge, bring it to me. If it doesn't, bring it anyway.", "This was Papa's forge. Every mark on that anvil is his. I'm working on leavin' my own.",
                                                 "Hold on. You call that a blade? When'd you last oil it?", "Rare stuff. Horns, shells, stingers. You bring it, I'll find out what it wants to be.",
                                                 "Emul's my little sister. Anything happens to her out there and you'll be havin' words with this mallet.", "Shh. When Papa sings at the anvil, nobody talks. Nobody."]),
    "rabbit": ("Rabituza Rabbit", "gray", ["rabbit_folk_1", "rabbit_folk_2", "rabbit_folk_3", "rabbit_folk_4"], ["A human! In Rabituza! Wait until I tell the burrow!", "Carrots are two for one today. I ate the third.", "The Boss is up at the palace, in the big tree. Wipe your feet first.",
                                             "Your ears are so short. Can you even hear me? HELLO?", "Snakes. I don't want to talk about snakes.", "We don't get many visitors who can't hop."]),
}
QUEST = {"emul": ("book", 1), "vysache": ("soul", 2), "bilac": ("horn", 1)}      # whose quest comes before small talk (quest/folk/<who>): its score slf.q.<key>, and the last step before it is done
STILL = ("vysache",)                                           # stays seated: only the head turns
# look: (size, the click area's width and height, how high the name is)
SIZE = {"emul": (0.53, 0.9, 1.0, 1.12), "bilac": (0.62, 1.0, 1.15, 1.32), "vysache": (1.35, 2.5, 2.3, 3.0), **{f"rabbit_folk_{i}": (0.6, 0.8, 1.05, 1.25) for i in (1, 2, 3, 4)}}
SMOKE = {"vysache": (-3.0, 20.2, 15.8)}                        # his pipe
WAVE = ((1, (35, 0, 128), 5), (4, (35, 0, 100), 3), (6, (35, 0, 140), 3), (8, (35, 0, 100), 3), (10, (35, 0, 140), 3), (12, (35, 0, 100), 3), (14, (0, 0, 0), 8))     # step (2 ticks each), the arm's angles, ticks to get there
SWING = ((1, (-125, 0, 0), 8), (5, (-20, 0, 0), 3), (8, (-120, 0, 0), 6), (12, (-20, 0, 0), 3), (16, (0, 0, 0), 8)); RING = (6, 13)      # Bilac shows her mallet: two blows in the air before her, each with the ring of an anvil
SHOP = ("bilac",)                                             # opens a shop when the talk is over (tools/shops.json)
ARMS = {"emul": WAVE, "bilac": SWING}


def write(path, text): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text, encoding="utf-8", newline="\n")
def dump(path, obj): write(path, json.dumps(obj) + "\n")
def num(v): return f"{round(float(v), 4) + 0.0:g}"
def spec(look): return refmodel.load(TOOLS / "ref_models" / f"{look}.json")


HALF = rig.turn(0, 180, 0)                                     # an item display turns its item round: this turns it back, so the model's +z is the front
def quat(R): return "[" + ",".join(num(v) + "f" for v in rig.quat(R)) + "]"
def form(size, move=(0, 0, 0), turn=(0, 0, 0)):
    return f"{{translation:[{','.join(num(v) + 'f' for v in move)}],left_rotation:{quat(rig.turn(*turn) @ HALF)},scale:[{','.join([num(size) + 'f'] * 3)}],right_rotation:[0f,0f,0f,1f]}}"


def art(look):
    s = spec(look); models, tex = mobmodel.build(s); t = f"slf:item/npc/{look}"; save_png(tex, A / "textures" / "item" / "npc" / f"{look}.png")
    for b, els in models.items():
        dump(A / "models" / "item" / "npc" / f"{look}{b}.json", {"credit": "SLF.Mine", "textures": {"0": t, "particle": t}, "elements": els})
        dump(A / "items" / "npc" / f"{look}{b}.json", {"model": {"type": "minecraft:model", "model": f"slf:item/npc/{look}{b}"}})


def part(look, bone, tags, move=(0, 0, 0), more=""):
    q = ",".join(f'"{t}"' for t in tags); size = SIZE[look][0]
    return (f'Tags:[{q}],teleport_duration:3,view_range:{1.5 if size > 1 else 1}f,item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:npc/{look}_{bone}"}}}},transformation:{form(size, move)}{more}')


def functions():
    GEN = "# GENERATED by tools/gen_npcs.py (tools/rabbit_npcs.py): edit that, not this file.\n"
    for who, (name, colour, looks, lines) in PEOPLE.items():
        L = [f"# {name}, here, facing the way the caller faces."]; named = len(looks) == 1
        if not named: L.append(f"execute store result score #look slf.timer run random value 1..{len(looks)}")
        for i, look in enumerate(looks, 1):
            size, *_, top = SIZE[look]; bones = spec(look)["rig"]["bones"]; riders = []
            if "arm" in bones: x, y, z = bones["arm"]["pivot"]; riders.append(f'{{id:"minecraft:item_display",{part(look, "arm", ("slf.npc_part", "slf.npc_arm", f"slf.arm.{look}"), ((x - 8) / 16 * size, y / 16 * size, (z - 8) / 16 * size))}}}')
            if named: riders.append(f'{{id:"minecraft:text_display",Tags:["slf.npc_part"],billboard:"center",text:{{text:"{name}",color:"{colour}"}},transformation:{{translation:[0f,{num(top)}f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f]}}}}')
            tags = ["slf.npc", f"slf.npc.{who}", "slf.npc_person", "slf.npc_folk", "slf.npc_rabbit", f"slf.look.{look}", *(["slf.npc_still"] if who in STILL else []), "slf.npc_new"]
            L.append(("" if named else f"execute if score #look slf.timer matches {i} run ") + f"summon minecraft:item_display ~ ~ ~ {{{part(look, 'body', tags, (0, size / 2, 0), f',shadow_radius:{num(SIZE[look][1] * 0.35)}f' + (',Passengers:[' + ','.join(riders) + ']' if riders else ''))}}}")
        L += ["execute as @e[tag=slf.npc_new] run rotate @s ~ 0", "execute as @e[tag=slf.npc_new] at @s run function slf:npc/rabbit/parts", "tag @e[tag=slf.npc_new] remove slf.npc_new"]
        write(FN / "body" / f"{who}.mcfunction", GEN + "\n".join(L) + "\n")
        write(FN / "place" / f"{who}.mcfunction", GEN + f"# Places {name if named else 'a ' + name} here, facing the nearest player (admins: /function slf:npc/place/{who}).\n"
              f"execute if entity @p[distance=..16] facing entity @p[distance=..16] feet run function slf:npc/body/{who}\nexecute unless entity @p[distance=..16] run function slf:npc/body/{who}\nfunction slf:npc/upkeep\n")
        T = [f"# {name}: one of these lines at random" + (", once their quest is done." if who in QUEST else "."), f"execute store result score #line slf.timer run random value 1..{len(lines)}"]
        T += [f"execute if score #line slf.timer matches {i} run function slf:dialog/say/{who}_{i}" for i in range(1, len(lines) + 1)]
        if who in SHOP: T.append(f"function slf:dialog/note/shop_{who}")
        if who in QUEST: key, last = QUEST[who]; T.insert(1, f"execute unless score @s slf.q.{key} matches {last + 1}.. run return run function slf:quest/folk/{who}")
        if who in ARMS: T[1:1] = ["# (the arm moves again)", "execute as @e[tag=slf.talking] on passengers if entity @s[tag=slf.npc_arm] run scoreboard players set @s slf.timer 0"]
        write(FN / f"{who}.mcfunction", GEN + "\n".join(T) + "\n")
    R = FN / "rabbit"; looks = [(w, l) for w, v in PEOPLE.items() for l in v[2]]
    write(R / "upkeep.mcfunction", GEN + "# Every second (npc/upkeep): every rabbit has all its parts, and parts whose rabbit is gone go too.\nscoreboard players add #breath slf.timer 1\nexecute if score #breath slf.timer matches 2.. run scoreboard players set #breath slf.timer 0\n"
          "execute as @e[tag=slf.npc_rabbit] at @s run function slf:npc/rabbit/parts\nkill @e[tag=slf.npc_part,tag=!slf.npc_ok]\ntag @e[tag=slf.npc_part] remove slf.npc_ok\n")
    write(R / "parts.mcfunction", GEN + "# As a rabbit's body, at it.\nexecute on passengers run tag @s add slf.npc_ok\n" + "".join(f"execute if entity @s[tag=slf.look.{l}] run function slf:npc/rabbit/parts/{l}\n" for _, l in looks) + "execute if entity @s[tag=!slf.looking] run function slf:npc/rabbit/rest\n")
    for who, l in looks:
        size, w, h, _ = SIZE[l]; _, y, z = spec(l)["rig"]["bones"]["head"]["pivot"]; at = f"positioned ^ ^{num(y / 16 * size)} ^{num((z - 8) / 16 * size)}"; head = "slf.npc_head_still" if who in STILL else "slf.npc_head"; mine = f"slf.head.{l}"     # (its own head, not one left by somebody who stood here)
        L = ["# The head at the neck, the click area, and a slow breath while somebody is near.", f"execute {at} unless entity @e[tag={mine},distance=..0.15] run summon minecraft:item_display ~ ~ ~ {{{part(l, 'head', ('slf.npc_part', head, mine))}}}", f"execute {at} run tag @e[tag={mine},distance=..0.15,sort=nearest,limit=1] add slf.npc_ok",
             f"execute unless entity @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..0.3] run summon minecraft:interaction ~ ~ ~ {{Tags:[\"slf.npc_touch\"],width:{w}f,height:{h}f,response:1b}}", "execute unless entity @p[distance=..24] run return 0"]
        for i, k in ((0, 1.0), (1, 1.02)):
            L += [f"execute if score #breath slf.timer matches {i} run data merge entity @s {{start_interpolation:0,interpolation_duration:20,transformation:{{translation:[0f,{num(size / 2 * k)}f,0f],scale:[{num(size)}f,{num(size * k)}f,{num(size)}f]}}}}",
                  f"execute if score #breath slf.timer matches {i} {at} as @e[tag={mine},distance=..0.15,sort=nearest,limit=1] run data merge entity @s {{start_interpolation:0,interpolation_duration:20,transformation:{{translation:[0f,{num((k - 1) * y / 16 * size)}f,0f]}}}}"]
        if l in SMOKE: x, y, z = SMOKE[l]; L.append(f"execute positioned ^{num((x - 8) / 16 * size)} ^{num(y / 16 * size)} ^{num((z - 8) / 16 * size)} run particle minecraft:white_smoke ~ ~ ~ 0.01 0.05 0.01 0.004 2")
        write(R / "parts" / f"{l}.mcfunction", GEN + "\n".join(L) + "\n")
    W = ["# As an arm, every 2 ticks while somebody is near: Emul waves and Bilac swings her mallet when they arrive, or when they talk to her.", "execute if score @s slf.timer matches 40.. run return 0", "scoreboard players add @s slf.timer 1"]
    W += [f"execute if entity @s[tag=slf.arm.{l}] if score @s slf.timer matches {t} run data merge entity @s {{start_interpolation:0,interpolation_duration:{n},transformation:{{left_rotation:{quat(rig.turn(*a) @ HALF)}}}}}" for l, m in ARMS.items() for t, a, n in m] + [f"execute if entity @s[tag=slf.arm.bilac] if score @s slf.timer matches {t} at @s run playsound minecraft:block.anvil.land neutral @a[distance=..16] ~ ~ ~ 0.25 1.6" for t in RING]
    write(R / "wave.mcfunction", GEN + "\n".join(W) + "\n")
    write(R / "look_at.mcfunction", GEN + """# (npc/look_at) As a rabbit's body, at it: it turns to the player, and the head looks up at their eyes.
execute if entity @s[tag=!slf.npc_still] facing entity @p[distance=..6,gamemode=!spectator] feet run rotate @s ~ 0
execute if entity @s[tag=!slf.npc_still] at @s on passengers run rotate @s ~ 0
execute if entity @s[tag=!slf.npc_still] as @e[tag=slf.npc_head,distance=..1,sort=nearest,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] eyes
execute on passengers if entity @s[tag=slf.npc_arm] run function slf:npc/rabbit/wave
# Seated: only the head turns, to someone in front.
execute if entity @s[tag=!slf.npc_still] run return 0
execute positioned ^ ^ ^6 unless entity @p[distance=..5.6,gamemode=!spectator] run return run function slf:npc/rabbit/rest
execute as @e[tag=slf.npc_head_still,distance=..2,sort=nearest,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] eyes
""")
    write(R / "rest.mcfunction", GEN + """# As a rabbit's body: head and arm the way the body faces.
execute at @s on passengers run rotate @s ~ 0
execute if entity @s[tag=!slf.npc_still] at @s as @e[tag=slf.npc_head,distance=..1,sort=nearest,limit=1] run rotate @s ~ 0
execute if entity @s[tag=slf.npc_still] at @s as @e[tag=slf.npc_head_still,distance=..2,sort=nearest,limit=1] run rotate @s ~ 0
""")
    write(R / "look_away.mcfunction", GEN + "# (npc/look_away) Nobody near any more: everything back, and the next visitor gets a wave.\nfunction slf:npc/rabbit/rest\n"
          f"execute on passengers if entity @s[tag=slf.npc_arm] run data merge entity @s {{start_interpolation:0,interpolation_duration:8,transformation:{{left_rotation:{quat(HALF)}}}}}\nexecute on passengers if entity @s[tag=slf.npc_arm] run scoreboard players set @s slf.timer 0\n")


def main():
    for v in PEOPLE.values():
        for l in v[2]: art(l)
    functions()
