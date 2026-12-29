"""The road from Firstia to Thirdrema: does what it pays lead to the levels it asks for, at the normal pace of EXP?

Reads the level curve, the quest rewards and the monsters' numbers from the data pack itself, and walks the road with a modest number of fights.
Whoever changes one of them sees here what it does to the others. The table it expects is in README ("Levelling") and ALPHA.md."""
import pathlib, re, unittest

F = pathlib.Path(__file__).resolve().parent.parent / "data_pack" / "data" / "slf" / "function"
read = lambda rel: (F / f"{rel}.mcfunction").read_text(encoding="utf-8")


def need(level):
    """EXP from this level to the next, as stats/exp_next works it out."""
    if m := re.search(rf"slf\.level matches {level} run return run scoreboard players set @s slf\.exp_next (\d+)", read("stats/exp_next")): return int(m[1])
    return 5000 if level >= 40 else 210 * level - 3400 if level >= 20 else 60 * level - 400


def pays(rel): return sum(int(n) for n in re.findall(r"scoreboard players add @s slf\.exp (\d+)", read(rel)))
def kills(n, level): return n * (level + 2)                         # mob/kill_process: its level, and 2 for any kill


def stats(mob, level):
    """Health and attack of a monster at a level, from its convert function."""
    t = read(f"mob/{mob}/convert"); hp = re.search(r"set #k slf\.tmp (\d+)\nscoreboard players operation #hp slf\.tmp \*= #k slf\.tmp\nscoreboard players add #hp slf\.tmp (\d+)", t)
    atk = re.search(r"set #k slf\.tmp (\d+)\nscoreboard players operation #atk slf\.tmp /= #k slf\.tmp\nscoreboard players add #atk slf\.tmp (\d+)", t)
    return int(hp[1]) * level + int(hp[2]), level // int(atk[1]) + int(atk[2])


class Road(unittest.TestCase):
    ROAD = (  # what, EXP, the levels one should have afterwards
        ("the Elder", lambda: pays("quest/turn_in/awaken"), (2, 3)),
        ("the herd", lambda: kills(3, 3) + pays("quest/turn_in/herd") + pays("quest/turn_in/serpent"), (4, 6)),
        ("the Guard Captain", lambda: kills(9, 5) + kills(2, 11) + pays("quest/turn_in/outskirts") + pays("quest/turn_in/brute"), (7, 9)),
        ("two goblin camps and twelve goblins on the way", lambda: kills(8, 6) + kills(2, 9) + 2 * pays("mob/camp/beaten") + kills(12, 7), (9, 11)),
        ("the snake, and the beef", lambda: pays("mob/area_boss_kill") + 17 + pays("quest/turn_in/guardian") + pays("quest/turn_in/delivery"), (12, 14)),
        ("Secondil", lambda: sum(pays(q) for q in ("quest/slept", "quest/turn_in/antidote", "quest/turn_in/watch", "quest/turn_in/bar")), (13, 15)),
        ("Garren's quests", lambda: sum(pays(q) for q in ("quest/garren/pickaxe_check", "quest/garren/splitblade_check", "quest/turn_in/miner", "quest/turn_in/reeds")) + kills(4, 16) + kills(7, 17), (16, 18)),
        ("twenty monsters of the marsh", lambda: kills(20, 17), (17, 19)),
        ("the Mud Digger", lambda: pays("mob/boss/mud_digger/killed") + 27 + pays("quest/turn_in/thirdrema"), (19, 21)))

    def test_the_road_pays_for_its_levels(self):
        level, exp = 1, 0
        for what, gain, (lo, hi) in self.ROAD:
            exp += gain()
            while exp >= need(level): exp -= need(level); level += 1
            with self.subTest(what): self.assertTrue(lo <= level <= hi, f"level {level} after {what}, expected {lo} to {hi}")

    def test_the_curve_never_falls(self):
        c = [need(n) for n in range(1, 99)]; self.assertEqual(c, sorted(c)); self.assertEqual((c[0], c[9], c[19], c[39]), (30, 200, 800, 5000))

    def test_a_level_can_be_felt(self):
        """A new player (Iron Sword: 7 damage, about 5.5 through a goblin's hide) beats a goblin of level 3 in 4 or 5 blows and one of level 9 in 8 or more."""
        for level, lo, hi in ((3, 4, 5), (6, 6, 7), (9, 8, 10)):
            hp, _ = stats("goblin", level); self.assertTrue(lo <= -(-hp // 5.5) <= hi, (level, hp))
        for mob, lo, hi in (("goblin", 3, 10), ("goblin_chief", 7, 13), ("orc", 10, 14), ("red_hat_goblin", 14, 22), ("almiraj", 3, 9), ("ground_sheep", 14, 20)):
            a, b = stats(mob, lo), stats(mob, hi); self.assertTrue(b[0] >= a[0] * 1.2 and b[1] > a[1], (mob, a, b))


class Herbs(unittest.TestCase):
    def test_every_kind_of_grass_has_them(self):
        """The first quest: tall grass is most of what grows round Firstia, and it once held none."""
        B = F.parents[2] / "data" / "minecraft" / "loot_table" / "blocks"
        for n in ("short_grass", "tall_grass", "fern", "large_fern"): t = (B / f"{n}.json").read_text(encoding="utf-8"); self.assertIn("wild_herb", t, n); self.assertIn("slf.q.awaken", t, n)


if __name__ == "__main__": unittest.main()
