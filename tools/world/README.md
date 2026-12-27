# The world map

`python tools/gen_world.py` makes the land of SLF.Mine from [`plan.json`](plan.json). It needs Python with numpy and Pillow.

| Command | What you get |
|---|---|
| `plan [out.png] [scale]` | The plan as a picture, with the walking times for three sizes |
| `map [out.png] [area]` | A piece as it is built, seen from above, in seconds |
| `world [out.zip] [area]` | A piece as a singleplayer world with both packs inside. Needs the server of [tests/live](../../tests/live/README.md) (`SLF_JAVA`, `SLF_MC_SERVER_DIR`) |
| `heightmap [folder]` | Heights (16 bit) and biomes as pictures, to import into WorldPainter |

An area is `x0,z0,x1,z1` in blocks, on whole chunks (default: `-432,-288,336,288`, Firstia and the
forest's edge). World files, pictures and reference art do not go into the repo.

**The layout is a proposal**, joined from the two maps shown in the anime. Nothing depends on where things stand: change a number and run it again.

## Changing it

- **Bigger or smaller land:** `scale` in `plan.json` (blocks to a map unit). Towns keep their size.
- **Moving things:** `places`, `roads`, `forests`, `mountains`, `marsh`, `lakes`, `rivers` are lists of corners in map units: x east, z south, Firstia at 0,0.
- **Firstia:** `firstia.py` lists every house, stall, field, street and person by position. `python -m unittest tests/test_world.py` says when two of them
  stand in each other, or when the wall has a hole.
- **Its wall:** `WALLS` in `firstia.py`: `simple` (low field stone, timber gates) or `castle` (high, with towers and gatehouses; `walls.py`).
- **How a house looks:** `houses.py`; trees and rocks: `trees.py`; ground, water, heights: `land.py`.

## How it works

`land.py` turns the plan into heights and biomes, for any piece, always the same. `build.py` lays the ground, then the town, then woods and grass, in
memory. `anvil.py` writes that as region files. `pack.py` lets the real server load every chunk once (light, fences joining up), places the townsfolk
and the marks (`slf:area/set/firstia`, `slf:wanderer/set_firstia_inn`, `slf:wanderer/set_forest`), and zips the world.

- Heights: water at y 62, Firstia's ground at 71. Around a piece built alone lies flat grass at y 70.
- Biomes are vanilla ones (`forest`, `dark_forest`, `swamp`...), because the pack's monsters, bosses and mud look for those.
- To look at it in the real client: `SLF_KEEP_WORLD=<folder>` with `world` keeps the world as a folder; then `SLF_WORLD=<folder> python tests/live/client/game.py start`.
- Not done yet: a piece holds y 48 to 175 (`Canvas` in `canvas.py`), so make that taller before building a piece with mountains in it. The rope bridge and
  Secondil are only on the plan.
