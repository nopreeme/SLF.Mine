"""The routes of the townsfolk who walk about (tools/town_walks.json, tools/gen_walks.py). That nothing stands in their way: tests/test_world.py; that they walk: tests/live/test_walks.py."""
import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
import gen_walks  # noqa: E402

FN = ROOT / "data_pack" / "data" / "slf" / "function" / "npc"


class TestWalks(unittest.TestCase):
    def test_everybody_can_get_everywhere_and_never_has_to_stop(self):
        for name, town in gen_walks.towns().items():
            L = gen_walks.legs(town); self.assertEqual({e["to"] for e in L}, {*town["points"], *town["spots"]}, name)
            for e in L: self.assertTrue(e["next"]); self.assertEqual((L[e["back"]]["from"], L[e["back"]]["to"]), (e["to"], e["from"]))
            seen, todo = {0}, [0]
            while todo:
                for n, _ in L[todo.pop()]["next"]:
                    if n not in seen: seen.add(n); todo.append(n)
            self.assertEqual(len(seen), len(L), f"{name}: some ways are never walked")

    def test_spots_are_dead_ends(self):
        """(a walker arrives there in the middle of the way and turns round)"""
        for town in gen_walks.towns().values():
            for s in town["spots"]: self.assertEqual(sum(w.split().count(s) for w in town["ways"]), 1, s); self.assertIn(town["spots"][s][2], gen_walks.YAW)

    def test_only_general_townsfolk_walk(self):
        for town in gen_walks.towns().values():
            for who in town["folk"]: self.assertIn("slf.npc_folk", (FN / "body" / f"{who}.mcfunction").read_text(encoding="utf-8"), who)

    def test_the_checker_and_the_game_agree_on_what_one_walks_through(self):
        tags = ROOT / "data_pack/data/slf/tags/block"; game = {v.split(":")[1] for f in ("walk_through", "passable") for v in json.loads((tags / f"{f}.json").read_text())["values"]}
        flowers = {"poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "pink_tulip", "white_tulip"} if "small_flowers" in game else set()
        self.assertEqual(set(gen_walks.OPEN) - game - flowers, set())


if __name__ == "__main__":
    unittest.main()
