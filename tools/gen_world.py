"""The world map of SLF.Mine, made by script (needs numpy and Pillow):

    python tools/gen_world.py continent [out.png]          the whole continent (tools/world_map.json), with walking times
    python tools/gen_world.py plan [out.png] [scale]       the first region (tools/world/plan.json), drawn from the land itself
    python tools/gen_world.py heightmap [folder]           the land as pictures WorldPainter (and others) can import: heights (16 bit), biomes
    python tools/gen_world.py whole [folder] [WorldPainter]  the whole continent as land to look at (a proposal, see world/whole.py): heights, grounds, a view; with WorldPainter's folder also a .world file
    python tools/gen_world.py map [out.png] [area]         a piece as it is built, seen from above (no game needed)
    python tools/gen_world.py world [out.zip] [area]       a piece as a world for a server or singleplayer, with the packs inside; needs the server of tests/live
    python tools/gen_world.py repack old.zip new.zip       a finished world with the packs as they are now, in a minute (the land and what stands on it are kept)

An area is x0,z0,x1,z1 in blocks (default: from the coast by Firstia to the western edge of the Diremarsh). Nothing of what this makes belongs in the repo.
How it works and how to change the land or the town: tools/world/README.md
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world import land, picture  # noqa: E402

AREA = (-3024, -512, 704, 1040)


def strip(z):
    """256 rows of the map, for one of heightmap's workers."""
    import numpy as np
    here = strip.land = getattr(strip, "land", None) or land.Land(); x0, _, x1, z1 = here.box; F = here.fields(*np.meshgrid(np.arange(x0, x1), np.arange(z, min(z + 256, z1)))); return (np.clip(F["height"], 0, 255.9) * 256).astype(np.uint16), F["biome"].astype(np.uint8)


def heightmap(folder):
    """height.png: 16 bit grey, 256 steps to a block, 0 = y 0. biome.png: one number per biome (land.BIOMES)."""
    import concurrent.futures as cf
    import numpy as np
    from PIL import Image
    folder.mkdir(parents=True, exist_ok=True); x0, z0, _, z1 = land.Land().box
    with cf.ProcessPoolExecutor() as ex: H, B = zip(*ex.map(strip, range(z0, z1, 256)))
    Image.fromarray(np.vstack(H)).save(folder / "height.png"); Image.fromarray(np.vstack(B)).save(folder / "biome.png")
    (folder / "readme.txt").write_text(f"height.png: one pixel is one block, the top left one is x {x0}, z {z0}. Grey value / 256 = y of the ground (0 to 255); water stands at y {land.WATER}.\nbiome.png: " + ", ".join(f"{i} = {b}" for i, b in enumerate(land.BIOMES)) + "\n", encoding="utf-8")


def main(argv):
    what = argv[0] if argv else ""; out = Path(argv[1]) if len(argv) > 1 else None
    if what == "continent": print(picture.continent(out or Path("slf_continent.png")))
    elif what == "plan": print(picture.region(land.Land(float(argv[2]) if len(argv) > 2 else None), out or Path("slf_plan.png")))
    elif what == "heightmap": heightmap(out or Path("slf_heightmap"))
    elif what == "whole":
        from world import whole
        f = out or Path("slf_whole"); _, H, G = whole.make(f); whole.view(H, G).save(f / "view.png")
        if len(argv) > 2: whole.worldpainter(f, argv[2])
    elif what in ("map", "world"):
        from world import build
        area = tuple(int(v) for v in argv[2].split(",")) if len(argv) > 2 else build.whole(AREA); piece = build.World(area, "picture" if what == "map" else "chunks")
        if what == "map": piece.image.save(out or Path("slf_map.png"))
        else:
            from world import pack
            pack.world(piece, out or Path("SLF.Mine_World.zip"))
    elif what == "repack" and len(argv) == 3:
        from world import pack
        pack.repack(out, Path(argv[2]))
    else: print(__doc__); return 1
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
