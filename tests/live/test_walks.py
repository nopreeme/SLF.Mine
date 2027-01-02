"""The townsfolk who walk about (tools/gen_walks.py) in a real server: on a bare floor where Firstia's streets are. About a minute and a half.

    python -m unittest tests.live.test_walks -v          (setup: tests/live/README.md)
"""
import math, os, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tests" / "live"), str(ROOT / "tools")]
import gen_walks  # noqa: E402

TOWN = gen_walks.towns()["firstia"]; LEGS = gen_walks.legs(TOWN); FOLK = sum(TOWN["folk"].values())
S = None


def setUpModule():
    global S
    if not os.environ.get("SLF_MC_SERVER_DIR"): raise unittest.SkipTest("SLF_MC_SERVER_DIR is not set")
    from harness import LiveServer
    S = LiveServer(); S.__enter__(); S.cmd("gamerule spawn_monsters false"); S.cmd("gamemode creative TestBot"); S.cmd("difficulty peaceful"); S.cmd("forceload add -96 -64 95 63")
    for _ in range(120):
        if "passed" in S.cmd("execute if loaded -90 72 -60 if loaded 90 72 60 if loaded -90 72 60 if loaded 90 72 -60 if loaded 0 72 0"): break
        S.wait_ticks(10)
    for y, block in ((71, "stone"), (72, "air"), (73, "air"), (74, "air")): S.cmd(f"fill -84 {y} -52 84 {y} 52 {block}")
    S.cmd("kill @e[type=!player]"); far(); S.cmd("execute positioned 0 72 0 run function slf:area/set/firstia")


def tearDownModule():
    if S: S.__exit__(None, None, None)


def far(): S.cmd("tp TestBot 400 200 400"); S.cmd("effect give TestBot slow_falling infinite 0 true"); S.wait_ticks(5)
def count(sel): m = re.search(r"Count: (\d+)", S.cmd(f"execute if entity @e[{sel}]")); return int(m[1]) if m else 0
def spots(sel="tag=slf.walker"): return [tuple(map(float, m)) for m in re.findall(r"\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]", S.cmd(f"execute as @e[{sel}] run data get entity @s Pos"))]
def one(sel, objective): m = re.search(r" has (-?\d+) ", S.cmd(f"scoreboard players get @e[{sel},limit=1] {objective}")); return int(m[1]) if m else None
def until(what, seconds):
    for _ in range(int(seconds * 4)):
        if what(): return True
        S.wait_ticks(2)
    return bool(what())


def off_the_way(x, z):
    """How far from the nearest line somebody may walk on."""
    best = 99
    for a in LEGS:
        for n, _ in a["next"]:
            b = LEGS[n]; dx, dz = b["x"] - a["x"], b["z"] - a["z"]; t = max(0, min(1, ((x - a["x"]) * dx + (z - a["z"]) * dz) / (dx * dx + dz * dz))); best = min(best, math.hypot(a["x"] + dx * t - x, a["z"] + dz * t - z))
    return best


class Walks(unittest.TestCase):
    def setUp(self):
        """A player in the square, and everybody there."""
        S.cmd("gamemode creative TestBot"); S.cmd("tp TestBot 0.5 80 20.5"); S.cmd("fill 0 79 20 0 79 20 glass"); self.assertTrue(until(lambda: count("tag=slf.walker") == FOLK, 15), "the walkers did not come"); S.cmd("tag @e remove test")

    def one_walking(self):
        """Somebody on a long straight way gets the tag test."""
        for _ in range(60):
            S.cmd("execute as @e[tag=slf.walker,tag=slf.walk_on,tag=!slf.walk_off,scores={slf.walk_left=50..,slf.walk_wait=..0},limit=1] run tag @s add test")
            if count("tag=test"): return
            S.wait_ticks(10)
        self.fail("nobody is walking")

    def test_they_walk_on_their_ways_and_their_click_areas_come_along(self):
        before = spots(); S.wait_ticks(60); after = spots(); self.assertEqual(len(after), FOLK)
        self.assertGreater(sum(math.dist(a, b) > 1 for a, b in zip(before, after)), FOLK // 4)
        self.assertEqual({y for _, y, _ in after}, {72.0})
        for x, _, z in spots("tag=slf.walker,tag=!slf.walk_off"): self.assertLess(off_the_way(x, z), 0.3, (x, z))
        self.assertEqual(count("tag=slf.npc_touch"), FOLK); S.wait_ticks(45); self.assertEqual(count("tag=slf.npc_touch"), FOLK)
        S.cmd("execute as @e[tag=slf.walker] at @s unless entity @e[tag=slf.npc_touch,distance=..0.1] run tag @s add test"); self.assertEqual(count("tag=test"), 0, "a click area stayed behind")

    def test_a_walker_stops_for_a_talk_and_goes_on_afterwards(self):
        self.one_walking(); leg = one("tag=test", "slf.walk"); S.cmd("execute at @e[tag=test] run tp TestBot ^2 ^ ^1"); S.as_player("function slf:npc/talk_nearest"); S.wait_ticks(4)
        here = spots("tag=test"); self.assertIn("passed", S.cmd("execute if entity @e[tag=test,tag=slf.walk_talk]")); S.wait_ticks(60); self.assertEqual(spots("tag=test"), here)
        self.assertIn("passed", S.cmd("execute as @e[tag=test] at @s facing entity TestBot feet positioned ^ ^ ^1 rotated as @s positioned ^ ^ ^-1 if entity @s[distance=..0.5]"), "it does not look at the player")
        self.assertGreaterEqual(S.score("slf.talk"), 1); S.as_player("function slf:talk/leave"); S.cmd("tp TestBot 0.5 80 20.5")
        self.assertTrue(until(lambda: spots("tag=test") != here, 10), "it never went on"); self.assertEqual(count("tag=test,tag=slf.looking"), 0)
        S.wait_ticks(20); (x, _, z), = spots("tag=test"); self.assertLess(off_the_way(x, z), 0.3); self.assertEqual(one("tag=test", "slf.walk"), leg)

    def test_who_finds_the_way_shut_turns_round(self):
        self.one_walking(); leg = one("tag=test", "slf.walk"); S.cmd("execute as @e[tag=test] at @s run fill ^-2 ^ ^3 ^2 ^1 ^3 oak_planks"); S.cmd("execute as @e[tag=test] at @s run summon marker ^ ^ ^3 {Tags:[test_wall]}")
        try:
            self.assertTrue(until(lambda: one("tag=test", "slf.walk") == LEGS[leg]["back"], 8), "it did not turn"); self.assertTrue(until(lambda: count("tag=test,tag=!slf.walk_off"), 40), "it did not get back"); (x, _, z), = spots("tag=test"); self.assertLess(off_the_way(x, z), 0.3)
        finally: S.cmd("execute at @e[tag=test_wall] run fill ~-3 72 ~-3 ~3 73 ~3 air"); S.cmd("kill @e[tag=test_wall]")

    def test_a_walker_goes_round_a_player_who_stands_in_the_way(self):
        self.one_walking(); leg = one("tag=test", "slf.walk"); S.cmd("execute at @e[tag=test] run tp TestBot ^ ^ ^2.5"); near = 9; p = re.search(r"\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]", S.cmd("data get entity TestBot Pos")); S.cmd("execute as @e[tag=test] at @s run summon marker ^ ^ ^5 {Tags:[test_past]}")
        past = lambda: count("tag=test") and "passed" in S.cmd("execute at @e[tag=test_past] if entity @e[tag=test,distance=..1]")
        for _ in range(60):
            (x, _, z), = spots("tag=test"); near = min(near, math.hypot(x - float(p[1]), z - float(p[3])))
            if past(): break
            S.wait_ticks(1)
        self.assertTrue(past(), "it did not get past"); self.assertGreater(near, 0.6, "it walked through the player"); self.assertEqual(one("tag=test", "slf.walk"), leg)
        S.cmd("kill @e[tag=test_past]"); S.cmd("tp TestBot 0.5 80 20.5"); self.assertTrue(until(lambda: count("tag=test,tag=!slf.walk_off"), 40), "it did not get back to its line")

    def test_nothing_moves_far_from_players_and_the_town_empties(self):
        self.one_walking(); S.cmd("tp TestBot 0.5 190 0.5"); S.cmd("effect give TestBot levitation 5 0 true"); S.wait_ticks(25); self.assertEqual(count("tag=slf.walk_on"), 0); a = spots(); S.wait_ticks(20); self.assertEqual(spots(), a)
        far(); self.assertTrue(until(lambda: count("tag=slf.walker") == 0, 20)); S.wait_ticks(25); self.assertEqual(count("tag=slf.npc_touch"), 0); self.assertEqual(S.score("slf.walk", "#on"), 0)

    def test_a_reload_makes_no_second_set(self):
        S.cmd("reload"); S.wait_ticks(80); self.assertEqual(count("tag=slf.walker"), FOLK); self.assertEqual(count("tag=slf.npc_touch"), FOLK)
        # somebody left over from an earlier visit (saved in a chunk that wasn't loaded when the town emptied) goes
        S.cmd("scoreboard players remove @e[tag=slf.walker,limit=1] slf.walk_gen 1"); S.wait_ticks(45); self.assertEqual(count("tag=slf.walker"), FOLK - 1); self.assertEqual(count("tag=slf.npc_touch"), FOLK - 1)
        S.cmd("scoreboard players set #firstia.left slf.walk 1"); S.wait_ticks(100)

    def test_only_where_the_town_stands(self):
        S.cmd("kill @e[tag=slf.area.firstia]"); self.assertTrue(until(lambda: count("tag=slf.walker") == 0, 20)); S.cmd("execute positioned 0 72 0 run function slf:area/set/firstia")


if __name__ == "__main__":
    unittest.main()
