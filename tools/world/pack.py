"""Turns a built piece into a world (for a server or singleplayer): the region files go into a server's world folder, the real server loads every chunk once
(light, fences joining up), puts the people and the area marks in, and what it saved is zipped with both packs inside (as tools/make_test_world.py does)."""
from __future__ import annotations
import json, os, re, shutil, sys, zipfile
from pathlib import Path

import make_test_world as M
from . import firstia, land as L, places, rabituza, secondil, thirdrema, wilds

NAME = "SLF.Mine World"
FLAT = {"layers": [{"block": "minecraft:bedrock", "height": 1}, {"block": "minecraft:deepslate", "height": 63}, {"block": "minecraft:stone", "height": L.TOWN - 4}, {"block": "minecraft:dirt", "height": 3}, {"block": "minecraft:grass_block", "height": 1}], "biome": "minecraft:plains", "features": False, "lakes": False, "structure_overrides": []}
# A world to play in: the pack's monsters come from natural mobs, so those stay on. Creepers must not take the town apart.
RULES = ("spawn_mobs true", "advance_time true", "advance_weather true", "keep_inventory true", "mob_griefing false", "spawn_wandering_traders false", "spawn_phantoms false", "raids false", "respawn_radius 0")
YAW = {"s": 0, "w": 90, "n": 180, "e": 270}


def world(piece, out, keep=None):
    """`keep`: also leave the world as a folder there (for tests/live/client/game.py, SLF_WORLD)."""
    H = M.harness; keep = keep or os.environ.get("SLF_KEEP_WORLD"); base = Path(os.environ["SLF_MC_SERVER_DIR"]); w = base / "world"; shutil.rmtree(w, ignore_errors=True); r = w / "dimensions" / "minecraft" / "overworld" / "region"; r.mkdir(parents=True)
    for (x, z), raw in piece.regions().items(): (r / f"r.{x}.{z}.mca").write_bytes(raw)
    old = H.PROPERTIES; H.PROPERTIES = old + "level-type=minecraft:flat\ngenerate-structures=false\ngenerator-settings=" + json.dumps(FLAT) + "\n"; x0, z0, x1, z1 = piece.box
    try:
        with H.LiveServer({"SLF": M.ROOT / "data_pack"}, keep_world=True) as S:
            for g in RULES:
                a = S.cmd("gamerule minecraft:" + g); assert "now set to" in a or "already" in a.lower() or g.split()[1] in a, a
            y = L.TOWN + 1; sx, sz = (-8, 14) if piece.people else ((x0 + x1) // 2, (z0 + z1) // 2)
            for q in ("time set noon", "weather clear", "defaultgamemode survival", f"gamemode creative {S.player}", f"tp {S.player} 0.5 {y + 40} 0.5"): S.cmd(q)
            for x0, z0, x1, z1 in piece.boxes:                 # every chunk once, 256 at a time
                for x, z in ((x, z) for x in range(x0, x1, 256) for z in range(z0, z1, 256)): q = f"{x} {z} {min(x + 255, x1 - 1)} {min(z + 255, z1 - 1)}"; S.cmd("forceload add " + q); wait(S, x, z, min(x + 255, x1 - 1), min(z + 255, z1 - 1)); S.cmd("forceload remove " + q)
            if piece.people or piece.marks or piece.displays: people(S, piece)
            print(S.cmd(f"setworldspawn {sx} {y} {sz} 180 0")); known(S, piece.towns); hearts(S, piece.towns); told(S, piece.towns); finish(S)
        save(w, out)
        if keep: shutil.rmtree(keep, ignore_errors=True); shutil.copytree(w, keep)
    finally: H.PROPERTIES = old; shutil.rmtree(w, ignore_errors=True)
    print(f"gen_world: {out} ({Path(out).stat().st_size / 1e6:.1f} MB)")


def hearts(S, towns):
    """The middle of every town stays loaded: its mark tells that one is in town, also at the gate (slf:area/tick goes on with it)."""
    at = {t: (0, 0) if t == "firstia" else (m.HEART[0], m.HEART[2]) for t, m in dict(firstia=firstia, secondil=secondil, thirdrema=thirdrema, rabituza=rabituza).items() if t in towns}
    for t, (x, z) in at.items(): S.cmd(f"forceload add {x} {z}"); wait(S, x, z, x, z)
    S.wait_ticks(60); print("town centres loaded:", *(t for t in at if "passed" in S.cmd(f"execute if entity @e[type=minecraft:marker,tag=slf.area.{t}]")))


TOWNS = ("firstia", "secondil", "thirdrema", "rabituza")


def told(S, towns):
    """places.py: the white room, and the marks where one rests. Also in a finished world (repack), so it may find what it put there before."""
    mark = lambda x, y, z, f: [S.cmd(q) for q in (f"summon minecraft:marker {x + 0.5} {y} {z + 0.5} {{Tags:[\"slf.world_mark\"],Rotation:[180f,0f]}}", f"execute as @e[tag=slf.world_mark] at @s run function slf:{f}", "kill @e[tag=slf.world_mark]")]
    if "firstia" in towns:
        x, y, z = places.START; n = places.HALF + 1; S.cmd(f"forceload add {x - n} {z - n} {x + n} {z + n}"); wait(S, x - n, z - n, x + n, z + n); done = [S.cmd(q) for q in places.room()]; assert all(re.search(r"filled|No blocks|biome", a) for a in done[-3:]) and all("Summoned" in a for a in done[1:-3]), done
        mark(x, y, z, 'spot/set {id:"start"}'); S.wait_ticks(5); print("white room:", done[-3]); S.cmd(f"forceload remove {x - n} {z - n} {x + n} {z + n}"); S.cmd("forceload add 0 0")
    if not (M.ROOT / "data_pack/data/slf/function/town/inn/set.mcfunction").exists(): return print("inns: the pack has no slf:town/inn/set")
    S.cmd("kill @e[type=minecraft:marker,tag=slf.inn]")
    for t in towns:
        for x, y, z in places.inns()[t]: near = "passed" in S.cmd(f"execute if loaded {x} {y} {z}"); S.cmd(f"forceload add {x} {z}"); wait(S, x, z, x, z); S.wait_ticks(5); S.cmd(f"execute positioned {x} {y} {z} run kill @e[type=minecraft:marker,tag=slf.inn,distance=..3]"); mark(x, y, z, "town/inn/set"); S.wait_ticks(5); print("inn:", t, S.cmd(f"execute positioned {x} {y} {z} if entity @e[type=minecraft:marker,tag=slf.inn,distance=..3]")); None if near else S.cmd(f"forceload remove {x} {z}")


def known(S, towns):
    """The compass (slf:guide) knows where everybody with a quest stands before a player has been there: every town is loaded once."""
    for t in towns:
        m = {"firstia": firstia, "secondil": secondil, "thirdrema": thirdrema, "rabituza": rabituza}[t]; X0, Z0, X1, Z1 = getattr(m, "HOMES", m.BOX)
        for q in ((x, z, min(x + 255, X1), min(z + 255, Z1)) for x in range(X0, X1 + 1, 256) for z in range(Z0, Z1 + 1, 256)): S.cmd("forceload add " + " ".join(map(str, q))); wait(S, *q); S.wait_ticks(10); S.cmd("function slf:guide/seen"); S.cmd("forceload remove all")
    print("compass:", *(n for n in ("elder", "guard_captain", "farmer", "alchemist", "garren", "marrow", "halvor", "emul", "secondil", "thirdrema") if "has" in S.cmd(f"scoreboard players get #{n} slf.gx")))


def finish(S):
    S.wait_ticks(20); print(S.cmd("save-all flush")); bad = [l for l in S.read_log().splitlines() if re.search(r"^\[.*(ERROR|WARN)\]", l) and not re.search(r"offline|OFFLINE|SERVER IS|username|hackers|online-mode|moved too|keep up|Ambiguity|yggdrasil", l)]; print("server log:", *(bad[:12] or ["clean"]), sep="\n  ")


def save(w, out):
    """The world as a zip, with both packs inside, without anybody's own things."""
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(w.rglob("*")):
            n = f.relative_to(w).as_posix()
            if f.is_file() and not M.OWN.search(n): z.writestr(f"{NAME}/{n}", M.level(f.read_bytes(), NAME, 0) if n == "level.dat" else f.read_bytes())
        z.writestr(f"{NAME}/resourcepacks/resources.zip", M.resources())


def repack(old, out):
    """A finished world with the packs as they are now, in a minute: for changes that leave the land and everything placed in it alone."""
    H = M.harness; w = Path(os.environ["SLF_MC_SERVER_DIR"]) / "world"; shutil.rmtree(w, ignore_errors=True)
    try:
        with zipfile.ZipFile(old) as z:
            for n in z.namelist():
                to = (w / n.removeprefix(NAME + "/")).resolve(); assert n.startswith(NAME + "/") and to.is_relative_to(w.resolve()), n
                if not n.endswith("/") and not n.startswith((f"{NAME}/datapacks/", f"{NAME}/resourcepacks/")): to.parent.mkdir(parents=True, exist_ok=True); to.write_bytes(z.read(n))
        d = w / "level.dat"; d.write_bytes(M.level(d.read_bytes(), "world", 0, NAME))
        with H.LiveServer({"SLF": M.ROOT / "data_pack"}, keep_world=True) as S:
            S.cmd("defaultgamemode survival"); S.cmd("time set noon"); S.cmd("weather clear"); known(S, TOWNS); hearts(S, TOWNS); told(S, TOWNS); finish(S)
        save(w, out)
    finally: shutil.rmtree(w, ignore_errors=True)
    print(f"gen_world: {out} ({Path(out).stat().st_size / 1e6:.1f} MB)")


def wait(S, *corner):
    x0, z0, x1, z1 = corner; at = [f"if loaded {x} 70 {z}" for x in sorted({*range(x0, x1 + 1, 16), x1}) for z in sorted({*range(z0, z1 + 1, 16), z1})]; ask = ["execute " + " ".join(at[i:i + 40]) for i in range(0, len(at), 40)]
    for _ in range(200):
        S.wait_ticks(5)
        while ask and "passed" in S.cmd(ask[0]): ask.pop(0)
        if not ask: S.wait_ticks(10); return
    raise SystemExit(f"chunks not loaded: {corner}")


MARKS = {"forest": "wanderer/set_forest", "snake": "mob/boss/ravenous_snake/lair/set", "gate": "mob/boss/ravenous_snake/lair/set_gate", "upper": "town/upper/set", "moon": "town/moon_door/set", "colosseum": "area/set/vorpal_colosseum", "magic_in": 'town/magic_door/set {id:"rabituza"}', "magic_out": 'town/magic_door/set {id:"secondil"}', **{k: f'spot/set {{id:"{k}"}}' for k in ("miner", "redcaps", "digger", *(f"lair_{i + 1}" for i in range(len(wilds.LAIRS))), "rock_1", "rock_2", "rock_3", "rock_4", "rock_cave")}}                       # what the pack asks an admin to mark


def people(S, piece):
    """The townsfolk, and the marks the pack asks an admin for: the towns, Firstia's inn, the Rampant Forest, the snake's lair and its bridge."""
    for t in piece.towns:
        m = {"firstia": firstia, "secondil": secondil, "thirdrema": thirdrema, "rabituza": rabituza}[t]; X0, Z0, X1, Z1 = getattr(m, "HOMES", m.BOX)
        for q in ((x, z, min(x + 255, X1), min(z + 255, Z1)) for x in range(X0, X1 + 1, 256) for z in range(Z0, Z1 + 1, 256)): S.cmd("forceload add " + " ".join(map(str, q))); wait(S, *q)              # (at most 256 chunks at a time)
        S.cmd("kill @e[tag=slf.npc]") if t == piece.towns[0] else None
        for who, x, y, z, way in piece.people:
            if X0 <= x <= X1 and Z0 <= z <= Z1: S.cmd(f"execute positioned {x + 0.5} {y} {z + 0.5} rotated {YAW[way]} 0 run function slf:npc/body/{who}")
        S.cmd("function slf:npc/upkeep"); x, y, z = (0, L.TOWN + 1, 0) if t == "firstia" else m.HEART; S.cmd(f"execute positioned {x} {y} {z} run function slf:area/set/{t}"); S.wait_ticks(10); S.cmd("forceload remove all")
    marks = [("wanderer/set_firstia_inn", (-14, L.TOWN + 1, -22, 0))] * ("firstia" in piece.towns) + [(MARKS[k], piece.marks[k]) for k in MARKS if k in piece.marks]
    for f, (x, y, z, yaw) in marks: S.cmd(f"forceload add {x} {z}"); wait(S, x, z, x, z); S.cmd(f'summon minecraft:marker {x + 0.5} {y} {z + 0.5} {{Tags:["slf.world_mark"],Rotation:[{yaw}f,0f]}}'); S.cmd(f"execute as @e[tag=slf.world_mark] at @s run function slf:{f}"); S.cmd("kill @e[tag=slf.world_mark]"); S.wait_ticks(10)
    if piece.displays:                                         # the ropes of the bridge, lamps, signs and flower crates
        near = {}
        for d in piece.displays: near.setdefault((int(d[0]) // 128, int(d[2]) // 128), []).append(d)
        for part in near.values():
            x = [int(d[0]) for d in part]; z = [int(d[2]) for d in part]; q = (min(x) - 1, min(z) - 1, max(x) + 1, max(z) + 1); S.cmd("forceload add " + " ".join(map(str, q))); wait(S, *q)
            for x, y, z, tag, *kind in part: S.cmd(f"summon minecraft:{kind[0] if kind else 'block_display'} {x} {y} {z} {tag}")
            S.wait_ticks(5); print("ropes and street furniture:", len(part), S.cmd("execute if entity @e[tag=slf.world_part]")); S.cmd("forceload remove all")
    ore = [v for v in piece.veins if (M.ROOT / f"data_pack/data/slf/function/ore/place/{v[0]}.mcfunction").exists()]
    for n in range(0, len(ore), 100):                          # the ore veins (the pack's own: slf:ore/place/*)
        for _, x, y, z in ore[n:n + 100]: S.cmd(f"forceload add {x} {z}")
        for kind, x, y, z in ore[n:n + 100]: wait(S, x, z, x, z) if (x, z) == (ore[n][1], ore[n][3]) else None; S.cmd(f"execute if loaded {x} {y} {z} positioned {x} {y} {z} run function slf:ore/place/{kind}")
        S.wait_ticks(20); print("veins:", S.cmd("execute if entity @e[tag=slf.vein]"), "of", len(piece.veins)); S.cmd("forceload remove all")
    has = lambda f: (M.ROOT / f"data_pack/data/slf/function/{f}.mcfunction").exists()                       # (what the pack does not have is left out)
    for k, (x, y, z, _) in piece.marks.items():
        if k.startswith("lair_") and has("mob/camp/place"): S.cmd(f"forceload add {x - 16} {z - 16} {x + 16} {z + 16}"); wait(S, x - 16, z - 16, x + 16, z + 16); S.cmd(f"execute positioned {x + 0.5} {y} {z + 0.5} run function slf:mob/camp/place"); S.wait_ticks(10); S.cmd("forceload remove all"); print("goblin camp:", k)
    if has("alpha/start"): S.cmd("function slf:alpha/start"); print("alpha: started")
    print("people:", len(piece.people), "marks:", S.cmd("data get storage slf:world")); S.cmd("forceload remove all")
