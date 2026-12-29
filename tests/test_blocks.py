"""The building blocks and ready-made buildings (tools/gen_blocks.py, tools/gen_buildings.py)."""
import json, re, sys, unittest
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_blocks as G, gen_buildings as B  # noqa: E402

A, D = ROOT / "resource_pack" / "assets", ROOT / "data_pack" / "data"
STATES = [dict(zip(G.SIDES, v)) for v in product(("true", "false"), repeat=6)]


def shown(kind, state):
    ok = lambda w: any(ok(q) for q in w["OR"]) if "OR" in w else all(state[k] == v for k, v in w.items())
    return [e["apply"] for e in json.loads((A / "minecraft" / "blockstates" / f"{kind}.json").read_text())["multipart"] if ok(e["when"])]


class TestBlocks(unittest.TestCase):
    def test_every_block_has_a_state_of_its_own(self):
        self.assertEqual(len({(b in G.STEMS, *s.values()) for b, s in G.STATE.items()}), len(G.BLOCKS))
        for b, s in G.STATE.items():                    # a huge mushroom has pores below, and never the cap on two sides across from each other, so these can't grow anywhere
            if b in G.STEMS: self.assertNotEqual([s[k] for k in G.SIDES], ["true"] * 4 + ["false"] * 2, b)                 # (a stem grows only so: bark all round, pores above and below)
            if b in G.STEMS and s["up"] == "true": self.assertEqual((s["down"], [s[k] for k in G.SIDES[:4]].count("false")), ("false", 1), b); continue
            self.assertEqual(s["up"], "false", b); self.assertTrue(s["down"] == "true" or s["west"] == s["east"] == "true" or s["north"] == s["south"] == "true", b)

    def test_ordinary_mushroom_blocks_look_as_in_the_game(self):
        for kind in (*G.TYPES, G.STEM):
            for s in STATES:
                got = shown(kind, s)
                if s in [G.STATE[b] for b in G.ours(kind)]: self.assertEqual(len(got), 1); continue
                self.assertEqual(len(got), 6)
                want = {(f"minecraft:block/{kind}" if s[k] == "true" else "minecraft:block/mushroom_block_inside", *G.TURN[k].items()) for k in G.SIDES}
                self.assertEqual({(m["model"], *[(k, m[k]) for k in ("x", "y") if k in m]) for m in got}, want, s)

    def test_models_and_textures_exist(self):
        models = [m["model"] for kind in (*G.TYPES, G.STEM) for b in G.ours(kind) for a in shown(kind, G.STATE[b]) for m in (a if isinstance(a, list) else [a])] + [f"slf:build/{p.stem}" for p in (A / "slf" / "models" / "build").glob("*.json")]
        for m in models:
            for t in json.loads((A / "slf" / "models" / f"{m[4:]}.json").read_text())["textures"].values(): self.assertTrue(t.startswith("minecraft:") or (A / "slf" / "textures" / f"{t[4:]}.png").exists(), t)

    def test_roofs_are_light_and_within_the_model_limits(self):
        for p in (A / "slf" / "models" / "build").glob("*.json"):
            if p.stem == "palace": continue                # one model for a whole palace: tests/test_palace.py
            els = json.loads(p.read_text())["elements"]; self.assertLessEqual(sum(len(e["faces"]) for e in els), 500, p.stem)
            for e in els:
                self.assertTrue(all(-16 <= v <= 32 for v in e["from"] + e["to"]), p.stem)
                if "rotation" in e: self.assertNotEqual(abs(e["rotation"]["angle"]), 45, "exactly 45 degrees shades some faces as walls")

    def test_buildings_alternate_the_two_mushroom_blocks(self):
        for bid in B.BUILDINGS:
            for line in (D / "slf" / "function" / "build" / "make" / f"{bid}.mcfunction").read_text().splitlines():
                m = re.match(r"\$setblock \^(-?\d*) \^(-?\d*) \^(-?\d*) minecraft:\$\((a|b)\)", line)
                if m: self.assertEqual("ab"[sum(int(v or 0) for v in m.groups()[:3]) % 2], m[4], (bid, line))
                self.assertNotRegex(line, r"_mushroom_block")


if __name__ == "__main__":
    unittest.main()
