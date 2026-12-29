"""Building blocks with looks of their own, for Rabituza and the human towns. A data pack can't add blocks, so these are states of the two huge
mushroom blocks that the game itself doesn't show:

    python tools/gen_blocks.py

A mushroom block has a cap or a pore side for each of its six sides, and a side turns to pores when a block OF THE SAME TYPE is put there. The
states in CODES only come up at the lowest layer of a solid lump of mushroom blocks (the last few: at the foot of a wall of them), never in a
huge mushroom. That makes 15; four more have pores above, below and on one side, and in a huge mushroom two sides across from each other never
both show the cap (someone's own wall of mushroom blocks has them at its ends): 19 looks. So that our own blocks never change each other, they alternate like a chessboard: brown on even spots (x + y + z), red on odd.

The next 19 are the same states of the mushroom stem. There is no second kind of stem to alternate with, so these are set with `strict`, which tells
no neighbour: a side only turns to pores when a stem beside it is placed the ordinary way. Four more stems show pores below and on one side. 42 at most.

The item is a petrified oak slab (which can't be got in the game) that places a double slab; slf:block/placed/<id> then finds that and
puts the right mushroom block there. Broken, the block drops its item again (loot tables of the two blocks). Textures: tools/block_art.py.
"""
from __future__ import annotations
import json, sys
from itertools import product
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import block_art  # noqa: E402
import gen_items  # noqa: E402
from png_out import save_png  # noqa: E402

A = ROOT / "resource_pack" / "assets"; D = ROOT / "data_pack" / "data"; FN = D / "slf" / "function" / "block"
# New blocks go at the END: a block's place in this list picks its state, and moving one would change what is already built. id: (name, top and bottom texture or None for the same all round, looks to vary between, what the stonecutter makes it from)
BLOCKS = {
    "red_roof_tiles": ("Red Roof Tiles", None, 2, "minecraft:bricks"), "cream_plaster": ("Cream Plaster", None, 2, "minecraft:white_terracotta"),
    "timbered_cream_plaster": ("Timbered Cream Plaster", "oak_ends", 1, "minecraft:white_terracotta"), "rabbit_crest": ("Rabbit Crest", "cream_plaster", 1, "minecraft:white_terracotta"),
    "pale_paving": ("Pale Paving", None, 2, "minecraft:smooth_stone"), "white_town_bricks": ("White Town Bricks", None, 2, "minecraft:polished_diorite"),
    "palace_boards": ("Palace Boards", "palace_ends", 1, "minecraft:mangrove_planks"), "palace_roof_tiles": ("Palace Roof Tiles", None, 2, "minecraft:deepslate_tiles"), "paper_window": ("Paper Window", "palace_ends", 1, "minecraft:mangrove_planks"),
    "orange_roof_tiles": ("Orange Roof Tiles", None, 2, "minecraft:bricks"), "warm_plaster": ("Warm Plaster", None, 2, "minecraft:terracotta"), "timbered_warm_plaster": ("Timbered Warm Plaster", "dark_ends", 1, "minecraft:terracotta"),
    "grey_setts": ("Grey Setts", None, 2, "minecraft:stone_bricks"), "grey_town_stone": ("Grey Town Stone", None, 2, "minecraft:stone_bricks"),
    "palace_wood": ("Red Palace Wood", None, 1, "minecraft:mangrove_planks"),
    "city_wall_bricks": ("City Wall Bricks", None, 2, "minecraft:sandstone"), "carved_capital": ("Carved Capital", "smooth_marble", 1, "minecraft:quartz_block"),
    "dentil_moulding": ("Dentil Moulding", "smooth_marble", 1, "minecraft:quartz_block"), "carved_frieze": ("Carved Frieze", "smooth_marble", 1, "minecraft:quartz_block"),
    # ---- from here on: mushroom stems. The house fronts of Thirdrema
    "oak_window_low": ("Oak Window (lower half)", None, 1, "minecraft:glass"), "oak_window_high": ("Oak Window (upper half)", None, 1, "minecraft:glass"), "white_window_low": ("White Window (lower half)", None, 1, "minecraft:glass"), "white_window_high": ("White Window (upper half)", None, 1, "minecraft:glass"),
    "green_shutters": ("Green Shutters", None, 1, "minecraft:oak_planks"), "plum_shutters": ("Plum Shutters", None, 1, "minecraft:oak_planks"),
    "sage_plaster": ("Sage Plaster", None, 2, "minecraft:terracotta"), "ochre_plaster": ("Ochre Plaster", None, 2, "minecraft:terracotta"), "grey_plaster": ("Grey Plaster", None, 2, "minecraft:terracotta"), "rose_plaster": ("Rose Plaster", None, 2, "minecraft:terracotta"),
    "sage_beam": ("Sage Plaster with a Beam", "sage_plaster", 1, "minecraft:terracotta"), "ochre_beam": ("Ochre Plaster with a Beam", "ochre_plaster", 1, "minecraft:terracotta"), "grey_beam": ("Grey Plaster with a Beam", "grey_plaster", 1, "minecraft:terracotta"),
    "cream_beam": ("Cream Plaster with a Beam", "cream_plaster", 1, "minecraft:white_terracotta"), "rose_beam": ("Rose Plaster with a Beam", "rose_plaster", 1, "minecraft:terracotta"), "cream_post": ("Cream Plaster with a Post", "cream_plaster", 1, "minecraft:white_terracotta"), "rose_post": ("Rose Plaster with a Post", "rose_plaster", 1, "minecraft:terracotta"),
    "cream_braces": ("Cream Plaster with Braces", "cream_plaster", 1, "minecraft:white_terracotta"), "street_bricks": ("Street Bricks", None, 3, "minecraft:bricks"),
    "tan_flagstones": ("Tan Flagstones", None, 2, "minecraft:cobblestone"), "grey_house_bricks": ("Grey House Bricks", None, 2, "minecraft:stone_bricks"), "dark_boards": ("Dark Boards", None, 2, "minecraft:dark_oak_planks"), "warm_paving": ("Warm Paving", None, 3, "minecraft:smooth_sandstone"),
}
SIDES = ("north", "east", "south", "west", "up", "down"); TURN = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
X, Z = (("west",), ("east",), ("west", "east")), (("north",), ("south",), ("north", "south"))
CODES = [("up", *x, *z) for x, z in product(X, Z)] + [("up", *q) for q in X + Z] + [("up", "down", s) for s in ("west", "east", "north", "south")]          # the sides that show pores
CODES += [("down", s) for s in ("west", "east", "north", "south")]                                                   # (stems only)
TYPES = ("brown_mushroom_block", "red_mushroom_block")         # on even spots, on odd ones
STEM = "mushroom_stem"; FIRST_STEM = 19                         # from this place in the list on: stems


def state(i): return {s: "false" if s in CODES[i] else "true" for s in SIDES}
STATE = {b: state(i if i < FIRST_STEM else i - FIRST_STEM) for i, b in enumerate(BLOCKS)}; STEMS = set(list(BLOCKS)[FIRST_STEM:])
def ours(kind): return [b for b in BLOCKS if (b in STEMS) == (kind == STEM)]            # the blocks that this kind of mushroom block stands for
def block(name, odd): return f"minecraft:{STEM if name in STEMS else TYPES[odd]}[{','.join(f'{k}={v}' for k, v in STATE[name].items())}]"
def write(path, text): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text, encoding="utf-8", newline="\n")
def dump(path, obj): write(path, json.dumps(obj) + "\n")
def components(b):
    look = {"minecraft:item_model": f"slf:block/{b}", "minecraft:block_state": {"type": "double"}}
    return gen_items.dress({"name": BLOCKS[b][0], "rarity": "common", "lore": ["A building block."]}, more=look, slf_block=b, slf={"block": b, "rarity": "common"})


def art():
    for t in block_art.ART:
        for i in range(BLOCKS[t][2] if t in BLOCKS else 1): save_png(block_art.draw(t, i + 1), A / "slf" / "textures" / "block" / (f"{t}_{i + 1}.png" if i else f"{t}.png"))
    for b, (_, top, n, _) in BLOCKS.items():
        for i in range(n):
            t = f"slf:block/{b}" + (f"_{i + 1}" if i else ""); dump(A / "slf" / "models" / "block" / f"{t[10:]}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": t}} if not top else {"parent": "minecraft:block/cube_column", "textures": {"side": t, "end": f"slf:block/{top}"}})
        dump(A / "slf" / "items" / "block" / f"{b}.json", {"model": {"type": "minecraft:model", "model": f"slf:block/{b}"}})
    # the mushroom blocks as in the game, side by side, except in our states
    free = [dict(zip(SIDES, v)) for v in product(("true", "false"), repeat=6)]; all_free = free
    for t in (*TYPES, STEM):
        free = [v for v in all_free if v not in [STATE[b] for b in ours(t)]]; L = []
        for on in ("true", "false"):
            for s in SIDES:
                m = {"model": f"minecraft:block/{t}" if on == "true" else "minecraft:block/mushroom_block_inside", **TURN[s]}
                if on == "true" and TURN[s]: m["uvlock"] = True
                L.append({"apply": m, "when": {"OR": [v for v in free if v[s] == on]}})
        for b in ours(t):
            n = BLOCKS[b][2]; ms = [{"model": f"slf:block/{b}" + (f"_{i + 1}" if i else "")} for i in range(n)]; L.append({"apply": ms if n > 1 else ms[0], "when": STATE[b]})
        write(A / "minecraft" / "blockstates" / f"{t}.json", '{"multipart": [\n' + ",\n".join(json.dumps(v) for v in L) + "\n]}\n")


def data():
    GEN = "# GENERATED by tools/gen_blocks.py: edit that, not this file.\n"; snbt = lambda b: ",".join(f"{k}={json.dumps(v)}" for k, v in components(b).items())
    for t in (*TYPES, STEM):
        small = t.replace("_block", ""); mine = [{"type": "minecraft:item", "name": "minecraft:petrified_oak_slab", "conditions": [{"condition": "minecraft:block_state_property", "block": f"minecraft:{t}", "properties": STATE[b]}], "functions": [{"function": "minecraft:set_components", "components": components(b)}]} for b in ours(t)]
        silk = {"type": "minecraft:item", "conditions": [{"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [{"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}], "name": f"minecraft:{t}"}
        few = {"type": "minecraft:item", "functions": [{"count": {"type": "minecraft:uniform", "max": 2.0, "min": -6.0}, "function": "minecraft:set_count"}, {"function": "minecraft:limit_count", "limit": {"min": 0.0}}, {"function": "minecraft:explosion_decay"}], "name": f"minecraft:{small}"}
        dump(D / "minecraft" / "loot_table" / "blocks" / f"{t}.json", {"type": "minecraft:block", "pools": [{"entries": [{"type": "minecraft:alternatives", "children": [*mine, silk, *([few] if t != STEM else [])]}], "rolls": 1.0}], "random_sequence": f"minecraft:blocks/{t}"})
    for b, (name, _, _, source) in BLOCKS.items():
        write(FN / "give" / f"{b}.mcfunction", GEN + f"give @s minecraft:petrified_oak_slab[{snbt(b)}] 64\n")
        dump(D / "slf" / "recipe" / "block" / f"{b}.json", {"type": "minecraft:stonecutting", "ingredient": source, "result": {"id": "minecraft:petrified_oak_slab", "count": 1, "components": components(b)}})
        dump(D / "slf" / "advancement" / "block" / f"{b}.json", {"criteria": {"placed": {"trigger": "minecraft:placed_block", "conditions": {"location": [{"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:custom_data": {"slf_block": b}}}}]}}}, "rewards": {"function": f"slf:block/placed/{b}"}})
        write(FN / "placed" / f"{b}.mcfunction", GEN + f"# Reward of advancement slf:block/{b}: this player just placed {name}.\nadvancement revoke @s only slf:block/{b}\nscoreboard players set #steps slf.timer 160\nexecute store success score #found slf.timer run execute anchored eyes positioned ^ ^ ^ run function slf:block/find {{block:\"{b}\"}}\n"
              f"# Clicked right at an edge, so that the look only just misses it: take the slab back rather than leave it there.\nexecute if score #found slf.timer matches 0 run fill ~-7 ~-7 ~-7 ~7 ~8 ~7 minecraft:air replace minecraft:petrified_oak_slab[type=double]\nexecute if score #found slf.timer matches 0 run give @s[gamemode=!creative] minecraft:petrified_oak_slab[{snbt(b)}]\n")
        write(FN / "set" / f"{b}.mcfunction", GEN + f"# {name} in the block this runs in. strict: the stems beside it stay as they are.\nsetblock ~ ~ ~ {block(b, 0)} strict\n" if b in STEMS else GEN + f"# {name} in the block this runs in: brown on even spots, red on odd ones.\nfunction slf:block/parity\nexecute if score #odd slf.timer matches 0 run setblock ~ ~ ~ {block(b, 0)}\nexecute if score #odd slf.timer matches 1 run setblock ~ ~ ~ {block(b, 1)}\n")
    write(FN / "give_all.mcfunction", GEN + "# A stack of every building block.\n" + "".join(f"function slf:block/give/{b}\n" for b in BLOCKS))
    write(FN / "find.mcfunction", GEN + "# Along the player's look, a twentieth of a block at a time, to the double slab they just placed.\n$execute if block ~ ~ ~ minecraft:petrified_oak_slab[type=double] align xyz run return run function slf:block/set/$(block)\n"
          "scoreboard players remove #steps slf.timer 1\nexecute if score #steps slf.timer matches ..0 run return fail\n$execute positioned ^ ^ ^0.05 run return run function slf:block/find {block:\"$(block)\"}\n")
    write(FN / "parity.mcfunction", GEN + "# #odd slf.timer: 1 if x + y + z of this block is odd. (Works where the ground isn't loaded, too: the marker counts itself, @e would not find it.)\nexecute align xyz summon minecraft:marker run function slf:block/parity_at\n")
    write(FN / "parity_at.mcfunction", GEN + "# As a new marker in the corner of the block (slf:block/parity).\nscoreboard players set #odd slf.timer 0\nscoreboard players set #two slf.timer 2\n"
          + "".join(f"execute store result score #at slf.timer run data get entity @s Pos[{i}]\nscoreboard players operation #odd slf.timer += #at slf.timer\n" for i in range(3)) + "scoreboard players operation #odd slf.timer %= #two slf.timer\nkill @s\n")


if __name__ == "__main__":
    art(); data(); print(f"gen_blocks: {len(BLOCKS)} blocks")
