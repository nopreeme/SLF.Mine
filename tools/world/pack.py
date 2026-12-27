"""Turns a built piece into a world (for a server or singleplayer): the region files go into a server's world folder, the real server loads every chunk once
(light, fences joining up), puts the people and the area marks in, and what it saved is zipped with both packs inside (as tools/make_test_world.py does)."""
from __future__ import annotations
import json, os, re, shutil, sys, zipfile
from pathlib import Path

import make_test_world as M
from . import firstia, land as L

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
        with H.LiveServer({"SLF": M.ROOT / "data_pack", "SLF_Weapons": M.WEAPONS / "SLF_Weapons_Datapack"}, keep_world=True) as S:
            for g in RULES:
                a = S.cmd("gamerule minecraft:" + g); assert "now set to" in a or "already" in a.lower() or g.split()[1] in a, a
            y = L.TOWN + 1; sx, sz = (-8, 14) if piece.people else ((x0 + x1) // 2, (z0 + z1) // 2)
            for q in ("time set noon", "weather clear", "defaultgamemode creative", f"gamemode creative {S.player}", f"tp {S.player} 0.5 {y + 40} 0.5"): S.cmd(q)
            for x in range(x0, x1, 256):                       # every chunk once, 256 at a time
                for z in range(z0, z1, 256): q = f"{x} {z} {min(x + 255, x1 - 1)} {min(z + 255, z1 - 1)}"; S.cmd("forceload add " + q); wait(S, x, z, min(x + 255, x1 - 1), min(z + 255, z1 - 1)); S.cmd("forceload remove " + q)
            if piece.people: people(S, piece, y)
            print(S.cmd(f"setworldspawn {sx} {y} {sz} 180 0")); S.wait_ticks(20); print(S.cmd("save-all flush")); bad = [l for l in S.read_log().splitlines() if re.search(r"^\[.*(ERROR|WARN)\]", l) and not re.search(r"offline|OFFLINE|SERVER IS|username|hackers|online-mode|moved too|keep up|Ambiguity|yggdrasil", l)]; print("server log:", *(bad[:12] or ["clean"]), sep="\n  ")
        skip = re.compile(r"session\.lock|(^|/)(playerdata|players|stats|advancements)/|_old$")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for f in sorted(w.rglob("*")):
                n = f.relative_to(w).as_posix()
                if f.is_file() and not skip.search(n): z.writestr(f"{NAME}/{n}", M.level(f.read_bytes(), NAME) if n == "level.dat" else f.read_bytes())
            z.writestr(f"{NAME}/resourcepacks/resources.zip", M.resources())
        if keep: shutil.rmtree(keep, ignore_errors=True); shutil.copytree(w, keep)
    finally: H.PROPERTIES = old; shutil.rmtree(w, ignore_errors=True)
    print(f"gen_world: {out} ({Path(out).stat().st_size / 1e6:.1f} MB)")


def wait(S, *corner):
    x0, z0, x1, z1 = corner
    for _ in range(200):
        S.wait_ticks(5)
        if all("passed" in S.cmd(f"execute if loaded {x} 70 {z}") for x in range(x0, x1 + 1, 16) for z in range(z0, z1 + 1, 16)): S.wait_ticks(10); return
    raise SystemExit(f"chunks not loaded: {corner}")


def people(S, piece, y):
    """The townsfolk, and the marks the pack asks an admin for: Firstia, its inn, the Rampant Forest."""
    S.cmd("forceload add -128 -96 160 96"); wait(S, -128, -96, 160, 96); at = lambda x, z: int(piece.h[piece.ix(x, z)[::-1]]) + 1; S.cmd("kill @e[tag=slf.npc]")
    for who, x, z, way in piece.people: S.cmd(f"execute positioned {x}.5 {at(x, z)} {z}.5 rotated {YAW[way]} 0 run function slf:npc/body/{who}")
    S.cmd("function slf:npc/upkeep"); S.cmd(f"execute positioned 0.5 {y} 0.5 run function slf:area/set/firstia")
    fx, fz = -300, 60; S.cmd(f"forceload add {fx} {fz}"); wait(S, fx, fz, fx, fz)
    for name, x, yy, z in (("firstia_inn", -14, y, -22), ("forest", fx, at(fx, fz), fz)): S.cmd(f'summon minecraft:marker {x} {yy} {z} {{Tags:["slf.world_mark"]}}'); S.cmd(f"execute as @e[tag=slf.world_mark] at @s run function slf:wanderer/set_{name}"); S.cmd("kill @e[tag=slf.world_mark]")
    S.wait_ticks(20); print("people:", S.cmd("execute if entity @e[tag=slf.npc]"), "marks:", S.cmd("data get storage slf:world")); S.cmd("forceload remove all")
