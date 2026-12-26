"""The palace on the giant tree (tools/gen_palace.py)."""
import gzip, json, re, sys, unittest
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_blocks as G, gen_palace as P  # noqa: E402

ST, FN = ROOT / "data_pack/data/slf/structure/palace", ROOT / "data_pack/data/slf/function/build/palace"
OPEN = {None, "minecraft:air", "minecraft:lantern", "minecraft:lantern[hanging=true]", "minecraft:light[level=12]", "minecraft:light[level=14]"}


class TestPalace(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.roof = P.plan()

    def floor(self, x, y, z):
        """How high you stand in this cell, in half blocks above its bottom: 0 for an open one, None for one you can't enter."""
        b = P.names[P.at(x, y, z)]
        return 0 if b in OPEN else 1 if "slab[type=bottom]" in (b or "") or "_stairs[" in b or b.endswith("_slab") else None

    def test_you_can_walk_from_the_grass_to_vysache(self):
        """Half a block up at a time, or one step of a stair (no jumping), with two blocks of headroom."""
        lo, hi = P.LO, P.HI; inside = lambda x, y, z: lo[0] < x < hi[0] and -1 < y < hi[1] - 3 and lo[2] < z < hi[2]
        def spots(x, z, h):                             # where you can stand in this column, near half-height h
            for t in range(h - 3, h + 3):
                y, half = divmod(t, 2)
                if not inside(x, y, z) or t == h + 2 and not (half and "_stairs[" in (P.names[P.at(x, y, z)] or "")): continue
                here = self.floor(x, y, z)
                if half and here == 1 or not half and here == 0 and (y == 0 or self.floor(x, y - 1, z) is None):
                    if all(self.floor(x, y + k, z) == 0 for k in ((1, 2) if half else (1,))): yield t
        start = (0, 0, -50); seen = {start}; todo = deque([start])
        while todo:
            x, t, z = todo.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for u in spots(x + a, z + b, t):
                    s = (x + a, u, z + b)
                    if s not in seen: seen.add(s); todo.append(s)
        kx, kz = P.KEEP
        for what, s in {"the door in the trunk": (0, 0, -20), "the ledge": (0, 60, -42), "the yard": (0, 92, -22), "the veranda": (15, 96, -17), "the front hall": (0, 96, -9), "Vysache's hall": (kx, 96, kz)}.items(): self.assertTrue(s in seen, what)

    def test_our_blocks_make_a_chessboard(self):
        """Each kind of mushroom block on its own half of the spots, and in the state that the game turns into the right one."""
        text = "".join((FN / "piece.mcfunction").read_text().splitlines(True))
        for t in range(4):
            for f in ST.glob(f"o{t}_*.nbt"): self.assertIn(f"slf:palace/o$(n){f.stem[2:]} ", text)
        ring = ("north", "east", "south", "west")
        for b in G.BLOCKS:
            for k in range(4):
                saved = P.turned(b, k); self.assertEqual({**{ring[(i + k) % 4]: saved[d] for i, d in enumerate(ring)}, "up": saved["up"], "down": saved["down"]}, G.STATE[b])

    def test_the_files_fit_together(self):
        for f in re.findall(r"slf:palace/(\S+) ", (FN / "piece.mcfunction").read_text() + (FN / "clear.mcfunction").read_text()):
            for n in range(4):
                p = ST / (f.replace("$(n)", str(n)) + ".nbt"); self.assertTrue(p.exists(), p.name); self.assertEqual(gzip.decompress(p.read_bytes())[:3], b"\x0a\0\0")
        self.assertLess(sum(p.stat().st_size for p in ST.glob("*.nbt")), 2_000_000)
        m = json.loads((ROOT / "resource_pack/assets/slf/models/build/palace.json").read_text()); self.assertLess(sum(len(e["faces"]) for e in m["elements"]), 4200)
        for t in m["textures"].values(): self.assertTrue(t.startswith("minecraft:") or (ROOT / "resource_pack/assets/slf/textures" / f"{t[4:]}.png").exists(), t)

    def test_nothing_reaches_below_the_world_on_the_flattest_ground(self): self.assertGreaterEqual(P.LO[1], -4)


if __name__ == "__main__":
    unittest.main()
