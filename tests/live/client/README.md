# Real-client checks

The file tests (`tests/test_*.py`) check what the pack writes, and `tests/live/` drives a real server with a protocol
bot. Neither can *see* the game. These tools run a real Minecraft client next to the server, on a virtual screen,
so you can look at what players see: fonts, banners, dialog windows, the HUD, the hotbar. Every UI change in the pack
so far was checked this way before its pull request.

Linux only (it was built in a Claude Code cloud session).

## Setup (once)

- Java 25 (`SLF_JAVA` or `java` on the PATH), Python 3 with Pillow.
- `Xvfb`, `xdotool`, ImageMagick (`import`, `convert`) and Mesa (software OpenGL):
  `apt-get install -y xvfb xdotool imagemagick libgl1-mesa-dri`
- The game: `python tests/live/client/fetch.py` downloads 26.2's server, client, libraries and assets (no sounds,
  about 250 MB) into `$SLF_CLIENT_DIR` (default `~/.cache/slf-client`), checking every file's SHA-1. It needs
  `piston-meta.mojang.com`, `piston-data.mojang.com`, `libraries.minecraft.net` and
  `resources.download.minecraft.net`. In a cloud session these hosts must be allowed in the environment's network
  settings.

Running the game means accepting Mojang's EULA (the tools write `eula=true`).

## Use

```
python tests/live/client/game.py start           # fresh flat world with both packs; the client "Holo" joins
python tests/live/client/scenes.py level boss    # run scenes, saving screenshots in the current folder
python tests/live/client/game.py cmd "time set night"
python tests/live/client/game.py shot look       # look.png
python tests/live/client/game.py reload          # after regenerating: /reload and F3+T
python tests/live/client/game.py stop
```

`scenes.py` has a scene for every piece of UI (`hud level class boss status menu stats skills quests damage
showcase`); copy one to check something new. From Python: `from game import Game; g = Game()`, then `g.cmd()`,
`g.as_player()`, `g.key()`, `g.click()`, `g.shot()`.

## Gotchas found along the way

- **Dialog files load when the world starts.** After changing anything under `data/slf/dialog/`, run `start`
  again; `reload` isn't enough. Functions, fonts and textures do reload.
- **The game drops font glyphs bigger than 256 x 256 px** and draws a box instead. Slice wide art (see
  `tools/gen_ui.py`'s fanfare banners); `tests/test_ui.py` checks every glyph.
- **A macro line (`$...`) must contain a `$(variable)`,** or the whole function fails to load (the log says
  "No variables in macro"). `tests/test_menu.py` checks the generated ones.
- **An unset score reads as 0 in `scoreboard players operation`.** Cooldowns compared with `time query gametime`
  need an explicit "never" value, or a new world's first minute looks like "just happened".
- **Two `/trigger` presses in the same tick** become one (the second value wins). Wait a tick between them in
  scripts; real players can't click that fast.
- The client log is `$SLF_CLIENT_DIR/run/client/run.log` and the server's is `.../run/server/run.log`.
