"""Run a real Minecraft server and client with this repo's packs, drive them, and take screenshots: for checking how
the UI really looks (fonts, dialogs, banners...), which the file tests and the protocol bot can't see.

    python tests/live/client/game.py start       # fresh flat world, both packs, the client "Holo" joins (~1-2 min)
    python tests/live/client/game.py reload      # copy the packs in again: /reload + F3+T (dialogs need `start`)
    python tests/live/client/game.py shot NAME   # screenshot to NAME.png
    python tests/live/client/game.py cmd "..."   # run a command through RCON
    python tests/live/client/game.py stop

SLF_WORLD=<world folder> opens a copy of that world instead of a fresh flat one (tools/gen_world.py makes one).

From Python (see scenes.py):   from game import Game;  g = Game();  g.cmd("..."); g.shot("x"); g.key("e")

Needs: fetch.py run once; Java 25 (SLF_JAVA, or java on PATH); Xvfb, xdotool and ImageMagick (`import`) for the
virtual screen, key presses and screenshots; Mesa (software OpenGL) for the client. Linux only.
Server: 127.0.0.1:25601, RCON 25576 (password slfshot), offline mode, operator player "Holo", 1920x1080, GUI scale 3.
"""
from __future__ import annotations

import os, shutil, signal, subprocess, sys, time, uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tests" / "live"))
from mcbot import Rcon  # noqa: E402

HOME = Path(os.environ.get("SLF_CLIENT_DIR", Path.home() / ".cache" / "slf-client"))
JAVA = os.environ.get("SLF_JAVA", shutil.which("java") or "java")
DISPLAY = os.environ.get("SLF_DISPLAY", ":99")
SRV, CLI = HOME / "run" / "server", HOME / "run" / "client"
PORT, RCON_PORT, RCON_PW, PLAYER = 25601, 25576, "slfshot", "Holo"
PACKS = {"data": [("SLF", REPO / "data_pack"),
                  ("SLF_Weapons", REPO / "weapons" / "java_out" / "SLF_Weapons_Datapack")],
         "resource": [("SLF", REPO / "resource_pack"),
                      ("SLF_Weapons", REPO / "weapons" / "java_out" / "SLF_Weapons_ResourcePack")]}
PROPS = f"""server-ip=127.0.0.1
server-port={PORT}
online-mode=false
enable-rcon=true
rcon.port={RCON_PORT}
rcon.password={RCON_PW}
function-permission-level=4
spawn-protection=0
view-distance={os.environ.get("SLF_VIEW", "6")}
simulation-distance=4
pause-when-empty-seconds=-1
gamemode=survival
difficulty=normal
level-type=minecraft:flat
spawn-monsters=false
"""
OPTIONS = f"""version:4669
guiScale:3
renderDistance:{os.environ.get("SLF_VIEW", "6")}
simulationDistance:5
pauseOnLostFocus:false
onboardAccessibility:false
skipMultiplayerWarning:true
joinedFirstServer:true
tutorialStep:none
narrator:0
soundCategory_master:0.0
resourcePacks:["vanilla","file/SLF_Weapons","file/SLF"]
incompatibleResourcePacks:[]
fullscreen:false
"""


class Game:
    def __init__(self):
        self.env = dict(os.environ, DISPLAY=DISPLAY)
        self._rcon = None

    # -- control
    @property
    def rcon(self) -> Rcon:
        if self._rcon is None:
            self._rcon = Rcon(port=RCON_PORT, password=RCON_PW)
        return self._rcon

    def cmd(self, command: str) -> str:
        return self.rcon.cmd(command)

    def as_player(self, command: str) -> str:
        """Run a command as the player, at the player (like typing it, but without chat feedback)."""
        return self.cmd(f"execute as {PLAYER} at @s run {command}")

    def key(self, *keys: str) -> None:
        """Press keys in the client window: key("e"), key("Escape"), key("F3+t")."""
        subprocess.run(["xdotool", "key", *keys], env=self.env)

    def click(self, button: int = 1, x: int | None = None, y: int | None = None) -> None:
        if x is not None:
            subprocess.run(["xdotool", "mousemove", str(x), str(y)], env=self.env)
        subprocess.run(["xdotool", "click", str(button)], env=self.env)

    def shot(self, name: str, crop: str | None = None) -> Path:
        """Screenshot the whole screen (1920x1080) to name.png; crop e.g. "900x500+510+200"."""
        out = Path(f"{name}.png").resolve()
        subprocess.run(["import", "-window", "root", str(out)], env=self.env, check=True)
        if crop:
            subprocess.run(["convert", str(out), "-crop", crop, "+repage", str(out)], check=True)
        return out

    # -- setup
    def _display(self) -> None:
        lock = Path(f"/tmp/.X{DISPLAY.lstrip(':')}-lock")
        pid = lock.read_text().strip() if lock.exists() else ""
        if not (pid.isdigit() and Path(f"/proc/{pid}").exists()):      # no X server there (or a stale lock)
            lock.unlink(missing_ok=True)
            subprocess.Popen(["Xvfb", DISPLAY, "-screen", "0", "1920x1080x24", "-nolisten", "tcp"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            time.sleep(1.5)

    def _copy_packs(self) -> None:
        for name, src in PACKS["data"]:
            dst = SRV / "world" / "datapacks" / name
            shutil.rmtree(dst, ignore_errors=True)
            if src.exists():
                shutil.copytree(src, dst)
        for name, src in PACKS["resource"]:
            dst = CLI / "resourcepacks" / name
            shutil.rmtree(dst, ignore_errors=True)
            if src.exists():
                shutil.copytree(src, dst)

    def start(self) -> None:
        if not (HOME / "server.jar").exists():
            raise SystemExit(f"run tests/live/client/fetch.py first (nothing in {HOME})")
        self.stop()
        self._display()
        shutil.rmtree(SRV, ignore_errors=True)
        SRV.mkdir(parents=True)
        CLI.mkdir(parents=True, exist_ok=True)
        shutil.copy(HOME / "server.jar", SRV / "server.jar")
        (SRV / "eula.txt").write_text("eula=true\n")
        (SRV / "server.properties").write_text(PROPS)
        (CLI / "options.txt").write_text(OPTIONS)
        if os.environ.get("SLF_WORLD"):                                    # a world folder to open instead of a fresh flat one
            shutil.copytree(os.environ["SLF_WORLD"], SRV / "world", ignore=shutil.ignore_patterns("session.lock", "datapacks", "resourcepacks"))
        self._copy_packs()
        log = open(SRV / "run.log", "w")
        subprocess.Popen([JAVA, "-Xmx3G", "-jar", "server.jar", "nogui"], cwd=SRV, stdin=subprocess.DEVNULL,
                         stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(360):
            if "RCON running on" in (SRV / "run.log").read_text(errors="replace"):
                break
            time.sleep(0.5)
        else:
            raise SystemExit(f"server did not start: see {SRV / 'run.log'}")
        self._client()
        for _ in range(600):
            if PLAYER in self.cmd("list"):
                break
            time.sleep(1)
        else:
            raise SystemExit(f"client did not join: see {CLI / 'run.log'}")
        time.sleep(4)
        for c in ("gamerule send_command_feedback false", "gamerule log_admin_commands false",
                  "gamerule spawn_monsters false", "gamerule advance_time false", "time set 6000", "weather clear",
                  f"op {PLAYER}", "kill @e[type=minecraft:slime]", f"tp {PLAYER} 0.5 -60 0.5 180 0"):
            self.cmd(c)
        print("game: ready (player Holo at 0 -60 0 in a flat world)")

    def _client(self) -> None:
        c = HOME / "client"
        import json
        launch = json.loads((c / "launch.json").read_text())
        nat = c / "natives"
        args = [JAVA, "-Xmx3G", "--sun-misc-unsafe-memory-access=allow", "--enable-native-access=ALL-UNNAMED",
                f"-Djava.library.path={nat}", f"-Dorg.lwjgl.librarypath={nat}",
                f"-Dorg.lwjgl.system.SharedLibraryExtractPath={nat}/lwjgl", f"-Djna.tmpdir={nat}/jna",
                f"-Dio.netty.native.workdir={nat}/netty", "-cp", (c / "classpath.txt").read_text(),
                launch["mainClass"], "--username", PLAYER, "--version", launch["version"],
                "--gameDir", str(CLI), "--assetsDir", str(c / "assets"), "--assetIndex", launch["assetIndex"],
                "--uuid", str(uuid.uuid3(uuid.NAMESPACE_OID, f"OfflinePlayer:{PLAYER}")).replace("-", ""),
                "--accessToken", "0", "--versionType", "release", "--width", "1920", "--height", "1080",
                "--quickPlayMultiplayer", f"127.0.0.1:{PORT}"]
        env = dict(self.env, LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe")
        subprocess.Popen(args, cwd=CLI, env=env, stdin=subprocess.DEVNULL, stdout=open(CLI / "run.log", "w"),
                         stderr=subprocess.STDOUT, start_new_session=True)

    def reload(self) -> None:
        """New functions, fonts and textures without restarting (dialog files need start())."""
        self._copy_packs()
        print(self.cmd("reload"))
        self.key("F3+t")
        time.sleep(20)

    def stop(self) -> None:
        subprocess.run(["pkill", "-f", "net.minecraft.client.main.Main"], capture_output=True)
        for pid in subprocess.run(["pgrep", "-f", "server.jar nogui"], capture_output=True, text=True).stdout.split():
            try: ours = os.path.realpath(f"/proc/{pid}/cwd") == os.path.realpath(SRV)   # other servers (live tests, your own) keep running
            except OSError: continue
            if ours: os.kill(int(pid), signal.SIGTERM)
        self._rcon = None
        time.sleep(3)


if __name__ == "__main__":
    g = Game()
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "start":
        g.start()
    elif what == "reload":
        g.reload()
    elif what == "stop":
        g.stop()
    elif what == "shot":
        print(g.shot(sys.argv[2]))
    elif what == "cmd":
        print(g.cmd(sys.argv[2]))
    else:
        print(__doc__)
