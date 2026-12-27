"""Makes the full test world (slf:test/world) as a world folder in a zip, ready to open in singleplayer.

    SLF_JAVA=<java 25> SLF_MC_SERVER_DIR=<folder with server.jar> python tools/make_test_world.py [out.zip]

Unzip it into .minecraft/saves. The data packs are inside, and so are the resource packs (the world's resourcepacks/resources.zip, which
the game loads with the world), so nothing else has to be installed. Creative, commands allowed, always noon, no natural mobs, items kept on death.
It starts the server of tests/live (see tests/live/README.md for what that needs), builds the world there and packs what the server saved.
"""
import gzip, io, os, re, shutil, sys, time, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tests" / "live"))
import harness  # noqa: E402

NAME = "SLF.Mine Test World"; WEAPONS = ROOT / "weapons" / "java_out"
RULES = ("spawn_mobs false", "advance_time false", "advance_weather false", "keep_inventory true", "mob_griefing false", "spawn_wandering_traders false", "spawn_phantoms false", "raids false", "respawn_radius 0")


def pack(z, folder, base=""):
    for f in sorted(folder.rglob("*")):
        if f.is_file(): z.write(f, base + f.relative_to(folder).as_posix())


def resources():
    """Both resource packs as one; where both have a file, the weapons pack's counts, as it lies on top."""
    files = {}
    for d in (ROOT / "resource_pack", WEAPONS / "SLF_Weapons_ResourcePack"):
        for f in sorted(d.rglob("*")):
            n = f.relative_to(d).as_posix()
            if f.is_file() and (n.startswith("assets/") or n not in files): files[n] = f
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for n, f in files.items(): z.write(f, n)
    return b.getvalue()


def level(raw, name=NAME):
    """level.dat for singleplayer: its name, commands allowed, creative."""
    d = gzip.decompress(raw); s = lambda t: len(t.encode()).to_bytes(2, "big") + t.encode()
    d, n = re.subn(re.escape(b"\x08" + s("LevelName") + s("world")), lambda _: b"\x08" + s("LevelName") + s(name), d); assert n == 1, "LevelName"
    d, n = re.subn(re.escape(b"\x01" + s("allowCommands")) + b".", lambda _: b"\x01" + s("allowCommands") + b"\x01", d, flags=re.S); assert n == 1, "allowCommands"
    d, n = re.subn(re.escape(b"\x03" + s("GameType")) + b"....", lambda _: b"\x03" + s("GameType") + b"\0\0\0\x01", d, flags=re.S); assert n == 1, "GameType"
    return gzip.compress(d, 9, mtime=0)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "SLF.Mine_Test_World.zip").resolve(); base = Path(os.environ["SLF_MC_SERVER_DIR"]); world = base / "world"
    harness.PROPERTIES = harness.PROPERTIES.replace("view-distance=3", "view-distance=5") + "level-type=minecraft:flat\ngenerate-structures=false\n"
    shutil.rmtree(world, ignore_errors=True); passed = lambda S, q: "passed" in S.cmd("execute " + q)
    try:
        with harness.LiveServer({"SLF": ROOT / "data_pack", "SLF_Weapons": WEAPONS / "SLF_Weapons_Datapack"}, keep_world=True) as S:
            for r in RULES:
                a = S.cmd("gamerule minecraft:" + r); assert "now set to" in a or "already" in a.lower() or r.split()[1] in a, a
            for q in ("time set noon", "weather clear", "defaultgamemode creative", f"gamemode creative {S.player}", f"tp {S.player} 0.5 -60 0.5", "setworldspawn 0 -60 0 180 0"): print(S.cmd(q))
            S.wait_ticks(60); S.as_player("function slf:test/world/build")
            for _ in range(240):
                S.wait_ticks(10)
                if passed(S, "if score #palace_want slf.timer matches 0 unless entity @e[tag=slf.world_new]"): break
            else: raise SystemExit("the test world was not finished in time")
            S.wait_ticks(40); assert "No force loaded" in S.cmd("forceload query"); print(S.cmd("save-all flush"))
        skip = re.compile(r"session\.lock|(^|/)(playerdata|players|stats|advancements)/|_old$")                                     # (nothing of the player who built it)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for f in sorted(world.rglob("*")):
                n = f.relative_to(world).as_posix()
                if f.is_file() and not skip.search(n): z.writestr(f"{NAME}/{n}", level(f.read_bytes()) if n == "level.dat" else f.read_bytes())
            z.writestr(f"{NAME}/resourcepacks/resources.zip", resources())
    finally: shutil.rmtree(world, ignore_errors=True)
    print(f"make_test_world: {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__": main()
