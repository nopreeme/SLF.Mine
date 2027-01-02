"""End-to-end tests: a real player on a real 26.2 server, driven through the same triggers the menus use.

    set SLF_MC_SERVER_DIR=<folder with server.jar>
    set SLF_JAVA=<java 25 executable>
    python -m unittest tests.live.test_live -v

See tests/live/README.md. One server is started for the whole module.
"""
import json, math, os, re, sys, time, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import LiveServer, REPO, PORT
from mcbot import Bot, dialog_parts, plain
sys.path.insert(0, os.path.join(REPO, "tools"))
import gen_blocks as blocks, gen_buildings as buildings

S = None
HOME = None   # where the test player first spawned; every test starts from here


def setUpModule():
    global S
    if not os.environ.get("SLF_MC_SERVER_DIR"):
        raise unittest.SkipTest("SLF_MC_SERVER_DIR is not set; live tests need a 26.2 server.jar (see tests/live/README.md)")
    S = LiveServer(datapacks={"SLF": os.path.join(REPO, "data_pack")}).__enter__()
    S.wait_cycle()
    global HOME
    HOME = " ".join(str(v) for v in S.bot.pos)


def tearDownModule():
    if S: S.__exit__(None, None, None)


T1 = {"Swordsman": 1, "Fighter": 2, "Thief": 3, "Priest": 4, "Monk": 5, "Magician": 6, "Brawler": 20, "Mercenary": 30}
# evolution id -> (grant chain to become eligible, required level), from the class table (tools/gen_classes.py)
sys.path.insert(0, os.path.join(REPO, "tools")); import gen_armor_items, gen_classes, gen_items, gen_weapons
_JOB = {j[0]: j for j in gen_classes.JOBS}
def _chain(key): return (_chain(_JOB[key][6][0]) if _JOB[key][6] else []) + [key]
EVOLUTIONS = {j[1]: (_chain(j[6][0]), j[5]) for j in gen_classes.JOBS if j[5] is not None}


class Base(unittest.TestCase):
    def wait_for(self, check, seconds):
        for _ in range(seconds * 4):
            if check(): return True
            S.wait_ticks(5)
        return False

    def setUp(self):
        self.assertIsNone(S.bot.error, "test player lost its connection")
        S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect clear {S.player}")
        S.cmd(f"tp {S.player} {HOME}"); S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.mob]")
        # no altar carried over from an earlier test (an altar still being raised gives up at its next try)
        for k in ("pending", "placed"): S.cmd(f"scoreboard players set #altar_{k} slf.timer 0")
        S.cmd("scoreboard players set #karma_timer slf.karma_timer 0")   # karma decays once a minute: keep that out of the tests
        S.as_player("function slf:admin/reset_player"); S.as_player("function slf:talk/close"); S.wait_ticks(3)

    def hear(self, command):
        """Run command as the player and listen to the end of the talk it starts (page by page; an offer is left open for
        slf.quest). Returns what the talk box showed, page by page, as "[Title] text", then what is in chat."""
        S.as_player("function slf:talk/close"); mark = S.bot.mark(); S.as_player(command); S.wait_ticks(4); said = []
        while S.score("slf.talk"):
            page = S.bot.talk_page(); self.assertIsNotNone(page, "a talk without a talk box"); said.append(f"[{page[0]}] {page[1]}"); self.assertLess(len(said), 20)
            if "Jump" in page[1] and "Jump Leave" not in page[1]: S.as_player("function slf:talk/close")          # an offer
            else: S.as_player("function slf:talk/on")
            S.wait_ticks(3)
        return said + S.bot.chat_since(mark)

    def set(self, objective, value): S.cmd(f"scoreboard players set {S.player} {objective} {value}")

    def grant(self, *names):
        for n in names: S.as_player(f"function slf:class/grant/{n}")
        S.wait_ticks(3)

    def window(self, command, ticks=4):
        """Run command as the player; return (text, [(label, command)]) of what it showed: chat, and the dialog
        windows the client received (the Holo menus are dialogs). Registry dialogs are read from the pack."""
        mark, dmark = S.bot.mark(), S.bot.dialog_mark()
        S.as_player(command); S.wait_ticks(ticks)
        texts, clicks = [], []
        for name, nbt in S.bot.dialogs_since(dmark):
            if nbt is None and name.startswith("slf:"):
                f = os.path.join(REPO, "data_pack", "data", "slf", "dialog", name.split(":", 1)[1] + ".json")
                nbt = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else None
            if nbt is not None: dialog_parts(nbt, texts, clicks)
        texts += S.bot.chat_since(mark); clicks += S.bot.clicks_since(mark)
        return "\n".join(texts), [(l, c.lstrip("/")) for l, c in clicks]

    def click(self, label_part, menu_command):
        """Open a menu as the player, find the button whose label contains label_part, and run what it would run."""
        _, buttons = self.window(menu_command)
        match = [c for l, c in buttons if label_part in l]
        self.assertTrue(match, f"no button containing {label_part!r} in {[l for l, _ in buttons]}")
        text, _ = self.window(match[0])
        return text.split("\n")


class PackLoad(Base):
    def test_objectives_registered(self):
        out = S.cmd("scoreboard objectives list")
        for o in ("slf.class", "slf.level", "slf.exp", "slf.sp_points", "slf.focus", "slf.karma", "slf.menu", "slf.evolve", "slf.mana", "slf.stat.hp"):
            self.assertIn(f"[{o}]", out)

    def test_no_load_errors(self):
        log = S.read_log()
        bad = [l for l in log.splitlines() if ("ERROR" in l or "Failed to load" in l or "Couldn't parse" in l or "Couldn't load" in l)
               and "Yggdrasil Key Fetcher" not in l]   # the offline-mode test server may have no route to Mojang's key service
        self.assertEqual(bad, [])

    def test_new_player_is_greeted_with_class_menu(self):
        # the test player joined before any test ran: the very first chat lines are the welcome and the class menu
        text = "\n".join(S.bot.chat[:4])
        self.assertIn("Welcome to Shangri-La Frontier", text)
        self.assertIn("Choose Your Class", text)
        self.assertIn("slf.joined", S.tags())


class Menus(Base):
    def test_main_menu_without_class_offers_class_choice(self):
        _, clicks = self.window("trigger slf.menu")
        self.assertEqual([c for _, c in clicks], ["trigger slf.menu set 2"])

    def test_main_menu_with_class_links_everything(self):
        self.grant("swordsman")
        _, clicks = self.window("trigger slf.menu")          # the menu is the status window, with a button per page
        cmds = [c for _, c in clicks]
        for n in (3, 5, 9, 10): self.assertIn(f"trigger slf.menu set {n}", cmds)

    def test_menu_trigger_is_reenabled_after_use(self):
        for _ in range(3):
            out = S.as_player("trigger slf.menu"); self.assertIn("Triggered", out); S.wait_ticks(3)

    def test_status_sheet_shows_class_and_numbers(self):
        self.grant("fighter"); self.set("slf.sp_points", 7); S.wait_cycle()
        text, _ = self.window("trigger slf.menu set 7")
        text = plain(text); self.assertIn(S.player, text); self.assertIn("Fighter", text); self.assertIn("LV:01", text); self.assertIn("0 / 30", text); self.assertIn("Stat points left: 7", text)

    def test_fresh_player_sees_numbers_not_blanks(self):
        """Regression: a player whose scores were never set saw "EXP /100" and stat names without values."""
        S.cmd(f"scoreboard players reset {S.player}"); self.grant("swordsman")
        text, _ = self.window("trigger slf.menu set 7")
        text = plain(text); self.assertIn("0 / 30", text); self.assertIn("Stat points left: 0", text)
        for name in ("Health", "Mana", "Strength", "Dexterity", "Vitality", "Agility", "Technique", "Luck", "Stamina"): self.assertIn(f"0{name}", text)       # the number is on the line above the name
        S.cmd(f"scoreboard players reset {S.player}"); self.grant("fighter"); S.wait_cycle()   # the once-per-second pass covers players who never open a menu
        self.assertEqual((S.score("slf.exp"), S.score("slf.stat.hp"), S.score("slf.vorpal_soul")), (0, 0, 0))

    def test_hud_toggle(self):
        self.grant("swordsman")
        S.as_player("trigger slf.menu set 9"); S.wait_ticks(3); self.assertIn("slf.hud_off", S.tags())
        S.as_player("trigger slf.menu set 9"); S.wait_ticks(3); self.assertNotIn("slf.hud_off", S.tags())


class ClassSelection(Base):
    def test_every_starting_class_through_the_menu(self):
        for name, cid in T1.items():
            with self.subTest(name):
                S.as_player("function slf:admin/reset_player"); S.wait_ticks(2)
                chat = self.click(f"[{name}]", "trigger slf.menu set 2")
                self.assertEqual(S.score("slf.class"), cid); self.assertEqual(S.score("slf.level"), 1)
                tags = S.tags()
                self.assertIn("slf.class_chosen", tags); self.assertIn(f"slf.was_{name.lower()}", tags)
                self.assertGreaterEqual(len([t for t in tags if t.startswith("slf.skill.")]), 3)
                self.assertTrue(any(f"You have become a {name}" in c for c in chat), chat)

    def test_second_starting_class_is_refused(self):
        self.grant("magician")
        S.as_player("trigger slf.choose_class set 1"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.class"), 6)
        self.grant("swordsman"); self.assertEqual(S.score("slf.class"), 6)


class Evolution(Base):
    def test_every_evolution_needs_its_level_and_then_works(self):
        for cid, (chain, level) in EVOLUTIONS.items():
            with self.subTest(cid):
                S.as_player("function slf:admin/reset_player"); S.wait_ticks(2); self.grant(*chain)
                before = S.score("slf.class")
                self.set("slf.level", level - 1); mark = S.bot.mark()
                S.as_player(f"trigger slf.evolve set {cid}"); S.wait_ticks(4)
                self.assertEqual(S.score("slf.class"), before, "evolved below the level requirement")
                self.assertTrue(any(f"requires level {level}" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark))
                self.set("slf.level", level)
                S.as_player(f"trigger slf.evolve set {cid}"); S.wait_ticks(4)
                self.assertEqual(S.score("slf.class"), cid)
                self.assertEqual(S.score("slf.level"), level, "evolving must not reset the level")

    def test_evolution_menu_lists_only_own_lineage(self):
        self.grant("swordsman"); self.set("slf.level", 20)
        mark = S.bot.mark(); S.as_player("trigger slf.menu set 5"); S.wait_ticks(4)
        cmds = sorted(c for _, c in S.bot.clicks_since(mark) if "slf.evolve" in c)
        self.assertEqual(cmds, ["trigger slf.evolve set 10", "trigger slf.evolve set 11", "trigger slf.evolve set 40"])

    def test_evolution_through_menu_click(self):
        self.grant("brawler"); self.set("slf.level", 25)
        chat = self.click("[Destroyer]", "trigger slf.menu set 5")
        self.assertEqual(S.score("slf.class"), 21); self.assertTrue(any("Destroyer" in c for c in chat))

    def test_wrong_lineage_is_refused(self):
        self.grant("fighter"); self.set("slf.level", 99); mark = S.bot.mark()
        S.as_player("trigger slf.evolve set 21"); S.wait_ticks(4)   # Destroyer needs Brawler
        self.assertEqual(S.score("slf.class"), 2); self.assertTrue(any("not on your path" in c for c in S.bot.chat_since(mark)))
        S.as_player("trigger slf.evolve set 12"); S.wait_ticks(4)   # Master Swordsman needs Sword Master
        self.assertEqual(S.score("slf.class"), 2)

    def test_no_evolution_without_a_class(self):
        out = S.as_player("trigger slf.evolve set 10"); S.wait_ticks(4)
        self.assertNotIn("Triggered", out); self.assertEqual(S.score("slf.class"), 0)

    def test_knight_trials_lead_to_alignment(self):
        self.grant("swordsman", "sword_master"); self.set("slf.level", 30)
        S.as_player("trigger slf.evolve set 40"); S.wait_ticks(4); self.assertEqual(S.score("slf.class"), 40)
        S.cmd(f"gamemode survival {S.player}")
        for n in (1, 2, 3):
            S.as_player('summon minecraft:witch ~3 ~ ~ {NoAI:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
            S.as_player("damage @e[type=minecraft:witch,tag=slf.test,limit=1] 1000 minecraft:player_attack by @s"); S.wait_ticks(6)
            self.assertEqual(S.score("slf.knight_trials"), n)
        S.wait_ticks(6)
        self.assertIn("slf.alignment_offered", S.tags())
        out = S.as_player("trigger slf.choose_class set 41"); self.assertIn("Triggered", out); S.wait_ticks(4)
        self.assertEqual(S.score("slf.class"), 41); self.assertIn("slf.was_holy_knight", S.tags())


class CombatSkills(Base):
    """Skills used in a fight (tools/gen_combat_skills.py), the weapon in the off hand (gen_dual_wield.py), and what gen_focus_and_stats.py changes."""
    ALL = ("power_slash", "spin_slash", "hekaton_slash", "shakudanzan", "desperate_sting", "dual_impact", "slide_step", "flash_counter", "unbreakable", "skywalker")

    def ready(self, *hold):
        S.platform(); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode survival {S.player}"); S.cmd("kill @e[type=!player,type=!item_display,distance=..40]")
        for s in self.ALL: S.cmd(f"tag {S.player} add slf.skill.{s}")
        for slot, item in zip(("mainhand", "offhand"), hold): S.cmd(f"item replace entity {S.player} weapon.{slot} with {item}")
        S.as_player("tp @s ~ ~ ~ 0 0"); S.wait_cycle(); self.set("slf.stm", 100); self.set("slf.mana_max", 60); self.set("slf.mana", 60); self.set("slf.chain_win", 0); self.set("slf.chain_last", 0)

    def target(self, z=2, kind="husk", tag="t1"):
        S.as_player(f'summon minecraft:{kind} ~ ~ ~{z} {{NoAI:1b,Silent:1b,PersistenceRequired:1b,Health:400f,attributes:[{{id:"minecraft:max_health",base:400}},{{id:"minecraft:armor",base:0}}],Tags:["slf.test","slf.{tag}"]}}'); S.wait_ticks(3)

    def lost(self, tag="t1"):
        m = re.search(r"(-?[\d.]+)f", S.cmd(f"data get entity @e[tag=slf.{tag},limit=1] Health")); return round(400 - float(m.group(1)), 1)

    def use(self, n): S.as_player(f"trigger slf.skill set {n}")

    def z(self): return float(re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))[2])

    def test_every_blow_of_a_skill_lands(self):
        """The second and third blow come within the half second in which a monster can't be hurt again."""
        self.ready("minecraft:iron_sword"); self.target()
        self.use(1); S.wait_ticks(10); self.assertEqual(self.lost(), 9)
        self.use(2); S.wait_ticks(12); self.assertEqual(self.lost(), 9 + 2 * (5 + 4))        # after Power Slash: Tempest Cleave, 4 more
        self.use(3); S.wait_ticks(14); self.assertEqual(self.lost(), 27 + 3 * 5)
        self.use(6); S.wait_ticks(12); self.assertEqual(self.lost(), 42 + 5 + 9)

    def test_skills_recharge_one_by_one(self):
        self.ready("minecraft:iron_sword"); self.target()
        self.use(1); S.wait_ticks(10); self.assertGreater(S.score("slf.cd.1"), 200); stamina = S.score("slf.stm")
        self.use(1); S.wait_ticks(10); self.assertEqual(self.lost(), 9); self.assertGreaterEqual(S.score("slf.stm"), stamina)
        self.use(4); S.wait_ticks(10); self.assertGreater(self.lost(), 9); self.assertLess(S.score("slf.mana"), 60)

    def test_steps_go_three_blocks_and_stop_at_walls_and_enemies(self):
        self.ready("minecraft:iron_sword"); z = self.z()
        self.use(7); S.wait_ticks(6); self.assertAlmostEqual(self.z() - z, 3, delta=0.1)
        S.as_player("setblock ~ ~ ~2 minecraft:stone_bricks"); S.as_player("setblock ~ ~1 ~2 minecraft:stone_bricks"); z = self.z(); self.set("slf.cd.7", 0)
        self.use(7); S.wait_ticks(6); self.assertAlmostEqual(self.z() - z, 1, delta=0.1)
        self.ready("minecraft:iron_sword"); self.target(4); z = self.z()
        self.use(5); S.wait_ticks(6); self.assertAlmostEqual(self.z() - z, 2, delta=0.1); self.assertEqual(self.lost(), 12)

    def test_slide_step_then_fatal_sting_is_a_combo(self):
        self.ready("minecraft:iron_sword"); self.target(6); self.use(7); S.wait_ticks(10); mark = S.bot.mark()
        self.use(5); S.wait_ticks(6); self.assertEqual(self.lost(), 18); self.assertTrue(any("Shadow Ambush" in c for c in S.bot.chat_since(mark)))

    def test_flash_counter_answers_a_blow_not_a_fall(self):
        self.ready("minecraft:iron_sword"); self.target()
        self.use(8); S.wait_ticks(1); S.cmd(f"damage {S.player} 2 minecraft:fall"); S.wait_ticks(3); self.assertEqual(self.lost(), 0)
        self.set("slf.counter_win", 40); S.wait_ticks(10); S.cmd(f"damage {S.player} 2 minecraft:mob_attack by @e[tag=slf.t1,limit=1]"); S.wait_ticks(3); self.assertEqual(self.lost(), 10)
        S.wait_ticks(6); self.use(3); S.wait_ticks(14); self.assertEqual(self.lost(), 10 + 3 * 10)          # and Hekaton Slash follows it up

    def test_other_players_and_townspeople_are_spared(self):
        self.ready("minecraft:iron_sword"); self.target(); self.target(1, "villager", "t2")
        for n in (1, 2, 4): self.use(n); S.wait_ticks(12)
        self.assertGreater(self.lost(), 20); self.assertEqual(self.lost("t2"), 0)

    def test_the_off_hand_strikes_beside_the_main_hand(self):
        self.ready("minecraft:iron_sword", "minecraft:iron_sword"); self.target(); target = S.entity_uuid("@e[tag=slf.t1,limit=1]")
        S.as_player("function slf:dual/strike"); S.wait_ticks(3); self.assertEqual(self.lost(), 5 + 2); self.assertEqual(S.score("slf.dual_combo") or 0, 0)          # 2 for knowing Hekaton Slash
        self.assertEqual(S.score("slf.dual_last"), 2)                       # its own blow is not taken for one of the main hand
        S.wait_ticks(14); before = self.lost(); S.bot.attack(target); S.wait_ticks(2); main = self.lost() - before; self.assertGreater(main, 4); self.assertEqual(S.score("slf.dual_combo"), 1)
        before = self.lost(); S.as_player("function slf:dual/strike"); S.wait_ticks(2); self.assertEqual(self.lost() - before, 7 + 2)          # straight after it, and in full

    def test_the_off_hand_takes_no_great_sword_and_no_shield(self):
        self.ready("minecraft:iron_sword"); ask = f"execute as {S.player} if predicate slf:dual/offhand_ready"
        for give, ok in (("marsh_dagger", True), ("flame_decapitator", False), ("wood_shield", False), ("antinomy", False), ("goblin_hand_axe", True)):
            S.cmd(f"clear {S.player}"); S.as_player(f"function slf:give/{give}"); S.cmd(f"item replace entity {S.player} weapon.offhand from entity {S.player} hotbar.0"); S.wait_ticks(4)
            self.assertEqual("passed" in S.cmd(ask), ok, give)
        S.cmd(f"item replace entity {S.player} weapon.mainhand from entity {S.player} weapon.offhand"); S.wait_ticks(4)
        self.assertNotIn("consumable", S.cmd(f"data get entity {S.player} SelectedItem"))

    def test_window_and_slots(self):
        self.ready("minecraft:iron_sword"); self.target(); mark = S.bot.dialog_mark(); self.use(20); S.wait_ticks(4)
        text = str(S.bot.dialogs_since(mark)); self.assertIn("Combat Skills", text); self.assertIn("Hekaton Slash", text); self.assertNotIn("Vorpal Blitz", text)
        self.use(103); S.wait_ticks(4); self.assertEqual(S.score("slf.slot1"), 3); self.use(401); S.wait_ticks(4); self.assertEqual(S.score("slf.slot4"), 1)
        self.use(203); S.wait_ticks(4); self.assertEqual(S.score("slf.slot2"), 3); self.assertIsNone(S.score("slf.slot1"))            # it moves

    def click(self, *clicks):
        for c in clicks: S.as_player(f"function slf:combat/click/{'right' if c == 'R' else 'left'}"); S.wait_ticks(3)

    def has(self, what): return "passed" in S.cmd(f"execute if items entity {S.player} weapon.mainhand *[{what}]")

    def test_click_combos_use_the_four_slots(self):
        self.ready("minecraft:iron_sword"); self.target()
        for n, skill in enumerate((1, 2, 3, 4), 1): self.use(n * 100 + skill); S.wait_ticks(2)
        for clicks, skill in (("RLR", 1), ("RRR", 2), ("RLL", 3), ("RRL", 4)):
            self.click(*clicks); S.wait_ticks(10); self.assertGreater(S.score(f"slf.cd.{skill}") or 0, 0, clicks)
            self.assertEqual([S.score(f"slf.cd.{k}") or 0 for k in range(skill + 1, 5)], [0] * (4 - skill), clicks)
        lost = self.lost(); self.click("L", "L", "R"); S.wait_ticks(24); self.assertEqual(S.score("slf.cb_t"), 0); self.set("slf.cd.1", 0)             # starts with a right click
        self.click("R", "L"); S.wait_ticks(24); self.click("R"); S.wait_ticks(6); self.assertEqual((S.score("slf.cd.1"), self.lost()), (0, lost))       # too slow

    def test_the_weapon_hears_clicks_only_when_it_has_to(self):
        self.ready(); [S.cmd(f"tag {S.player} remove slf.skill.{s}") for s in self.ALL]; [S.cmd(f"scoreboard players reset {S.player} slf.slot{n}") for n in range(1, 5)]
        S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:iron_sword"); S.wait_cycle(); self.assertFalse(self.has("consumable"))           # no skills: an ordinary sword
        S.cmd(f"tag {S.player} add slf.skill.power_slash"); S.cmd(f"scoreboard players reset {S.player} slf.auto.1"); S.wait_cycle(); self.assertEqual(S.score("slf.slot1"), 1)      # learned: into the first free slot
        S.wait_ticks(3); self.assertTrue(self.has("consumable")); self.assertFalse(self.has("piercing_weapon"))
        self.click("R"); self.assertTrue(self.has("piercing_weapon")); S.wait_ticks(24); self.assertFalse(self.has("piercing_weapon")); self.assertFalse(self.has("enchantment_glint_override")); self.assertNotIn("slf:combo", S.cmd(f"data get entity {S.player} SelectedItem"))
        S.cmd(f"item replace entity {S.player} weapon.offhand with minecraft:shield"); S.wait_ticks(3); self.assertFalse(self.has("consumable"))               # the shield blocks as ever

    def test_with_two_weapons_combos_need_sneak(self):
        self.ready("minecraft:iron_sword", "minecraft:iron_sword"); self.target(); self.use(101); S.wait_ticks(2); self.addCleanup(S.bot.press)
        for _ in range(3): S.as_player("function slf:dual/strike"); S.wait_ticks(9); self.click("L")
        self.assertEqual(S.score("slf.cd.1") or 0, 0); before = self.lost(); self.assertGreater(before, 15); S.wait_ticks(12)
        S.bot.press(sneak=True); S.wait_ticks(3); self.assertTrue(self.has("piercing_weapon"))
        S.as_player("function slf:dual/strike"); S.wait_ticks(4); self.click("L"); self.assertEqual(self.lost(), before); S.as_player("function slf:dual/strike"); S.wait_ticks(10)
        self.assertGreater(S.score("slf.cd.1"), 0); self.assertGreater(self.lost(), before)

    def test_what_is_learned_on_the_side_counts_once(self):
        self.set("slf.psp.1", 200)
        def focus(skill): self.set("slf.focus", skill); self.set("slf.focus_stat", 1); self.set("slf.threshold", 200); self.set("slf.sp", 0); S.wait_cycle()
        focus(1); self.assertEqual((S.score("slf.sp"), S.score("slf.psp.1")), (160, 40))
        focus(2); self.assertEqual((S.score("slf.sp"), S.score("slf.psp.1")), (40, 0))

    def test_vit_is_armour_and_not_a_guard(self):
        self.ready(); self.set("slf.shield", 1); S.cmd(f"effect give {S.player} minecraft:absorption infinite 0 true"); armour = S.attribute("armor")
        self.set("slf.stat.vit", 20); S.wait_cycle(); S.wait_cycle(); fx = S.effects(); self.assertNotIn("absorption", fx); self.assertEqual(fx.get("resistance"), 0); self.assertEqual(S.attribute("armor"), armour + 4)
        ask = f"execute as {S.player} if predicate slf:focus/ideal_def"; self.assertNotIn("passed", S.cmd(ask)); self.use(9); S.wait_ticks(3); self.assertIn("passed", S.cmd(ask))

    def test_reset_forgets_it_all(self):
        self.ready("minecraft:iron_sword"); self.use(1); S.wait_ticks(3); self.assertEqual(S.score("slf.slv.1"), 1); S.as_player("function slf:admin/reset_player")
        for o in ("slv.1", "sxp.1", "cd.1", "slot1"): self.assertIsNone(S.score(f"slf.{o}"), o)


class CanonSkills(Base):
    """The canon skill lines (tools/gen_canon_lines.py), merging beside the Skill Gardener (gen_skill_pruning.py) and scrolls (gen_skill_scrolls.py)."""

    ALL, ready, target, lost, use = CombatSkills.ALL, CombatSkills.ready, CombatSkills.target, CombatSkills.lost, CombatSkills.use

    def rows(self):
        import gen_canon_lines as canon
        return [(r[0], r[1]) for r in canon.combat_rows()], canon.CANON_SKILLS

    def alone(self):
        """Ready with two swords, and no skill known."""
        self.ready("minecraft:iron_sword", "minecraft:iron_sword"); rows, lines = self.rows()
        for s in {*self.ALL, *(k for _, k in rows)}: S.cmd(f"tag {S.player} remove slf.skill.{s}")
        return rows, lines

    def test_every_canon_skill_works_once_learned(self):
        rows, _ = self.alone(); bad = []
        for n, key in rows:
            S.as_player("tp @s ~ ~ ~ 0 0"); self.set("slf.stm", 100); self.set("slf.skill_cd", 0); self.use(n); S.wait_ticks(2)
            if S.score(f"slf.cd.{n}"): bad.append((key, "works unlearned"))
            S.cmd(f"tag {S.player} add slf.skill.{key}"); self.set("slf.skill_cd", 0); self.use(n); S.wait_ticks(3)
            if not S.score(f"slf.cd.{n}"): bad.append((key, "no cooldown"))
            if S.score("slf.stm") >= 100: bad.append((key, "free"))
            S.cmd(f"tag {S.player} remove slf.skill.{key}"); S.wait_ticks(8)
        self.assertEqual(bad, [])

    def test_striking_skills_strike_and_spare_townspeople(self):
        rows, lines = self.alone(); bad = []
        for n, key in rows:
            if "deal_dmg" not in open(os.path.join(REPO, "data_pack/data/slf/function/combat/cast", key + ".mcfunction"), encoding="utf-8").read(): continue
            S.cmd("kill @e[tag=slf.test]"); S.as_player(f"tp @s {HOME} 0 0"); S.platform(); S.wait_ticks(2); self.target(); self.target(1, "villager", "t2")
            S.cmd(f"tag {S.player} add slf.skill.{key}"); self.set("slf.stm", 100); self.set("slf.skill_cd", 0); self.use(n); S.wait_ticks(25)
            if self.lost() <= 0: bad.append((key, "missed"))
            if self.lost("t2") > 0: bad.append((key, "hit a villager"))
            S.cmd(f"tag {S.player} remove slf.skill.{key}")
        self.assertEqual(bad, [])

    def test_every_line_evolves_one_step_at_a_level_up(self):
        _, lines = self.alone(); bad = []
        for key, skill in lines.items():
            if not skill.evolves_to: continue
            for s in ("skill", "ready"): S.cmd(f"tag {S.player} add slf.{s}.{key}")
            S.as_player("function slf:combat/canon_evolve_on_levelup"); S.wait_ticks(2); got = {s for s in lines if f"slf.skill.{s}" in S.tags()}
            if got != {skill.evolves_to}: bad.append((key, skill.evolves_to, got))
            for s in got | {key}: S.cmd(f"tag {S.player} remove slf.skill.{s}")
        self.assertEqual(bad, [])

    def test_merging_needs_the_gardener(self):
        self.alone(); known = lambda s: s in S.tags(); S.cmd("kill @e[tag=slf.npc]")
        for s in ("hand_of_fortune", "shokenda"): S.cmd(f"tag {S.player} add slf.skill.{s}")
        S.wait_ticks(3); S.as_player("trigger slf.prune set 21"); S.wait_ticks(4); self.assertFalse(known("slf.skill.airgetlam")); self.assertTrue(known("slf.skill.shokenda"))
        S.as_player("execute positioned ^ ^ ^2 run function slf:npc/place/gardener"); S.wait_ticks(4); self.addCleanup(S.cmd, "kill @e[tag=slf.npc]")
        S.as_player("trigger slf.prune set 21"); S.wait_ticks(4); self.assertTrue(known("slf.skill.airgetlam")); self.assertFalse(known("slf.skill.shokenda"))

    def test_old_skills_move_over(self):
        self.alone(); S.cmd(f"tag {S.player} add slf.skill.lash_slash"); S.wait_cycle(); S.wait_cycle()
        self.assertIn("slf.skill.rush_slash", S.tags()); self.assertNotIn("slf.skill.lash_slash", S.tags())


class Skills(Base):
    def test_focus_then_learn(self):
        self.grant("swordsman")
        chat = self.click("Megaton Swing", "trigger slf.menu set 3")          # a button in the Skills window
        self.assertEqual((S.score("slf.focus"), S.score("slf.focus_stat"), S.score("slf.threshold")), (2, 1, 500))
        self.assertTrue(any("Focusing: Megaton Swing [0/500]" in c for c in chat), chat)
        self.set("slf.sp", 500); mark = S.bot.mark(); S.wait_cycle()
        self.assertEqual(S.score("slf.focus"), 0); self.assertIn("slf.skill.megaton_swing", S.tags())
        self.assertTrue(any("Skill learned: Megaton Swing" in c for c in S.bot.chat_since(mark)))

    def test_known_skill_cannot_be_focused(self):
        self.grant("swordsman"); mark = S.bot.mark()
        S.as_player("trigger slf.focus_choose set 1"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.focus"), 0); self.assertTrue(any("already know" in c for c in S.bot.chat_since(mark)))

    def test_class_affinity_lowers_threshold(self):
        self.grant("fighter"); S.as_player("trigger slf.focus_choose set 21"); S.wait_ticks(4)   # Gigaton Swing: 2000, Fighter 300
        self.assertEqual(S.score("slf.threshold"), 300)
        S.as_player("function slf:admin/reset_player"); S.wait_ticks(2); self.grant("magician")
        mark = S.bot.mark(); S.as_player("trigger slf.focus_choose set 21"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.focus"), 0); self.assertTrue(any("Requires: Megaton Swing" in c for c in S.bot.chat_since(mark)))
        S.cmd(f"tag {S.player} add slf.skill.megaton_swing")   # with the prerequisite but no Fighter lineage: full price
        S.as_player("trigger slf.focus_choose set 21"); S.wait_ticks(4); self.assertEqual(S.score("slf.threshold"), 2000)

    def test_tec_lowers_threshold(self):
        self.grant("swordsman"); self.set("slf.stat.tec", 20)
        S.as_player("trigger slf.focus_choose set 2"); S.wait_ticks(4); self.assertEqual(S.score("slf.threshold"), 400)
        S.as_player("function slf:admin/reset_player"); S.wait_ticks(2); self.grant("swordsman"); self.set("slf.stat.tec", 90)
        S.as_player("trigger slf.focus_choose set 2"); S.wait_ticks(4); self.assertEqual(S.score("slf.threshold"), 250)   # capped at 50%

    def test_motion_trace_feeds_focus(self):
        self.grant("swordsman"); S.as_player("trigger slf.focus_choose set 2"); S.wait_cycle()
        S.cmd(f"scoreboard players add {S.player} slf.raw.dmg 120"); S.wait_cycle(); S.wait_ticks(10)
        self.assertEqual(S.score("slf.sp"), 120)

    def test_passives_and_titles(self):
        self.grant("swordsman")
        for t in ("slf.skill.iron_skin", "slf.skill.slide_step", "slf.title.apex_crazy_fist"): S.cmd(f"tag {S.player} add {t}")
        S.wait_cycle(); fx = S.effects()
        self.assertEqual(fx.get("resistance"), 1); self.assertEqual(fx.get("speed"), 0); self.assertEqual(fx.get("strength"), 0)

    def test_big_tantrum_draws_monsters(self):
        """Series: Big Tantrum draws other monsters to you. Toggled from the menu, no mana."""
        self.grant("thief"); S.cmd(f"gamemode survival {S.player}")
        S.as_player('summon minecraft:zombie ~30 ~ ~ {NoAI:1b,PersistenceRequired:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
        mark = S.bot.mark(); S.as_player("trigger slf.menu set 8"); S.wait_ticks(4)
        self.assertIn("slf.tantrum_active", S.tags()); self.assertTrue(any("Big Tantrum!" in c for c in S.bot.chat_since(mark)))
        S.wait_cycle(); S.wait_cycle(); self.assertIn("glowing", S.effects())
        self.assertIn("is 64", S.cmd("attribute @e[type=minecraft:zombie,tag=slf.test,limit=1] minecraft:follow_range base get"))
        S.as_player("trigger slf.menu set 8"); S.wait_ticks(4); self.assertNotIn("slf.tantrum_active", S.tags())
        S.cmd("kill @e[tag=slf.test]")

    def test_tantrum_refused_without_skill(self):
        self.grant("swordsman"); mark = S.bot.mark(); S.as_player("trigger slf.menu set 8"); S.wait_ticks(4)
        self.assertNotIn("slf.tantrum_active", S.tags()); self.assertTrue(any("not learned" in c for c in S.bot.chat_since(mark)))


class Stats(Base):
    def test_spend_each_stat_through_the_menu(self):
        self.grant("swordsman"); self.set("slf.sp_points", 9)
        _, clicks = self.window("trigger slf.menu")            # the arrows in the status window plan, Confirm spends
        plus_one = [c for l, c in clicks if l.startswith("+1 ")]
        self.assertEqual(len(plus_one), 9, clicks)
        for c in plus_one: S.as_player(c); S.wait_ticks(3)
        self.assertEqual(S.score("slf.sp_points"), 9, "planning spent points before Confirm")
        confirm = [c for l, c in self.window("trigger slf.menu set 4")[1] if l.startswith("Confirm")]
        self.assertTrue(confirm); S.as_player(confirm[0]); S.wait_ticks(3)
        self.assertEqual(S.score("slf.sp_points"), 0)
        for k in "hp mp str dex vit agi tec lck stm".split(): self.assertEqual(S.score(f"slf.stat.{k}"), 1, k)

    def test_a_plan_can_be_changed(self):
        self.grant("swordsman"); self.set("slf.sp_points", 6)
        press = lambda label: [c for l, c in self.window("trigger slf.menu")[1] if l.startswith(label)]
        self.assertFalse(press("Confirm") or press("Reset"))                                                      # nothing planned
        S.as_player(press("+5 Strength")[0]); S.wait_ticks(3); S.as_player(press("+5 Luck")[0]); S.wait_ticks(3)     # only one is left for Luck
        self.assertEqual((S.score("slf.plan.str"), S.score("slf.plan.lck"), S.score("slf.plan_total")), (5, 1, 6))
        text = plain(self.window("trigger slf.menu")[0]); self.assertIn("5Strength", text); self.assertIn("Stat points left: 0", text)
        for _ in range(2): S.as_player(press("-1 Luck")[0]); S.wait_ticks(3)
        self.assertEqual((S.score("slf.plan.lck"), S.score("slf.plan_total")), (0, 5))
        S.as_player(press("Confirm")[0]); S.wait_ticks(3); self.assertEqual((S.score("slf.stat.str"), S.score("slf.stat.lck"), S.score("slf.sp_points")), (5, 0, 1))
        S.as_player(press("+1 Agility")[0]); S.wait_ticks(3); S.as_player(press("Reset")[0]); S.wait_ticks(3); self.assertEqual((S.score("slf.plan_total"), S.score("slf.sp_points")), (0, 1))
        self.set("slf.sp_points", 0); self.assertFalse(press("+1"))                                                # no points: no arrows

    def test_cannot_spend_without_points(self):
        self.grant("swordsman"); mark = S.bot.mark(); S.as_player("trigger slf.stat_str"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.stat.str"), 0); self.assertTrue(any("don't have any stat points" in c for c in S.bot.chat_since(mark)))

    def test_stat_menu_needs_a_class(self):
        mark = S.bot.mark(); S.as_player("function slf:stats/menu"); S.wait_ticks(4)
        self.assertFalse([c for _, c in S.bot.clicks_since(mark) if "slf.stat_" in c])

    def test_stat_effects(self):
        self.grant("swordsman")
        for k, v in dict(agi=5, str=10, vit=5, stm=10, dex=5, lck=10).items(): self.set(f"slf.stat.{k}", v)
        S.wait_cycle(); fx = S.effects()
        self.assertEqual((fx.get("speed"), fx.get("haste")), (0, 0)); self.assertAlmostEqual(S.attribute("attack_damage", "modifier value get slf:str"), 3.0, places=2)
        self.assertAlmostEqual(S.attribute("armor", "modifier value get slf:vit_armor"), 2.0, places=2); self.assertIsNone(fx.get("absorption"))
        S.cmd(f"tag {S.player} add slf.skill.phalanx"); self.assertTrue(self.wait_for(lambda: S.effects().get("absorption") == 0, 9), "Phalanx never raised its shield")
        self.assertAlmostEqual(S.attribute("attack_speed", "modifier value get slf:dex_speed"), 0.4, places=2); self.assertEqual(S.attribute("luck"), 1.0)
        for k, v in dict(agi=20, str=20, vit=30, dex=20, lck=60).items(): self.set(f"slf.stat.{k}", v)
        S.cmd(f"effect clear {S.player}"); S.wait_cycle(); fx = S.effects()
        self.assertEqual(fx.get("speed"), 2); self.assertAlmostEqual(S.attribute("attack_damage", "modifier value get slf:str"), 6.0, places=2)
        self.assertTrue(self.wait_for(lambda: S.effects().get("absorption") == 3, 9))
        self.assertAlmostEqual(S.attribute("attack_speed", "modifier value get slf:dex_speed"), 1.2, places=2); self.assertEqual(S.attribute("luck"), 4.0)

    def test_hp_raises_max_health(self):
        self.grant("swordsman"); self.assertEqual(S.attribute("max_health"), 20.0)
        self.set("slf.stat.hp", 10); S.wait_cycle(); self.assertEqual(S.attribute("max_health"), 25.0)
        self.set("slf.stat.hp", 500); S.wait_cycle(); self.assertEqual(S.attribute("max_health"), 60.0)   # capped at +40
        self.set("slf.stat.hp", 0); S.wait_cycle(); self.assertEqual(S.attribute("max_health"), 20.0)

    def test_mp_builds_a_regenerating_mana_pool(self):
        self.grant("swordsman"); S.wait_cycle(); self.assertEqual(S.score("slf.mana_max"), 20)
        self.set("slf.stat.mp", 30); self.set("slf.mana", 0); S.wait_cycle(); S.wait_cycle()
        self.assertEqual(S.score("slf.mana_max"), 80)
        mana = S.score("slf.mana"); self.assertTrue(4 <= mana <= 16, mana)   # 4 per second at MP 30
        self.set("slf.mana", 500); S.wait_cycle(); self.assertEqual(S.score("slf.mana"), 80)


class Stamina(Base):
    """Stamina instead of hunger: sprinting and dashing use it, rest and food bring it back, and nobody gets hungry."""
    def setUp(self):
        super().setUp(); self.grant("swordsman"); S.platform(); S.bot.sprint(False); S.bot.press(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10 true"); S.wait_cycle(); S.wait_cycle(); S.wait_cycle()

    def tearDown(self): S.bot.sprint(False); S.bot.press(); S.cmd(f"gamemode creative {S.player}")
    def food(self): return int(S.cmd(f"data get entity {S.player} foodLevel").rsplit(" ", 1)[1])

    def test_nobody_gets_hungry(self):
        self.assertIn(self.food(), (7, 8)); self.assertEqual((S.score("slf.stm"), S.score("slf.stm_max")), (100, 100))
        S.cmd(f"effect give {S.player} hunger 3 200 true"); S.wait_ticks(80); self.assertTrue(self.wait_for(lambda: self.food() == 8, 3), self.food())
        self.set("slf.stat.stm", 10); S.wait_cycle(); self.assertEqual(S.score("slf.stm_max"), 150)

    def test_sprinting_uses_it_until_out_of_breath(self):
        now = lambda: int(re.search(r"(\d+)", S.cmd("time query gametime"))[1]); t = now()
        S.bot.sprint(True); S.wait_ticks(40); left = S.score("slf.stm"); t = now() - t; self.assertAlmostEqual(left, 100 - t / 4, delta=4)
        self.set("slf.stm", 2); S.wait_ticks(12); self.assertTrue(("slf.winded" in S.tags())); self.assertTrue(self.wait_for(lambda: self.food() == 6, 3), "still able to sprint")
        S.bot.sprint(False); S.wait_ticks(25); self.assertTrue(("slf.winded" in S.tags())); self.assertTrue(self.wait_for(lambda: not ("slf.winded" in S.tags()), 4)); S.wait_ticks(4); self.assertIn(self.food(), (7, 8))
        self.assertTrue(self.wait_for(lambda: S.score("slf.stm") == 100, 6))

    def test_a_dash(self):
        S.bot.sprint(True); S.wait_ticks(4); self.set("slf.stm", 60); S.bot.press(sneak=True); S.wait_ticks(1); self.assertIn("slf:dash", S.cmd(f"data get entity {S.player} attributes")); S.wait_ticks(10)
        self.assertTrue(30 <= S.score("slf.stm") <= 35, S.score("slf.stm")); self.assertNotIn("slf:dash", S.cmd(f"data get entity {S.player} attributes"))
        S.wait_ticks(10); self.assertGreaterEqual(S.score("slf.stm"), 22)                         # held down: one dash only
        S.bot.press(); S.wait_ticks(3); self.set("slf.stm", 20); S.bot.press(sneak=True); S.wait_ticks(3); self.assertGreaterEqual(S.score("slf.stm"), 17)     # too little left

    def test_food_is_a_boost(self):
        for kind, item, fed, amount in (("snack", "bread", False, 40), ("meal", "cooked_beef", True, 40)):
            with self.subTest(kind):
                self.set("slf.fed", 0); self.set("slf.stm_w", 200); self.set("slf.stm", 10); S.as_player(f"advancement grant @s only slf:stamina/{kind}"); S.wait_ticks(3)
                self.assertEqual(S.score("slf.stm"), 10 + amount); self.assertEqual(S.effects().get("regeneration"), 1); self.assertEqual((S.score("slf.fed") or 0) > 170, fed); S.cmd(f"effect clear {S.player}")
                self.assertIn("passed", S.cmd(f"execute if items entity {S.player} weapon.mainhand #slf:{kind}") if S.cmd(f"item replace entity {S.player} weapon.mainhand with {item}") else "")

    def test_the_farmers_milk_is_no_antidote(self):
        """No cure for poison before Secondil."""
        S.cmd(f"clear {S.player}"); S.as_player("function slf:give/milk_bundle"); S.wait_ticks(2); c = S.cmd(f"data get entity {S.player} Inventory"); self.assertIn("milk_bundle", c); self.assertNotIn("clear_all_effects", c); self.assertIn("minecraft:consumable", c)
        for f in ("quest/turn_in/awaken", "quest/turn_in/herd", "quest/turn_in/serpent", "quest/turn_in/outskirts", "quest/turn_in/brute", "quest/turn_in/guardian"): self.assertNotIn("antidote", open(os.path.join(REPO, "data_pack", "data", "slf", "function", f + ".mcfunction"), encoding="utf-8").read(), f)

    def test_health_comes_back_out_of_a_fight(self):
        S.cmd(f"damage {S.player} 12"); S.wait_cycle(); S.wait_cycle(); self.assertLess(S.score("slf.calm"), 5); self.assertNotIn("regeneration", S.effects())
        self.assertTrue(self.wait_for(lambda: "regeneration" in S.effects(), 8))

    def test_resting_at_an_inn(self):
        hp = lambda: float(S.cmd(f"data get entity {S.player} Health").rsplit(" ", 1)[1].rstrip("f"))
        S.as_player("function slf:town/inn/set"); self.addCleanup(S.cmd, "kill @e[type=marker,tag=slf.inn]")
        S.cmd(f"damage {S.player} 17"); S.wait_cycle(); S.wait_cycle(); low = hp(); self.assertLess(low, 6)
        self.assertTrue(self.wait_for(lambda: hp() >= 20, 16), hp()); self.assertEqual(S.score("slf.mana"), S.score("slf.mana_max"))


class WhiteRoom(Base):
    """A newcomer chooses an origin and a class in the white room (slf:start/*), then arrives in Firstia or in the forest."""
    ROOM = (400, 200, 400)

    def setUp(self):
        super().setUp(); x, y, z = self.ROOM; S.platform(); S.as_player("tag @s remove slf.joined"); S.cmd(f"forceload add {x} {z}"); S.wait_ticks(10); S.cmd(f"fill {x - 5} {y - 1} {z - 5} {x + 5} {y - 1} {z + 5} stone")
        S.cmd(f"data modify storage slf:world spot.start set value {{x:{x},y:{y},z:{z}}}")
        self.at = [float(v) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]

    def tearDown(self):
        S.cmd("data remove storage slf:world spot.start"); S.cmd("data remove storage slf:world forest"); S.cmd(f"tag {S.player} add slf.joined"); S.as_player("function slf:admin/reset_player"); S.cmd(f"tag {S.player} remove slf.choosing")
        S.cmd(f"forceload remove {self.ROOM[0]} {self.ROOM[2]}"); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"tp {S.player} {HOME}"); S.wait_ticks(3)

    def inside(self): x, y, z = self.ROOM; return "passed" in S.cmd(f"execute positioned {x} {y} {z} if entity @a[name={S.player},distance=..12]")
    def page(self): return self.window("function slf:start/page")

    def enter(self):
        S.as_player("function slf:player/first_join"); S.wait_ticks(4); self.assertTrue(self.inside(), "not in the white room"); self.assertIn("slf.choosing", S.tags())

    def test_average_joe(self):
        mark = S.bot.dialog_mark(); self.enter()
        self.assertTrue(self.wait_for(lambda: any("start/origin" in n for n, _ in S.bot.dialogs_since(mark)), 8), "the window does not open by itself")
        S.as_player("tp @s ~40 ~ ~"); S.wait_cycle(); S.wait_ticks(4); self.assertTrue(self.inside(), "one can walk out")
        text, clicks = self.page(); self.assertIn("Average Joe", text); self.assertEqual([c for _, c in clicks], ["trigger slf.origin set 1", "trigger slf.origin set 2"])
        text, clicks = self.window(clicks[0][1]); self.assertEqual(len(clicks), 8, clicks); self.assertIn("slf.citizen", S.tags()); self.assertTrue(self.inside())
        S.as_player(dict(clicks)["Thief"]); S.wait_cycle(); S.wait_ticks(5)
        self.assertNotIn("slf.choosing", S.tags()); self.assertIn("slf.was_thief", S.tags()); self.assertIn("0", S.cmd(f"data get entity {S.player} playerGameType").rsplit(" ", 1)[1])
        now = [float(v) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]; self.assertLess(abs(now[0] - self.at[0]) + abs(now[2] - self.at[2]), 1.5, (now, self.at))

    def test_wanderer_reads_the_warning_first(self):
        self.enter(); _, clicks = self.page(); text, clicks = self.window(clicks[1][1]); self.assertIn("Dream Penalty", text); self.assertNotIn("slf.wanderer", S.tags())
        text, back = self.window(dict(clicks)["Back"]); self.assertIn("Average Joe", text)
        S.cmd("data modify storage slf:world forest set value {x:%d,y:200,z:%d}" % (self.at[0], self.at[2])); text, clicks = self.window(dict(clicks)["I am a Wanderer"]); self.assertIn("slf.wanderer", S.tags()); self.assertTrue(self.inside(), "off before a class was chosen"); self.assertEqual(len(clicks), 8)
        S.as_player(dict(clicks)["Fighter"]); S.wait_cycle(); S.wait_ticks(5); self.assertNotIn("slf.choosing", S.tags()); self.assertFalse(self.inside(), S.cmd(f"spreadplayers {self.at[0]} {self.at[2]} 0 64 false {S.player}"))

    def test_coming_back_while_choosing(self):
        self.enter(); S.as_player("function slf:player/rejoin"); S.wait_ticks(2); self.assertIn("slf.choosing", S.tags())
        mark = S.bot.dialog_mark(); self.assertTrue(self.wait_for(lambda: any("start/origin" in n for n, _ in S.bot.dialogs_since(mark)), 8))


class Guide(Base):
    """The marks over quest givers and the compass (tools/gen_guide.py)."""
    def setUp(self): super().setUp(); S.platform(); self.grant("swordsman")
    def tearDown(self): S.cmd("kill @e[tag=slf.npc]"); S.cmd("data remove storage slf:world snake"); S.cmd(f"clear {S.player}")

    def place(self, npc): S.as_player(f"execute positioned ~ ~ ~4 run function slf:npc/place/{npc}"); S.wait_ticks(2); S.cmd("function slf:guide/seen")
    def mark(self, npc): return "returned 1" in S.as_player(f"function slf:guide/npc/{npc}")

    def test_marks(self):
        for npc, quests, there in (("elder", {}, True), ("elder", {"awaken": 1}, False), ("elder", {"awaken": 2}, True), ("elder", {"awaken": 3}, False), ("alchemist", {}, False), ("alchemist", {"awaken": 1}, True),
                                   ("guard_captain", {}, True), ("guard_captain", {"outskirts": 2, "brute": 2}, False), ("guard_captain", {"outskirts": 2, "brute": 2, "serpent": 1}, True)):
            with self.subTest(npc=npc, quests=quests):
                for k in ("awaken", "herbs", "outskirts", "brute", "serpent", "guardian"): S.cmd(f"scoreboard players reset {S.player} slf.q.{k}")
                for k, v in quests.items(): self.set(f"slf.q.{k}", v)
                self.assertEqual(self.mark(npc), there)

    def test_the_compass_leads_from_quest_to_quest(self):
        self.place("elder"); self.place("alchemist"); S.wait_cycle(); S.wait_ticks(5); bar = lambda: S.cmd("bossbar get slf:guide_%d players" % S.score("slf.pid"))
        self.assertIn(S.player, bar()); self.assertEqual((S.score("slf.g_to"), S.score("slf.g_kind")), (3, 1)); self.assertAlmostEqual(S.score("slf.g_dist"), 4, delta=2)
        self.set("slf.q.awaken", 1); self.set("slf.q_track", 16); S.wait_cycle(); S.wait_ticks(5); self.assertEqual(S.score("slf.g_to"), 11)
        self.set("slf.q.awaken", 2); self.set("slf.q.herbs", 0); S.wait_cycle(); S.wait_ticks(5); self.assertEqual(S.score("slf.g_to"), 0)                      # herbs grow everywhere
        S.cmd(f'give {S.player} paper[item_model="slf:wild_herb"] 5'); S.wait_cycle(); S.wait_cycle(); self.assertEqual((S.score("slf.q.herbs"), S.score("slf.g_to")), (5, 3))
        S.as_player("function slf:guide/toggle"); S.wait_cycle(); S.wait_ticks(3); self.assertNotIn(S.player, bar()); S.as_player("function slf:guide/toggle"); S.wait_cycle(); S.wait_ticks(3); self.assertIn(S.player, bar())


class Leveling(Base):
    def kill(self, entity):
        S.cmd(f"gamemode survival {S.player}")
        S.as_player(f'summon minecraft:{entity} ~3 ~ ~ {{NoAI:1b,Tags:["slf.test"]}}'); S.wait_ticks(3)
        out = S.as_player(f"damage @e[type=minecraft:{entity},tag=slf.test,limit=1] 100000 minecraft:player_attack by @s"); S.wait_ticks(6)
        self.assertIn("Applied", out)

    def test_kills_give_exp_by_tier(self):
        self.grant("swordsman"); self.set("slf.level", 50)
        for entity, exp in (("pig", 2), ("zombie", 10), ("witch", 40)):
            with self.subTest(entity):
                self.set("slf.exp", 0); self.kill(entity); self.assertEqual(S.score("slf.exp"), exp)
        self.kill("zombie"); self.kill("zombie"); self.assertEqual(S.score("slf.exp"), 60)   # every kill counts, not just the first

    def test_fresh_player_levels_up_from_kills(self):
        """A player who picked a class from the menu (no admin reset) must level up: regression for the standby gate."""
        S.cmd(f"scoreboard players reset {S.player} slf.standby"); S.cmd(f"scoreboard players reset {S.player} slf.awakened")
        self.grant("swordsman"); self.set("slf.exp", 0)
        self.kill("witch"); S.wait_cycle()
        self.assertEqual(S.score("slf.level"), 2); self.assertEqual(S.score("slf.sp_points"), 5)
        self.assertEqual(S.score("slf.exp"), 10)

    def test_surplus_exp_carries_over(self):
        self.grant("swordsman"); self.set("slf.exp", 105); S.wait_cycle(); S.wait_cycle(); S.wait_ticks(10)
        self.assertEqual(S.score("slf.level"), 3); self.assertEqual(S.score("slf.exp"), 30)

    def test_stat_points_per_level(self):
        """Series rule: 5 a level, a 50-point bonus on reaching 99."""
        self.grant("swordsman"); self.set("slf.level", 9); self.set("slf.sp_points", 0); S.wait_cycle(); self.set("slf.exp", 170); S.wait_cycle()
        self.assertEqual(S.score("slf.level"), 10); self.assertEqual(S.score("slf.sp_points"), 5)
        self.set("slf.level", 98); self.set("slf.sp_points", 0); self.set("slf.exp", 5000); S.wait_cycle(); S.wait_cycle()
        self.assertEqual(S.score("slf.level"), 99); self.assertEqual(S.score("slf.sp_points"), 55)

    def test_boss_kill_opens_the_gate(self):
        self.grant("swordsman"); self.set("slf.level", 50); self.kill("elder_guardian")   # level 50 needs 5000 EXP, so no level-up interferes
        self.assertEqual(S.score("slf.boss_gate"), 1); self.assertEqual(S.score("slf.boss_kills"), 1); self.assertEqual(S.score("slf.exp"), 2500)
        self.assertEqual(S.score("slf.vorpal_soul"), 1)

    def test_extend_altar_and_awakened_levels(self):
        self.grant("swordsman"); self.set("slf.level", 99); self.set("slf.exp", 12000); S.wait_cycle()
        self.assertEqual((S.score("slf.level"), S.score("slf.standby"), S.score("slf.exp")), (99, 0, 0))   # at the cap, EXP is lost
        mark = S.bot.mark(); S.as_player("function slf:stats/altar"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.standby"), 0); self.assertTrue(any("altar is dormant" in c for c in S.bot.chat_since(mark)))
        self.kill("elder_guardian"); S.wait_cycle()                       # a vanilla boss counts as level 120: 99 Extend
        self.assertEqual(S.score("slf.standby"), 1); self.assertGreaterEqual(S.score("slf.exp_extend"), 2500)
        self.set("slf.exp_extend", 12000); S.as_player("function slf:stats/altar"); S.wait_ticks(4)
        self.assertEqual((S.score("slf.standby"), S.score("slf.awakened")), (0, 1))
        S.wait_cycle(); S.wait_cycle(); S.wait_cycle()
        self.assertEqual(S.score("slf.level"), 101); self.assertEqual(S.score("slf.standby"), 0)   # 12000 banked EXP = 2 levels, 2000 left
        self.assertEqual(S.score("slf.exp"), 2000)
        self.set("slf.level", 149); self.set("slf.exp", 99999); S.wait_cycle(); S.wait_cycle()
        self.assertEqual(S.score("slf.level"), 150)


class Mask(Base):
    def test_karma_cap_and_bounty_hunter(self):
        self.set("slf.karma", 210); mark = S.bot.mark(); S.wait_cycle()
        self.assertEqual(S.score("slf.karma"), 200); self.assertTrue(any("Bounty Hunter" in c for c in S.bot.chat_since(mark)))
        self.assertEqual(S.cmd("execute store result score #n slf.tmp if entity @e[type=minecraft:pillager,tag=slf.bounty_hunter]").strip()[-1:], "1")
        self.assertEqual(S.cmd("attribute @e[type=minecraft:pillager,tag=slf.bounty_hunter,limit=1] minecraft:max_health base get").split(" is ")[1][:4], "40.0")
        S.cmd("kill @e[type=minecraft:pillager]"); self.set("slf.karma", 0)

    def test_killing_villagers_raises_karma(self):
        self.grant("swordsman"); S.cmd(f"gamemode survival {S.player}")
        S.as_player('summon minecraft:villager ~3 ~ ~ {NoAI:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
        S.as_player("damage @e[type=minecraft:villager,tag=slf.test,limit=1] 1000 minecraft:player_attack by @s"); S.wait_ticks(6)
        self.assertEqual(S.score("slf.karma"), 5)

    def test_killing_another_player_raises_karma(self):
        victim = Bot("Victim", port=PORT).connect()
        try:
            self.grant("swordsman"); S.cmd("gamemode survival Victim"); S.cmd(f"tp Victim {S.player}"); S.wait_ticks(6)
            out = S.as_player("damage Victim 1000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(10)
            self.assertEqual(victim.deaths, 1); self.assertEqual(S.score("slf.karma"), 25)
            self.assertEqual(S.score("slf.exp"), 2)   # a player is not a monster: only the base 2 EXP
        finally:
            victim.close(); S.wait_ticks(10)

    def test_death_costs_vorpal_soul(self):
        self.grant("swordsman"); self.set("slf.vorpal_soul", 12); S.cmd(f"gamemode survival {S.player}"); deaths = S.bot.deaths
        S.cmd(f"kill {S.player}"); S.wait_ticks(20)
        self.assertEqual(S.bot.deaths, deaths + 1); self.assertEqual(S.score("slf.vorpal_soul"), 7)


class RealMotion(Base):
    """The test player really sprints, jumps and swings, so the statistics the pack reads are the game's own."""
    def setUp(self):
        super().setUp(); self.grant("swordsman"); S.platform(); S.bot.sprint(False); S.wait_ticks(2)

    def focus(self, stat):
        """Focus a skill by hand so any statistic can be watched (threshold far out of reach)."""
        self.set("slf.focus", 2); self.set("slf.focus_stat", stat); self.set("slf.threshold", 10000000); self.set("slf.sp", 0); S.wait_cycle()

    def test_sprinting_feeds_move_focus(self):
        self.focus(2); before = S.score("slf.raw.move") or 0
        S.bot.sprint(True); S.bot.walk(6); S.bot.sprint(False); S.wait_cycle(); S.wait_cycle()
        gained = S.score("slf.raw.move") - before
        self.assertTrue(500 <= gained <= 700, f"sprinted 6 blocks, game counted {gained} cm")
        self.assertTrue(gained < S.score("slf.sp") <= 3 * gained, S.score("slf.sp"))        # three times as much for the seconds that end in a sprint

    def test_walking_is_not_sprinting(self):
        self.focus(2); before = S.score("slf.raw.move") or 0
        S.bot.walk(4); S.wait_cycle(); S.wait_cycle()
        self.assertEqual((S.score("slf.raw.move") or 0) - before, 0); self.assertEqual(S.score("slf.sp"), 0)

    def test_jumps_feed_evade_focus(self):
        def jumps():
            self.focus(3); before = S.score("slf.raw.evade") or 0
            for _ in range(4): S.bot.jump()
            S.wait_cycle(); S.wait_cycle(); self.assertEqual(S.score("slf.raw.evade") - before, 4); return S.score("slf.sp")
        self.assertLessEqual(jumps(), 2)                                    # nothing there to evade
        S.as_player('summon minecraft:husk ~3 ~ ~ {NoAI:1b,Silent:1b,PersistenceRequired:1b,Tags:["slf.test"]}'); self.assertEqual(jumps(), 12)      # close to a monster: three times as much

    def test_ideal_motion_triples_progress(self):
        ask = f"execute as {S.player} if predicate slf:ideal_motion"
        self.assertNotIn("passed", S.cmd(ask))                      # standing still
        S.bot.sprint(True); S.wait_ticks(2); self.assertNotIn("passed", S.cmd(ask))   # sprinting on the ground
        self.focus(1); S.bot.leave_ground(); S.bot.hold_air(0.15)
        self.assertIn("passed", S.cmd(ask))                         # sprinting and airborne
        S.cmd(f"scoreboard players add {S.player} slf.raw.dmg 100"); S.bot.hold_air(1.5)   # airborne across a whole cycle
        S.bot.land(); S.bot.sprint(False); S.wait_ticks(4)
        self.assertEqual(S.score("slf.sp"), 300)

    def test_melee_hits_feed_damage_focus_and_real_kills_give_exp(self):
        S.cmd(f"gamemode survival {S.player}"); S.cmd(f"clear {S.player}")
        S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:netherite_sword"); self.set("slf.exp", 0)
        S.as_player('summon minecraft:zombie ~1.5 ~ ~ {NoAI:1b,Tags:["slf.test"],PersistenceRequired:1b}'); S.wait_ticks(6)
        target = S.entity_uuid("@e[type=minecraft:zombie,tag=slf.test,limit=1]")
        self.assertIn(target, S.bot.entities, "the client never saw the zombie spawn")
        self.focus(1); before = S.score("slf.raw.dmg") or 0
        for _ in range(6):
            if "passed" not in S.cmd("execute if entity @e[type=minecraft:zombie,tag=slf.test]"): break
            S.bot.attack(target); time.sleep(0.75)
        self.assertNotIn("passed", S.cmd("execute if entity @e[type=minecraft:zombie,tag=slf.test]"), "zombie survived six sword hits")
        S.wait_cycle(); S.wait_cycle()
        dealt = S.score("slf.raw.dmg") - before
        # the statistic is in tenths of a health point and is counted after the zombie's armour
        self.assertTrue(150 <= dealt <= 260, f"killing a 20 HP zombie counted {dealt}")
        self.assertEqual(S.score("slf.sp"), dealt)
        self.assertEqual(S.score("slf.exp"), 10)

    def test_damage_taken_feeds_def_focus_and_triggers_ignition(self):
        S.cmd(f"gamemode survival {S.player}"); S.cmd(f"tag {S.player} add slf.skill.ignition"); S.wait_cycle(); S.cmd(f"effect clear {S.player}")
        self.focus(4); before = S.score("slf.raw.def") or 0
        S.cmd(f"damage {S.player} 4 minecraft:generic"); S.wait_cycle(); S.wait_cycle()
        self.assertEqual(S.score("slf.raw.def") - before, 40); self.assertEqual(S.score("slf.sp"), 40)
        fx = S.effects(); self.assertIn("strength", fx); self.assertIn("speed", fx)


class SpiritFist(Base):
    """The Monk's colours (tools/gen_spirit_fist.py): calling, mixing, landing them, and no weapons."""
    def monk(self, *jobs):
        self.grant("monk", *jobs); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode survival {S.player}"); self.mana(60); S.wait_cycle(); self.mana(60); S.wait_ticks(2)

    def mana(self, n): self.set("slf.stat.mp", 20); self.set("slf.mana_max", 60); self.set("slf.mana", n)

    def husk(self, x=2): S.as_player(f'summon minecraft:husk ~{x} ~ ~ {{NoAI:1b,Silent:1b,PersistenceRequired:1b,Tags:["slf.test","slf.husk{x}"]}}'); S.wait_ticks(3)

    def test_red_then_black_makes_flame_crimson(self):
        self.monk(); bare, armour = S.attribute("attack_damage"), S.attribute("armor")
        self.assertIn("slf.skill.spirit_fist", S.tags())
        S.as_player("function slf:fist/again"); S.wait_ticks(2)
        self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage"), S.attribute("armor")), (1, bare + 2, armour + 4)); self.assertLess(S.score("slf.mana"), 60)
        self.assertIn("Count: 2", S.cmd("execute if entity @e[tag=slf.fist_fx]"))                                    # a flame for each fist
        S.as_player("function slf:fist/again"); S.wait_ticks(2)
        self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage"), S.attribute("armor")), (3, bare + 7, armour + 4))
        self.set("slf.fist_t", 1); S.wait_ticks(4)
        self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage"), S.attribute("armor")), (0, bare, armour)); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.fist_fx]"))

    def test_sneaking_twice_with_an_empty_hand_calls_it(self):
        self.monk()
        def twice(pause):
            for _ in range(2): S.bot.press(sneak=True); time.sleep(0.1); S.bot.press(); time.sleep(pause)      # real time: asking the server for ticks takes longer than a tap
        twice(0.7); self.assertFalse(S.score("slf.fist"))                                                           # too slowly
        S.wait_ticks(10); twice(0.1); S.wait_ticks(2); self.assertEqual(S.score("slf.fist"), 1)
        S.as_player("function slf:fist/end"); S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:bread"); S.wait_ticks(10); twice(0.1); S.wait_ticks(2); self.assertEqual(S.score("slf.fist"), 0)

    def test_black_hits_hardest_right_after_the_call(self):
        self.monk(); bare = S.attribute("attack_damage"); S.as_player("function slf:fist/call/black"); S.wait_ticks(1)
        self.assertEqual(S.attribute("attack_damage"), bare + 10); self.husk(); S.as_player("damage @e[tag=slf.husk2,limit=1] 1 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage")), (2, bare + 5))

    def test_no_mana_no_colour(self):
        self.monk(); self.set("slf.mana", 3); S.as_player("function slf:fist/call/red"); self.assertFalse(S.score("slf.fist"))
        mark = S.bot.mark(); self.mana(60); S.as_player("trigger slf.menu set 14"); S.wait_ticks(4)                   # Dark Overstrike: a Monk Soldier's
        self.assertFalse(S.score("slf.fist")); self.assertTrue(any("have not learned" in c for c in S.bot.chat_since(mark)))

    def test_dark_overstrike_strikes_everything_near_and_wears_you_out(self):
        self.monk("monk_soldier"); self.husk(2); self.husk(4); S.as_player("trigger slf.menu set 14"); S.wait_ticks(4); self.assertEqual(S.score("slf.fist"), 4)
        S.as_player("damage @e[tag=slf.husk2,limit=1] 1 minecraft:player_attack by @s"); S.wait_ticks(4)
        near = float(re.search(r"([\d.]+)f", S.cmd("data get entity @e[tag=slf.husk4,limit=1] Health")).group(1)); self.assertLess(near, 16)
        self.assertEqual(S.score("slf.fist"), 0); self.assertIn("minecraft:slowness", S.cmd(f"data get entity {S.player} active_effects"))

    def test_daybreak_a_punched_arrow_flies_back(self):
        self.monk("monk_soldier", "warrior_monk"); S.platform(); S.as_player("trigger slf.menu set 15"); S.wait_ticks(4); self.assertEqual(S.score("slf.fist"), 5)
        arrow = lambda speed: S.as_player(f'summon minecraft:arrow ~ ~1.5 ~6 {{Motion:[0.0,0.0,{-speed}],NoGravity:1b,Tags:["slf.test","slf.arrow"]}}')
        flight = lambda: float(re.findall(r"(-?[\d.]+(?:E-?\d+)?)d", S.cmd("data get entity @e[tag=slf.arrow,limit=1] Motion"))[2])
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.fist_guard]"))                                  # nothing in the way of ordinary punches
        arrow(0.1); S.wait_ticks(12); self.assertLess(flight(), 0)                                                   # in reach, but not punched: it keeps coming
        S.bot.attack(S.entity_uuid("@e[tag=slf.fist_guard,limit=1]")); S.wait_ticks(4); self.assertGreater(flight(), 0.05)
        S.cmd("kill @e[tag=slf.arrow]"); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.fist_guard]"))
        S.wait_ticks(10); S.cmd(f"effect clear {S.player}"); S.cmd(f"effect give {S.player} minecraft:instant_health 1 4 true"); S.wait_ticks(3)
        arrow(1.0); S.wait_ticks(12); self.assertLess(float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health")).group(1)), 20)      # what isn't punched hits

    def test_baby_blue_smash_is_stronger_from_the_air(self):
        self.monk("monk_soldier", "warrior_monk"); S.platform(); bare = S.attribute("attack_damage"); S.as_player("trigger slf.menu set 16"); S.wait_ticks(4)
        self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage")), (6, bare + 6)); self.assertIn("minecraft:jump_boost", S.cmd(f"data get entity {S.player} active_effects"))
        S.bot.leave_ground(); S.bot.hold_air(0.4); self.assertEqual(S.attribute("attack_damage"), bare + 16); S.bot.land(); S.wait_ticks(4); self.assertEqual(S.attribute("attack_damage"), bare + 6)
        self.husk(); S.as_player("damage @e[tag=slf.husk2,limit=1] 1 minecraft:player_attack by @s"); S.wait_ticks(3); self.assertEqual((S.score("slf.fist"), S.attribute("attack_damage")), (0, bare))      # one punch

    def test_weapons_do_nothing_in_a_monks_hands(self):
        self.monk(); bare = S.attribute("attack_damage")
        for weapon in ("minecraft:diamond_sword", "minecraft:mace"):
            S.cmd(f"item replace entity {S.player} weapon.mainhand with {weapon}"); S.wait_ticks(3); self.assertEqual(S.attribute("attack_damage"), 0, weapon)
        S.cmd(f"clear {S.player}"); S.wait_ticks(3); self.assertEqual(S.attribute("attack_damage"), bare)
        self.set("slf.level", 24); S.wait_cycle(); self.assertEqual(S.attribute("attack_damage"), bare + 2)           # fists harden with the level
        S.as_player("function slf:admin/reset_player"); S.wait_cycle(); self.assertEqual(S.attribute("attack_damage"), 1)
        self.grant("swordsman"); S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:diamond_sword"); S.wait_ticks(3); self.assertGreaterEqual(S.attribute("attack_damage"), 7)


class SkillBonuses(Base):
    """Every skill in the generated table really changes the player, and stops when the skill is lost."""
    def modifiers(self):
        path = os.path.join(REPO, "data_pack", "data", "slf", "function", "skills", "attributes.mcfunction"); found = []
        for line in open(path, encoding="utf-8").read().splitlines():
            m = re.match(r"execute as @a\[tag=slf\.skill\.([a-z_]+)\] run attribute @s minecraft:([a-z_]+) modifier add (\S+) (\S+) (\S+)", line)
            if m: found.append((m.group(1), m.group(2), m.group(3), float(m.group(4))))
        return found

    def test_every_skill_modifier_applies_and_is_removed(self):
        mods = self.modifiers(); self.assertGreaterEqual(len(mods), 80)
        for skill in sorted({m[0] for m in mods}): S.cmd(f"tag {S.player} add slf.skill.{skill}")
        S.wait_cycle()
        for skill, attr, mid, amount in mods:
            with self.subTest(skill=skill, attribute=attr):
                self.assertAlmostEqual(S.attribute(attr, f"modifier value get {mid}"), amount, places=3)
        S.as_player("function slf:admin/reset_player"); S.wait_cycle(); S.wait_ticks(5)
        left = [mid for _, attr, mid, _ in mods if S.attribute(attr, f"modifier value get {mid}") is not None]
        self.assertEqual(left, [], "modifiers stayed after the skills were removed")
        self.assertEqual(S.attribute("max_health"), 20.0)

    def test_class_skills_change_real_numbers(self):
        self.grant("fighter"); S.wait_cycle()   # megaton_swing +1 damage, front_position +2 armour, rigid_strength +20% knockback resistance
        S.cmd(f"clear {S.player}"); S.wait_ticks(4)   # empty hands and no armour, so only the skills count
        self.assertEqual(S.attribute("attack_damage"), 2.0); self.assertEqual(S.attribute("armor"), 2.0)
        self.assertAlmostEqual(S.attribute("knockback_resistance"), 0.2, places=3)

    def test_mana_skills(self):
        self.grant("magician"); S.wait_cycle()       # chanting_and_memorizing +20 max mana, tanda_breathing +1 regen
        self.assertEqual(S.score("slf.mana_max"), 40)
        self.set("slf.mana", 0); S.wait_cycle(); S.wait_cycle(); mana = S.score("slf.mana"); self.assertTrue(2 <= mana <= 8, mana)
        self.assertIn("night_vision", S.effects())   # wisdoms_divine_eye


class Altar(Base):
    def tearDown(self): S.as_player("function slf:altar/remove")

    def place(self):
        S.platform(); mark = S.bot.mark(); S.as_player("function slf:altar/place"); S.wait_ticks(4)
        self.assertTrue(any("Altar of Awakening placed" in c for c in S.bot.chat_since(mark)))

    def test_altar_is_built(self):
        self.place()
        for offset, block in (("~ ~ ~4", "gilded_blackstone"), ("~ ~1 ~4", "crying_obsidian"), ("~ ~2 ~4", "end_rod"),
                              ("~2 ~1 ~6", "soul_lantern"), ("~-2 ~ ~2", "polished_blackstone_wall"), ("~ ~-1 ~4", "polished_blackstone_bricks")):
            self.assertIn("passed", S.cmd(f"execute at {S.player} if block {offset} minecraft:{block}"), f"{block} missing at {offset}")
        self.assertIn("passed", S.cmd("execute if entity @e[type=minecraft:marker,tag=slf.altar]"))
        self.assertIn("passed", S.cmd("execute if entity @e[type=minecraft:text_display,tag=slf.altar_label]"))

    def test_walking_up_awakens_only_the_worthy(self):
        self.grant("swordsman"); self.set("slf.level", 99); S.wait_cycle()
        self.assertEqual(S.score("slf.standby"), 0)
        mark = S.bot.mark(); self.place(); S.wait_cycle(); S.wait_cycle()          # arrives without a level 100+ kill
        self.assertEqual(S.score("slf.awakened"), 0); self.assertTrue(any("altar is dormant" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark))
        self.assertEqual(sum("altar is dormant" in c for c in S.bot.chat_since(mark)), 1, "the altar repeated itself while the player stood there")
        S.as_player("tp @s ~ ~ ~-12"); S.wait_cycle(); self.assertNotIn("slf.at_altar", S.tags())
        self.set("slf.standby", 1); self.set("slf.exp_extend", 6000); S.as_player("tp @s ~ ~ ~12"); S.wait_cycle(); S.wait_cycle()
        self.assertEqual((S.score("slf.awakened"), S.score("slf.standby")), (1, 0))
        S.wait_cycle(); S.wait_cycle(); self.assertEqual(S.score("slf.level"), 100)

    COMPASS = "minecraft:compass[minecraft:custom_data~{slf_altar_compass:1b}]"

    def compasses(self):
        m = re.search(r"Found (\d+) matching", S.cmd(f"clear {S.player} {self.COMPASS} 0")); return int(m.group(1)) if m else 0

    def test_altar_rises_when_first_needed_and_the_compass_leads_to_it(self):
        S.cmd(f"clear {S.player}"); self.grant("swordsman"); S.cmd(f"clear {S.player}")
        px, _, pz = [float(v) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]
        self.set("slf.level", 99); self.set("slf.standby", 1); mark = S.bot.mark()
        deadline = time.time() + 90
        while time.time() < deadline and S.score("slf.timer", "#altar_placed") != 1: time.sleep(1)
        self.assertEqual(S.score("slf.timer", "#altar_placed"), 1, f"no altar rose; chat: {S.bot.chat_since(mark)}")
        S.wait_ticks(10); chat = "\n".join(S.bot.chat_since(mark))
        self.assertIn("99 Extend.", chat); self.assertIn("is rising", chat); self.assertIn("has risen", chat)
        ax, ay, az = (S.score("slf.timer", f"#altar_{k}") for k in "xyz")
        self.assertIn(f"stands at {ax} {ay} {az}", chat)
        d = ((ax - px) ** 2 + (az - pz) ** 2) ** 0.5   # 320 away, or 480 if no spot on the inner ring was dry ground
        ring = 320 if S.score("slf.timer", "#altar_moves") < 8 else 480
        self.assertTrue(ring - 20 <= d <= ring + 20, f"altar at {ax},{az} is {d:.0f} from the player at {px},{pz}, expected about {ring}")
        self.assertEqual(self.compasses(), 1, "no altar compass was given")
        target = S.cmd(f'data get entity {S.player} Inventory[{{components:{{"minecraft:custom_data":{{slf_altar_compass:1b}}}}}}].components."minecraft:lodestone_tracker".target.pos')
        self.assertIn(f"[I; {ax}, {ay}, {az}]", target, target)
        S.cmd(f"tp {S.player} {ax} {ay + 10} {az}"); S.wait_ticks(60)      # let the area load before looking at blocks
        for dy, block in ((-1, "polished_blackstone_bricks"), (0, "gilded_blackstone"), (1, "crying_obsidian"), (2, "end_rod")):
            self.assertIn("passed", S.cmd(f"execute if block {ax} {ay + dy} {az} minecraft:{block}"), f"{block} missing in the raised altar")
        for dx, dz in ((0, 0), (-2, -2), (2, 2), (-2, 2), (2, -2)):             # under the centre and the four corners of the base
            for bad in ("minecraft:air", "minecraft:water", "minecraft:lava", "#minecraft:leaves"):
                self.assertNotIn("passed", S.cmd(f"execute if block {ax + dx} {ay - 2} {az + dz} {bad}"), f"the altar stands on {bad} at offset {dx},{dz}")
        self.assertIn("passed", S.cmd(f"execute positioned {ax} {ay} {az} if entity @e[type=minecraft:text_display,tag=slf.altar_label,distance=..6]"))
        mark = S.bot.mark(); self.click("Altar", "trigger slf.menu"); S.wait_ticks(4)
        self.assertTrue(any("compass points the way" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark))
        self.assertEqual(self.compasses(), 1, "asking again handed out a second compass")
        S.cmd(f"tp {S.player} {ax + 1}.5 {ay + 1} {az + 2}.5"); S.wait_cycle(); S.wait_cycle()
        self.assertEqual((S.score("slf.awakened"), S.score("slf.standby")), (1, 0))
        S.cmd(f"clear {S.player}")

    def test_raised_altar_avoids_water(self):
        """Regression: a real-client check found an altar raised on the open ocean (surface y=63)."""
        S.cmd(f"tp {S.player} {HOME}"); px, _, pz = [int(float(v)) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]
        found = None                                                            # find ocean somewhere near, then aim the altar at it
        for r in range(150, 1500, 150):
            for dx, dz in ((r, 0), (0, r), (-r, 0), (0, -r)):
                out = S.cmd(f"execute positioned {px + dx} 64 {pz + dz} run locate biome #minecraft:is_ocean")
                m = re.search(r"\[(-?\d+), (?:-?\d+|~), (-?\d+)\]", out)
                if m: found = (int(m.group(1)), int(m.group(2))); break
            if found: break
        self.assertTrue(found, "no ocean near the test spawn")
        ox, oz = found
        # raise as if a player stood 320 blocks north of the ocean point: direction 0 (south, +z) makes it the first candidate
        S.cmd("scoreboard players set #altar_pending slf.timer 1"); S.cmd("scoreboard players set #altar_moves slf.timer 0"); S.cmd("scoreboard players set #altar_dir slf.timer 0")
        S.cmd(f"data modify storage slf:altar px set value {ox}"); S.cmd(f"data modify storage slf:altar pz set value {oz - 320}")
        S.cmd("function slf:altar/create_pick")
        deadline = time.time() + 150
        while time.time() < deadline and S.score("slf.timer", "#altar_placed") != 1 and S.score("slf.timer", "#altar_pending") == 1: time.sleep(1)
        self.assertEqual(S.score("slf.timer", "#altar_placed"), 1, f"no altar rose (moves tried: {S.score('slf.timer', '#altar_moves')})")
        ax, ay, az = (S.score("slf.timer", f"#altar_{k}") for k in "xyz")
        S.cmd(f"tp {S.player} {ax} {ay + 10} {az}"); S.wait_ticks(60)
        self.assertIn("passed", S.cmd(f"execute if block {ax} {ay} {az} minecraft:gilded_blackstone"))
        for dx, dz in ((0, 0), (-2, -2), (2, 2), (-2, 2), (2, -2)):
            for bad in ("minecraft:air", "minecraft:water", "minecraft:lava", "#minecraft:leaves"):
                self.assertNotIn("passed", S.cmd(f"execute if block {ax + dx} {ay - 2} {az + dz} {bad}"), f"the altar stands on {bad}")
        self.assertGreaterEqual(S.score("slf.timer", "#altar_moves"), 1, "the ocean spot was not skipped")
        self.assertTrue(300 <= ((ax - ox) ** 2 + (az - oz + 320) ** 2) ** 0.5 <= 500, "the moved altar left the rings around the player")

    def test_only_one_altar_rises(self):
        self.grant("swordsman"); self.set("slf.level", 99); self.set("slf.standby", 1)
        deadline = time.time() + 3
        while time.time() < deadline and S.score("slf.timer", "#altar_pending") != 1: time.sleep(0.05)
        self.assertEqual(S.score("slf.timer", "#altar_pending"), 1, "reaching 99 Extend did not start raising an altar")
        mark = S.bot.mark(); S.as_player("trigger slf.menu set 6"); S.wait_ticks(3)       # asking while it may still be rising
        chat = S.bot.chat_since(mark)
        if S.score("slf.timer", "#altar_placed") != 1:                                     # (the far chunk can already exist: then it rises at once)
            self.assertTrue(any("is rising" in c for c in chat), chat)
        S.as_player("function slf:altar/place"); S.wait_ticks(4)                          # an admin-placed altar takes over
        self.assertEqual(S.score("slf.timer", "#altar_pending"), 0)
        placed = [S.score("slf.timer", f"#altar_{k}") for k in "xyz"]; S.wait_ticks(80)
        self.assertEqual([S.score("slf.timer", f"#altar_{k}") for k in "xyz"], placed, "the far altar was still raised after one was placed")

    def test_menu_points_to_the_altar_once_placed(self):
        self.grant("swordsman"); self.set("slf.level", 99); S.wait_cycle(); self.place()   # no level 100+ kill yet: the altar stays dormant
        S.as_player("tp @s ~ ~ ~-12"); S.wait_cycle(); self.set("slf.standby", 1)
        chat = self.click("Altar", "trigger slf.menu")
        self.assertTrue(any("Altar of Awakening stands at" in c for c in chat), chat)
        self.assertEqual(S.score("slf.awakened"), 0)   # the menu only gives directions: no shortcut past the altar


class TestSuite(Base):
    """The operator test tools (/function slf:test/menu) work in game."""
    def count_slf_items(self):
        """Without the crystal and the journal, which everybody has."""
        n = lambda what: int((re.search(r"Count: (\d+)", S.cmd(f"execute if items entity {S.player} container.* *[{what}]")) or [0, 0])[1])
        return n("minecraft:custom_model_data|minecraft:custom_data~{slf:{}}") - n("minecraft:custom_data~{slf_crystal:true}") - n("minecraft:custom_data~{slf_journal:true}")

    def item_names(self):
        """Each slot read separately: one reply over RCON is cut off at about 4 KB."""
        return [S.cmd(f'data get entity {S.player} Inventory[{{Slot:{n}b}}].components."minecraft:item_name"') for n in range(36)]

    def test_every_kit_gives_every_item_with_a_real_name(self):
        for kit in ("weapons", "great_weapons", "armor", "skill_books", "materials", "trophies", "supplies"):
            with self.subTest(kit):
                text = open(os.path.join(REPO, "data_pack", "data", "slf", "function", "test", "kit", f"{kit}.mcfunction"), encoding="utf-8").read()
                expected = sum({**gen_weapons.WEAPONS, **gen_items.ITEMS}.get(n, {}).get("count", 1) for n in re.findall(r"function slf:give/([a-z0-9_]+)", text))
                learn = os.path.join(REPO, "data_pack", "data", "slf", "function", "skills", "learn")
                consumed = {f[:-11]: n for n in re.findall(r"function slf:give/([a-z0-9_]+)", text) for f in os.listdir(learn)
                            if f'"slf.{n}"' in open(os.path.join(learn, f), encoding="utf-8").read()}   # books that teach on first pickup
                S.cmd(f"clear {S.player}"); S.as_player(f"function slf:test/kit/{kit}"); S.wait_ticks(6)
                self.assertEqual(self.count_slf_items(), expected - len(consumed))
                for skill in consumed: self.assertIn(f"slf.skill.{skill}", S.tags(), f"picking up its book did not teach {skill}")
                if consumed:   # once learned, a second kit keeps every book
                    S.cmd(f"clear {S.player}"); S.as_player(f"function slf:test/kit/{kit}"); S.wait_ticks(6)
                    self.assertEqual(self.count_slf_items(), expected)
                bad = [n for n in self.item_names() if "'{" in n or "'\"" in n]
                self.assertEqual(bad, [], "an item name is a quoted JSON string, which shows as raw text")
        S.cmd(f"clear {S.player}")

    def test_boss_drops_have_real_names(self):
        """Regression: loot tables stored names as JSON strings, shown in game as {"translate":...}."""
        S.cmd(f"clear {S.player}"); S.cmd(f"loot give {S.player} loot slf:ravenous_snake_drops")   # the Ravenous Fang always drops
        out = S.cmd(f'data get entity {S.player} Inventory[{{components:{{"minecraft:item_model":"slf:ravenous_fang"}}}}].components."minecraft:item_name"')
        self.assertIn("Ravenous Fang", out); self.assertNotIn("'{", out)
        S.cmd(f"clear {S.player}")

    def test_every_class_setup(self):
        grant = os.path.join(REPO, "data_pack", "data", "slf", "function", "class", "grant")
        for f in sorted(os.listdir(grant)):
            k = f[:-11]; cid = int(re.search(r"slf\.class (\d+)", open(os.path.join(grant, f), encoding="utf-8").read()).group(1))
            with self.subTest(k):
                S.as_player(f"function slf:test/class/{k}"); S.wait_ticks(2)
                self.assertEqual(S.score("slf.class"), cid); self.assertIn("slf.class_chosen", S.tags())

    def test_every_menu_button(self):
        mark = S.bot.mark(); S.as_player("function slf:test/menu"); S.wait_ticks(4)
        buttons = S.bot.clicks_since(mark); self.assertGreater(len(buttons), 50)
        for label, command in buttons:
            with self.subTest(label):
                out = S.as_player(command.lstrip("/"))
                self.assertFalse(re.search(r"Unknown|Incorrect|Expected|Invalid", out), f"{label} -> {command}: {out}")
        S.as_player("function slf:altar/remove"); S.cmd(f"clear {S.player}"); S.cmd("kill @e[type=minecraft:pillager]")


class Mobs(Base):
    """SLF mobs: the Vorpal Bunny. Its level sets its stats, the EXP it gives, and whether killing it earns a Vorpal Soul."""
    BUNNY = "@e[tag=slf.vorpal_bunny,limit=1,sort=nearest]"

    def spawn(self, level=None):
        S.as_player("function slf:test/mob/vorpal_bunny_30" if level == 30 else "function slf:test/mob/vorpal_bunny"); S.wait_ticks(3)

    def kill_bunny(self):
        S.cmd(f"gamemode survival {S.player}")
        out = S.as_player(f"damage {self.BUNNY} 100000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(6)

    def test_bunny_stats_follow_its_level(self):
        self.spawn(30)
        self.assertIn("99", S.cmd(f"data get entity {self.BUNNY} RabbitType"))           # vanilla's Killer Bunny: hostile
        self.assertIn("Vorpal Bunny Lv.30", S.cmd(f"data get entity {self.BUNNY} CustomName"))
        self.assertIn("is 70.0", S.cmd(f"attribute {self.BUNNY} minecraft:max_health base get"))   # 10 + 2 a level
        self.assertIn("is 9.0", S.cmd(f"attribute {self.BUNNY} minecraft:attack_damage base get"))  # 2 + level/4
        self.assertIn("70.0f", S.cmd(f"data get entity {self.BUNNY} Health"))
        self.assertIn("slf:vorpal_bunny_drops", S.cmd(f"data get entity {self.BUNNY} DeathLootTable"))
        self.assertIn("is 0.38", S.cmd(f"attribute {self.BUNNY} minecraft:movement_speed base get"))   # faster than a rabbit
        tags = S.cmd(f"data get entity {self.BUNNY} Tags")                                 # 30 = 0b11110
        for b in range(8): self.assertEqual(f'"slf.lvb{b}"' in tags, b in (1, 2, 3, 4), (b, tags))

    def test_random_level_is_8_to_30(self):
        for _ in range(5): self.spawn()
        levels = [int(m) for m in re.findall(r'"Vorpal Bunny Lv\.(\d+)"', S.cmd("execute as @e[tag=slf.vorpal_bunny] run data get entity @s CustomName"))]
        self.assertEqual(len(levels), 5, levels); self.assertTrue(all(8 <= v <= 30 for v in levels), levels)

    def test_low_level_player_gets_exp_by_level_and_a_vorpal_soul(self):
        self.grant("swordsman"); self.set("slf.level", 5); self.set("slf.exp", 0); self.set("slf.vorpal_soul", 0)
        self.spawn(30); self.kill_bunny()
        self.assertEqual(S.score("slf.exp"), 32)            # its level + the 2 every kill gives
        self.assertEqual(S.score("slf.vorpal_soul"), 1)     # level 30 >= player level 5 + 20
        self.assertEqual(S.score("slf.kill_lv"), 0)

    def test_no_vorpal_soul_when_the_bunny_is_not_20_levels_higher(self):
        self.grant("swordsman"); self.set("slf.level", 20); self.set("slf.exp", 0); self.set("slf.vorpal_soul", 0)
        self.spawn(30); self.kill_bunny()
        self.assertEqual(S.score("slf.exp"), 30 // 4 + 2)   # a forest monster: a quarter of its level from player level 12
        self.assertEqual(S.score("slf.vorpal_soul"), 0)

    def test_bunny_attacks_players(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.wait_ticks(4)
        S.as_player("scoreboard players set #spawn_lv slf.mob_level 12"); S.as_player("execute positioned ~2 ~ ~ run function slf:mob/vorpal_bunny/spawn")
        health = None
        for _ in range(20):
            S.wait_ticks(10); health = float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health")).group(1))
            if health < 20: break
        S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10")
        self.assertLess(health, 20, "the Vorpal Bunny never hurt the player")

    def test_wild_rabbits_near_players_become_vorpal_bunnies(self):
        S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:desert")
        for i in range(10): S.as_player(f'summon minecraft:rabbit ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"]}}')
        S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.vorpal_bunny]"), "desert rabbits became Vorpal Bunnies")
        S.cmd("kill @e[tag=slf.test]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:forest")
        for i in range(15): S.as_player(f'summon minecraft:rabbit ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"]}}')
        S.as_player('summon minecraft:rabbit ~ ~ ~-3 {Tags:["slf.test","pet"],CustomName:"Thumper"}')
        S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("passed", S.cmd("execute if entity @e[type=minecraft:rabbit,tag=slf.test,tag=slf.vorpal_bunny]"))   # 1 in 3 each: 15 all staying normal is ~0.2%
        self.assertIn("passed", S.cmd("execute if entity @e[type=minecraft:rabbit,tag=slf.test,tag=!slf.vorpal_bunny]"))  # and not all of them
        self.assertIn("failed", S.cmd("execute if entity @e[type=minecraft:rabbit,tag=slf.test,tag=!slf.seen]"))         # every one got its single roll
        self.assertIn("failed", S.cmd("execute if entity @e[tag=pet,tag=slf.vorpal_bunny]"))                           # a named rabbit stays a pet


class Bosses(Base):
    """The Colossi in the pack: stats from level, boss bars, the boss kill reward, natural encounters, Lycagon leaving at dawn."""
    # id: (body, level, full name, size)
    BOSSES = {"lycagon": ("wolf", 115, "Lycagon the Nightslayer", 3.0),
              "ctarnidd": ("elder_guardian", 110, "Ctarnidd of the Abyss", 2.0), "siegwurm": ("ghast", 120, "Siegwurm the Sky Ruler", 1.5),
              "wethermon": ("wither_skeleton", 125, "Wethermon the Tombguard", 1.6)}

    def tearDown(self):
        S.cmd("kill @e[tag=slf.mob]"); S.cmd("time set 1000"); S.cmd(f"gamemode creative {S.player}")

    def boss(self, bid): return f"@e[tag=slf.boss_{bid},limit=1]"

    def test_each_boss_has_its_stats_name_and_bar(self):
        for bid, (body, lv, name, scale) in self.BOSSES.items():
            with self.subTest(bid):
                S.cmd("kill @e[tag=slf.mob]"); S.as_player(f"function slf:test/mob/boss_{bid}"); S.wait_ticks(3)
                self.assertIn("passed", S.cmd(f"execute if entity @e[type=minecraft:{body},tag=slf.boss_{bid}]"))
                self.assertIn(f"{name} Lv.{lv}", S.cmd(f"data get entity {self.boss(bid)} CustomName"))
                self.assertIn(f"is {lv * 4}.0", S.cmd(f"attribute {self.boss(bid)} minecraft:max_health get"))
                self.assertIn(f"is {scale}", S.cmd(f"attribute {self.boss(bid)} minecraft:scale base get"))
                health = float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {self.boss(bid)} Health")).group(1))
                self.assertGreater(health, lv * 4 - 10)   # full health, give or take a scrape from the terrain it spawned in
                S.wait_ticks(65)                          # the bar waits while the boss's intro card shows (60 ticks)
                def read(): return (int(re.search(r"value of (\d+)", S.cmd(f"bossbar get slf:{bid} value")).group(1)),
                                    float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {self.boss(bid)} Health")).group(1)))
                self.wait_for(lambda: abs(read()[0] - read()[1]) <= 2, 5)   # a server running behind is still showing the card: the bar is 0
                bar, now = read()
                self.assertLessEqual(abs(bar - now), 2, f"the bar ({bar}) does not follow the boss's health ({now})")   # Ctarnidd dries out on land
                self.assertGreater(bar, lv * 4 - 40)
                self.assertIn("shown", S.cmd(f"bossbar get slf:{bid} visible"))
        S.cmd("kill @e[tag=slf.mob]"); S.wait_cycle()
        for bid in self.BOSSES: self.assertIn("hidden", S.cmd(f"bossbar get slf:{bid} visible"), bid)

    def test_wethermon_carries_its_blade_and_does_not_drop_its_gear(self):
        S.as_player("function slf:test/mob/boss_wethermon"); S.wait_ticks(3)
        # the blade is part of its body; what the skeleton holds can't be seen, and its strength and armour are its own
        self.assertIn("slf:nothing", S.cmd(f"data get entity {self.boss('wethermon')} equipment.mainhand"))
        self.assertIn("mainhand: 0.0f", S.cmd(f"data get entity {self.boss('wethermon')} drop_chances"))
        for name, value in (("attack_damage", 23), ("armor", 20), ("armor_toughness", 12)): self.assertIn(f"is {value}.0", S.cmd(f"attribute {self.boss('wethermon')} minecraft:{name} get"), name)

    def test_boss_kill_gives_exp_soul_and_opens_the_gate(self):
        self.grant("swordsman"); self.set("slf.exp", 0); self.set("slf.vorpal_soul", 0); self.set("slf.boss_gate", 0); self.set("slf.boss_kills", 0)
        self.set("slf.sp_points", 0); S.cmd(f"tag {S.player} remove slf.ume_wethermon")
        self.set("slf.level", 40)   # (the next level needs 5000 EXP), so the reward can't be spent on a level-up before it is read
        S.as_player("function slf:test/mob/boss_wethermon"); S.wait_ticks(3); S.cmd(f"gamemode survival {S.player}")
        out = S.as_player(f"damage {self.boss('wethermon')} 100000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(6)
        self.assertEqual(S.score("slf.exp"), 125 + 2 + 2400)   # its level + every kill's 2 + the boss reward; not also an elite (wither skeleton) kill
        self.assertEqual((S.score("slf.boss_gate"), S.score("slf.boss_kills"), S.score("slf.vorpal_soul")), (1, 1, 1))
        self.assertEqual(S.score("slf.sp_points"), 20 + 200)   # Unique Monster Encounter + Unique Monster Break

    def count(self, model):
        m = re.search(r"Count: (\d+)", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="{model}"]'))
        return int(m.group(1)) if m else 0

    def test_colossus_spoils(self):
        """The drops from the series: Wethermon's and Ctarnidd's, once per player."""
        S.cmd(f"clear {S.player}"); S.cmd(f"tag {S.player} remove slf.spoils_wethermon"); S.cmd(f"tag {S.player} remove slf.spoils_ctarnidd")
        wethermon = ("slf:tome_of_truth_tombguard", "slf:inventoria_key", "slf:ether_reactor", "slf:brooch_of_faraway_prayer")
        for kill in (1, 2):   # a second win gives nothing new
            S.as_player("function slf:test/mob/boss_wethermon"); S.wait_ticks(3)
            S.as_player(f"damage {self.boss('wethermon')} 100000 minecraft:player_attack by @s"); S.wait_ticks(6)
            for model in wethermon: self.assertEqual(self.count(model), 1, f"{model} after win {kill}")
            self.assertIn("Count: 1", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:custom_model_data={{strings:["slf.seiten_skillbook"]}}]'))
        self.assertIn("slf.spoils_wethermon", S.tags()); self.assertNotIn("slf.spoils", S.tags())
        S.as_player("function slf:test/mob/boss_ctarnidd"); S.wait_ticks(3)
        S.as_player(f"damage {self.boss('ctarnidd')} 100000 minecraft:player_attack by @s"); S.wait_ticks(6)
        self.assertEqual((self.count("slf:tome_of_truth_abyss"), self.count("slf:abyssal_warning_bell")), (1, 1))
        S.cmd(f"clear {S.player}")

    def test_lycagon_keeps_its_health(self):
        S.cmd("time set 1000"); S.as_player("function slf:test/mob/boss_lycagon"); S.wait_cycle(); S.wait_cycle()
        self.assertIn("is 460.0", S.cmd(f"attribute {self.boss('lycagon')} minecraft:max_health get"))
        health = float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {self.boss('lycagon')} Health")).group(1))
        self.assertGreater(health, 400)   # not clamped to a plain wolf's 8 (a scrape from the terrain is fine)

    def test_lycagon_hunts_players(self):
        S.platform(); S.cmd("time set 18000"); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.wait_ticks(4)
        S.as_player("execute positioned ~4 ~ ~ run function slf:mob/boss/lycagon/spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new")
        deaths = S.bot.deaths; hurt = False
        for _ in range(20):
            S.wait_ticks(10)
            m = re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health"))
            if S.bot.deaths > deaths or (m and float(m.group(1)) < 20): hurt = True; break
        S.cmd(f"gamemode creative {S.player}")
        self.assertTrue(hurt, "Lycagon never attacked: " + S.cmd(f"data get entity {self.boss('lycagon')} angry_at"))

    def test_night_encounter_and_dawn_departure(self):
        self.grant("swordsman"); self.set("slf.level", 60); S.cmd("time set 18000"); S.wait_ticks(2)   # on the ground: Lycagon lands within 24 blocks
        S.as_player("fill ~-12 199 ~-12 ~12 206 ~12 minecraft:air")      # ... but not on an earlier test's platform (S.platform), too high up for its messages to arrive
        self.assertIn("passed", S.cmd("execute if predicate slf:night"))
        self.assertIn("passed", S.cmd("execute if predicate slf:full_moon_night"))
        mark = S.bot.mark()
        S.as_player('function slf:mob/boss/encounter {id:"lycagon",place:"surface"}'); S.wait_ticks(4)
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.boss_lycagon]"))
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.boss_new]"))
        self.assertTrue(any("has appeared" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark))
        S.cmd("gamerule random_tick_speed 0"); self.addCleanup(S.cmd, "gamerule random_tick_speed 3")      # or decaying leaves drop sticks
        S.wait_cycle(); S.cmd("kill @e[type=minecraft:item]"); S.cmd("time set 1000"); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.boss_lycagon]"), "Lycagon stayed after dawn")
        self.assertIn("failed", S.cmd('execute if entity @e[type=minecraft:item,distance=..64]'), "Lycagon dropped loot when it left: " + S.cmd("execute as @e[type=minecraft:item,distance=..64] run data get entity @s"))
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.lycagon_part]"), "its body stayed behind")
        self.assertTrue(self.wait_for(lambda: any("vanishes with the dawn" in c for c in S.bot.chat_since(mark)), 3), S.bot.chat_since(mark))

    def test_night_boss_spawned_by_day_stays_until_after_a_night(self):
        S.cmd("time set 1000"); S.as_player("function slf:test/mob/boss_lycagon"); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.boss_lycagon]"))

    def test_roll_respects_place_and_level(self):
        """A level 5 player on the surface at night: nothing qualifies, even if every chance came up."""
        S.platform(); self.grant("swordsman"); self.set("slf.level", 5); S.cmd("time set 18000")
        for _ in range(30): S.as_player("function slf:mob/boss/roll")
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.boss]"))
        self.set("slf.level", 99)   # now Lycagon (night, open sky, 1.7%) qualifies
        for _ in range(400): S.as_player("function slf:mob/boss/roll")
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.boss_lycagon]"))   # 400 rolls at 1.7%: misses 0.1% of the time
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.boss_wethermon]"))   # Nether only
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.boss_ctarnidd]"))    # deep ocean, in the water only



class Colossi(Base):
    """Lycagon, Wethermon, Ctarnidd and Siegwurm: their bodies in moving parts, and each special attack: a ring first, a hit inside it, none outside."""
    LYC, WET = "@e[tag=slf.boss_lycagon,limit=1]", "@e[tag=slf.boss_wethermon,limit=1]"

    def tearDown(self):
        S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[tag=slf.strike]"); S.wait_ticks(2)
        for part in ("lycagon", "wethermon", "ctarnidd", "siegwurm"): S.cmd(f"kill @e[tag=slf.{part}_part]")
        S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect clear {S.player}"); S.cmd("time set 1000")

    def spawn(self, bid, away):
        """The boss stands still, away blocks before the player and facing them; its own timer never runs out."""
        S.platform(); S.cmd("time set 18000"); S.cmd(f"gamemode survival {S.player}"); S.as_player("tp @s ~ ~ ~ 0 0")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/boss/{bid}/spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new")
        boss = f"@e[tag=slf.boss_{bid},limit=1]"
        S.cmd(f"data merge entity {boss} {{NoAI:1b,Rotation:[180f,0f]}}"); S.cmd(f"scoreboard players set {boss} slf.timer 1000"); S.wait_ticks(3); return boss

    def do(self, boss, name): S.cmd(f"execute as {boss} at @s run function slf:mob/boss/{name}")

    def life(self): return float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health")).group(1))

    def dodge(self, start, ring, wait, step, resist=3):
        """Starts an attack twice: whoever steps out of the ring (step: where to) is not hit, whoever stays is."""
        for leave in (True, False):
            S.cmd(f"effect clear {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.cmd(f"effect give {S.player} resistance 20 {resist} true"); S.as_player("tp @s ~ ~ ~ 0 0"); S.wait_ticks(12)
            before = self.life(); start(); S.wait_ticks(2)
            self.assertIn("passed", S.cmd(f"execute if entity @e[tag=slf.fx_{ring}]"), f"no {ring}")
            if leave: S.as_player(f"tp @s {step}")
            S.wait_ticks(wait)
            if leave: self.assertGreaterEqual(self.life(), before, f"{ring}: hit outside it"); S.as_player("tp @s " + " ".join("~" if v == "~" else f"~{-int(v[1:])}" for v in step.split()))
            else: self.assertLess(self.life(), before, f"{ring}: not hit inside it")
            S.wait_ticks(30)

    def test_bodies_and_one_at_a_time(self):
        S.platform()
        for bid, parts in (("lycagon", 16), ("wethermon", 14), ("ctarnidd", 27), ("siegwurm", 17)):
            with self.subTest(bid):
                S.as_player(f"function slf:test/mob/boss_{bid}"); S.wait_ticks(4)
                self.assertIn(f"Count: {parts}", S.cmd(f"execute if entity @e[tag=slf.{bid}_part]"))
                self.assertIn("invisibility", S.cmd(f"data get entity @e[tag=slf.boss_{bid},limit=1] active_effects"))
                S.as_player(f"function slf:mob/boss/{bid}/spawn"); S.wait_ticks(2)
                self.assertIn("Count: 1", S.cmd(f"execute if entity @e[tag=slf.boss_{bid}]"))
                S.cmd(f"kill @e[tag=slf.{bid}_part]"); S.cmd(f"tag @e[tag=slf.boss_{bid}] remove slf.has_body")      # one from before its body (in this order: a new one can come at any moment once the tag is gone)
                self.assertTrue(self.wait_for(lambda: f"Count: {parts}" in S.cmd(f"execute if entity @e[tag=slf.{bid}_part]"), 10), "no new body")

    def test_they_fall_and_are_gone(self):
        for bid, wait in (("lycagon", 50), ("wethermon", 76), ("ctarnidd", 60), ("siegwurm", 90)):
            with self.subTest(bid):
                boss = self.spawn(bid, 5); S.cmd(f"damage {boss} 100000 minecraft:player_attack by {S.player}"); S.wait_ticks(8)
                self.assertEqual(S.score("slf.pose", f"@e[tag=slf.main_{bid},limit=1]"), 7, "it does not fall over")
                S.wait_ticks(wait); self.assertIn("failed", S.cmd(f"execute if entity @e[tag=slf.{bid}_part]"))

    def test_siegwurm_falls_out_of_the_sky_in_one_piece(self):
        boss = self.spawn("siegwurm", 8); S.cmd(f"execute as {boss} at @s run tp @s ~ ~14 ~"); S.wait_ticks(4)
        def high(): return {round(float(re.search(r"data: ([-\d.]+)d", S.cmd(f"data get entity @e[tag=slf.siegwurm_part,tag=slf.bone_{b},limit=1] Pos[1]")).group(1)), 1) for b in ("body", "head", "wing", "tip")}
        up = high(); self.assertEqual(len(up), 1); S.cmd(f"damage {boss} 100000 minecraft:player_attack by {S.player}"); S.wait_ticks(50); down = high()
        self.assertEqual(len(down), 1, "its parts came apart"); self.assertLess(down.pop(), up.pop() - 10)

    def test_siegwurm_and_ctarnidd_move_with_their_attacks(self):
        main = "@e[tag=slf.main_{},limit=1]"
        boss = self.spawn("siegwurm", 14); S.cmd(f"effect give {S.player} resistance 30 4 true"); S.cmd("tag @e[tag=slf.boss_siegwurm] add slf.test")
        S.as_player('execute positioned ~ ~3 ~12 run summon minecraft:fireball ~ ~ ~ {Tags:["other"]}'); S.wait_ticks(4)
        self.assertNotEqual(S.score("slf.pose", main.format("siegwurm")), 2, "somebody else's fireball")
        S.cmd("kill @e[type=minecraft:fireball]"); S.cmd(f"data merge entity {boss} {{NoAI:0b}}")
        self.assertTrue(self.wait_for(lambda: S.score("slf.pose", main.format("siegwurm")) == 2 and S.score("slf.frame", main.format("siegwurm")) >= 18, 12), "he never breathes fire")
        S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[type=minecraft:fireball]"); S.cmd("kill @e[tag=slf.siegwurm_part]")
        boss = self.spawn("ctarnidd", 9); S.cmd(f"effect give {S.player} resistance 30 4 true"); S.cmd(f"data merge entity {boss} {{NoAI:0b}}")
        for _ in range(3):                              # when to cast is up to the guardian, which may swim off first: back in front of the player
            S.cmd(f"execute at {S.player} run tp {boss} ~ ~ ~9 180 0"); cast = self.wait_for(lambda: S.score("slf.pose", main.format("ctarnidd")) == 2, 10)
            if cast: break
        self.assertTrue(cast, "it never casts its beam")

    def test_lycagons_howl(self):
        boss = self.spawn("lycagon", 5); self.dodge(lambda: self.do(boss, "lycagon/howl"), "lycagon_howl_warn", 31, "~ ~ ~-4", resist=0)

    def test_lycagons_howl_holds_you(self):
        boss = self.spawn("lycagon", 5); self.do(boss, "lycagon/howl"); self.assertTrue(self.wait_for(lambda: "slowness" in S.effects(), 4), "free to walk after the howl")

    def test_lycagon_hunts_as_a_shadow(self):
        boss = self.spawn("lycagon", 10); S.cmd(f"effect give {S.player} resistance 60 3 true"); before = self.life(); self.do(boss, "lycagon/sink"); S.wait_ticks(5)
        self.assertIn("1b", S.cmd(f"data get entity {boss} Invulnerable"))                      # can't be hurt as a shadow
        self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.fx_lycagon_pounce_warn]"), 4), "no ring")
        self.assertIn("passed", S.cmd(f"execute at {S.player} if entity @e[tag=slf.boss_lycagon,distance=..3]"), "it did not come after its target")
        S.wait_ticks(26); self.assertIn("0b", S.cmd(f"data get entity {boss} Invulnerable")); self.assertLess(self.life(), before, "not hit in the ring")

    def test_lycagons_leap_can_be_dodged(self):
        boss = self.spawn("lycagon", 8); self.do(boss, "lycagon/sink")
        self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.fx_lycagon_pounce_warn]"), 4)); before = self.life()
        S.as_player("tp @s ~ ~ ~-5"); S.wait_ticks(21); self.assertGreaterEqual(self.life(), before, "hit outside the ring")

    def test_lycagons_shadow_splits(self):
        boss = self.spawn("lycagon", 8); S.cmd(f"effect give {S.player} resistance 60 4 true"); S.cmd(f"data merge entity {boss} {{Health:150f}}")
        self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.boss_lycagon,tag=slf.phase2]"), 4), "no second phase")
        self.do(boss, "lycagon/sink"); self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.strike,tag=slf.claws]"), 4), "only one shadow")
        self.assertTrue(self.wait_for(lambda: "failed" in S.cmd("execute if entity @e[tag=slf.strike]"), 4), "marks stay behind")

    def test_wind_slash(self):
        boss = self.spawn("wethermon", 8); self.dodge(lambda: self.do(boss, "wethermon/slash"), "wethermon_slash_warn", 22, "~3 ~ ~")

    def test_nimbus_fist_is_safe_behind_him(self):
        boss = self.spawn("wethermon", 4); self.dodge(lambda: self.do(boss, "wethermon/fist"), "wethermon_fist_warn", 30, "~ ~ ~7")

    def test_thunderclap_strikes_where_you_stood(self):
        boss = self.spawn("wethermon", 12); main = "@e[tag=slf.main_wethermon,limit=1]"
        self.dodge(lambda: S.as_player('function slf:mob/boss/strike/place {kind:"bolt",by:"wethermon",x:0,z:0}'), "wethermon_bolt_warn", 20, "~4 ~ ~")
        self.do(boss, "wethermon/thunder"); S.wait_ticks(18); self.assertEqual(S.score("slf.pose", main), 4)
        self.assertIn("passed", S.cmd(f"execute at {S.player} if entity @e[tag=slf.strike,distance=..2]"), "no ring under the player")
        S.wait_ticks(70); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.strike]")); self.assertNotEqual(S.score("slf.pose", main), 4)
        self.assertNotIn("1b", S.cmd(f"data get entity {boss} NoAI"))                              # he moves again

    def test_wethermon_wakes_at_low_health(self):
        boss = self.spawn("wethermon", 5); S.cmd(f"effect give {S.player} resistance 60 3 true"); before = self.life(); S.cmd(f"data merge entity {boss} {{Health:140f}}")
        self.assertTrue(self.wait_for(lambda: S.score("slf.pose", "@e[tag=slf.main_wethermon,limit=1]") == 6, 4), "he never wakes")
        S.wait_ticks(40); self.assertLess(self.life(), before, "no shock wave")
        S.cmd(f"scoreboard players set {boss} slf.timer 1")
        self.assertTrue(self.wait_for(lambda: S.score("slf.pose", "@e[tag=slf.main_wethermon,limit=1]") in (3, 4, 5), 5), "no technique after waking")
        self.assertEqual(S.score("slf.timer", boss), 1, "no faster than before")


class Goblins(Base):
    """Goblin and Redcap Goblin (design doc V9): small zombie bodies with 3D goblin heads, where and when they appear,
    level-based stats and EXP, the forest EXP falloff at level 12, Redcaps calling for help and leaving at dawn."""
    KINDS = {"goblin": ("Goblin", 3, 10, 4, 2), "red_hat_goblin": ("Redcap Goblin", 14, 22, 2, 3)}  # name, min/max level, health a level (on 10), levels for one more attack (on 1)

    def test_stats_look_and_level(self):
        for gid, (name, lo, hi, hp, atk) in self.KINDS.items():
            with self.subTest(gid):
                S.cmd("kill @e[tag=slf.mob]"); S.as_player(f"function slf:test/mob/{gid}"); S.wait_ticks(3)
                sel = f"@e[tag=slf.{gid},limit=1]"
                m = re.search(rf'"{name} Lv\.(\d+)"', S.cmd(f"data get entity {sel} CustomName")); self.assertTrue(m, gid)
                lv = int(m.group(1)); self.assertTrue(lo <= lv <= hi, lv)
                self.assertIn(f"is {10 + hp * lv}.0", S.cmd(f"attribute {sel} minecraft:max_health base get"))
                self.assertIn(f"is {1 + lv // atk}.0", S.cmd(f"attribute {sel} minecraft:attack_damage base get"))
                self.assertIn("is 0.6", S.cmd(f"attribute {sel} minecraft:scale base get"))
                self.assertIn(f'"slf:{gid}_body"', S.cmd(f"execute as {sel} on passengers if entity @s[tag=slf.mob_body] run data get entity @s item"))   # the 3D body
                self.assertIn(f"slf:{gid}_drops", S.cmd(f"data get entity {sel} DeathLootTable"))

    def test_kill_gives_level_exp_not_zombie_exp(self):
        self.grant("swordsman"); self.set("slf.exp", 0); S.cmd("scoreboard players set #spawn_lv slf.mob_level 15")
        S.as_player("function slf:test/mob/red_hat_goblin"); S.wait_ticks(3); S.cmd(f"gamemode survival {S.player}")
        out = S.as_player("damage @e[tag=slf.red_hat_goblin,limit=1] 1000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(6)
        self.assertEqual(S.score("slf.exp"), 17)   # level 15 + every kill's 2; not also a common (zombie) kill

    def test_goblins_do_not_burn_by_day(self):
        S.platform(); S.cmd("time set 6000"); S.as_player("function slf:test/mob/goblin"); S.wait_cycle(); S.wait_cycle()
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.goblin]"))
        self.assertIn("Fire: 0s", S.cmd("data get entity @e[tag=slf.goblin,limit=1]").replace("Fire: -1s", "Fire: 0s"))

    def test_forest_zombies_become_goblins_and_others_do_not(self):
        S.platform(); S.cmd("time set 18000")
        S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:forest")
        for i in range(20): S.as_player(f'summon minecraft:zombie ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"],IsBaby:0b}}')
        S.as_player('summon minecraft:zombie ~ ~ ~-3 {Tags:["slf.test","named"],CustomName:"Bob",IsBaby:0b}')
        S.wait_cycle(); S.wait_ticks(5)
        goblins = S.cmd("execute if entity @e[tag=slf.test,tag=slf.goblin]"); red = S.cmd("execute if entity @e[tag=slf.test,tag=slf.red_hat_goblin]")
        self.assertIn("passed", goblins)   # 20 zombies at 40% each: none at all is ~0.004%
        self.assertIn("failed", red, "Redcaps appeared in a forest")
        self.assertIn("passed", S.cmd("execute if entity @e[type=minecraft:zombie,tag=slf.test,tag=!slf.mob]"))
        self.assertIn("failed", S.cmd("execute if entity @e[type=minecraft:zombie,tag=slf.test,tag=!slf.seen]"))
        self.assertIn("failed", S.cmd("execute if entity @e[tag=named,tag=slf.mob]"))
        S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.mob]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:desert")
        for i in range(10): S.as_player(f'summon minecraft:zombie ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"],IsBaby:0b}}')
        S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.mob]"), "zombies outside forests became goblins")
        S.cmd("time set 1000")

    def summon_zombies(self, n):
        for i in range(n): S.as_player(f'summon minecraft:zombie ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"],IsBaby:0b}}')

    def test_redcaps_only_in_swamps_at_night(self):
        S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 slf:diremarsh")
        S.cmd("time set 6000"); self.summon_zombies(15); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.mob]"), "swamp zombies converted by day")
        S.cmd("kill @e[tag=slf.test]"); S.cmd("time set 18000"); self.summon_zombies(15); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.red_hat_goblin]"))   # 15 at 50%: none is 0.003%
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.goblin]"), "forest goblins in a swamp")
        S.cmd("kill @e[tag=slf.test]"); S.cmd("time set 1000")

    def test_redcap_calls_for_help_once(self):
        S.platform(); S.cmd("time set 18000"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 20")
        S.as_player("function slf:test/mob/red_hat_goblin"); S.wait_ticks(3); S.cmd(f"gamemode survival {S.player}")
        S.as_player("damage @e[tag=slf.red_hat_goblin,limit=1,sort=nearest] 1 minecraft:player_attack by @s"); S.wait_ticks(4)
        count = int(re.search(r"Count: (\d+)", S.cmd("execute if entity @e[tag=slf.red_hat_goblin]")).group(1))
        self.assertEqual(count, 3)   # the one that was hit, plus the two it called
        S.cmd("execute as @e[tag=slf.red_hat_goblin] run data merge entity @s {HurtTime:0s}")
        S.as_player("damage @e[tag=slf.red_hat_goblin,tag=slf.called,limit=1] 1 minecraft:player_attack by @s"); S.wait_ticks(4)
        self.assertIn("Count: 3", S.cmd("execute if entity @e[tag=slf.red_hat_goblin]"))   # a Redcap only calls once
        S.cmd(f"gamemode creative {S.player}"); S.cmd("time set 1000")

    def test_redcaps_leave_at_dawn_without_loot(self):
        S.platform(); S.cmd("time set 18000"); S.as_player("function slf:test/mob/red_hat_goblin"); S.wait_cycle()
        S.cmd("kill @e[type=minecraft:item]"); S.cmd("time set 1000"); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.red_hat_goblin]"), "Redcap stayed after dawn")
        self.assertIn("failed", S.cmd("execute if entity @e[type=minecraft:item]"), "Redcap dropped loot when it left")   # items were cleared just before dawn

    def test_forest_exp_falls_off_at_level_12(self):
        self.grant("swordsman")
        for level, expected in ((5, 8 + 2), (12, 8 // 4 + 2)):
            with self.subTest(level=level):
                self.set("slf.level", level); self.set("slf.exp", 0); S.cmd("scoreboard players set #spawn_lv slf.mob_level 8")
                S.as_player("function slf:test/mob/goblin"); S.wait_ticks(3); S.cmd(f"gamemode survival {S.player}")
                S.as_player("damage @e[tag=slf.goblin,limit=1,sort=nearest] 1000 minecraft:player_attack by @s"); S.wait_ticks(6)
                self.assertEqual(S.score("slf.exp"), expected)
        S.cmd(f"gamemode creative {S.player}")

class OrcsAndFrogs(Base):
    """Orc (leads goblins) and Mud Frog (passive, mud-coated, hits back) from design document V9."""

    def health(self, sel):
        return float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {sel} Health")).group(1))

    def test_orc_arrives_with_two_goblins(self):
        S.platform(); S.cmd("scoreboard players set #spawn_lv slf.mob_level 12"); S.as_player("function slf:test/mob/orc"); S.wait_ticks(3)
        orc = "@e[tag=slf.orc,limit=1]"
        self.assertIn("Orc Lv.12", S.cmd(f"data get entity {orc} CustomName"))
        self.assertIn("is 56.0", S.cmd(f"attribute {orc} minecraft:max_health base get"))     # 20 + 3 a level
        self.assertIn("is 7.0", S.cmd(f"attribute {orc} minecraft:attack_damage base get"))    # 3 + level/3
        self.assertIn("is 1.25", S.cmd(f"attribute {orc} minecraft:scale base get"))
        self.assertIn('"slf:orc_body"', S.cmd(f"execute as {orc} on passengers if entity @s[tag=slf.mob_body] run data get entity @s item"))
        self.assertIn("Count: 2", S.cmd("execute at @e[tag=slf.orc,limit=1] if entity @e[tag=slf.goblin,distance=..6]"))   # its scouting party

    def test_mud_frog_shrugs_off_swords_and_hits_back(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.cmd(f"effect clear {S.player} slowness")
        S.cmd("scoreboard players set #spawn_lv slf.mob_level 16"); S.as_player("execute positioned ^ ^ ^2 run function slf:mob/mud_frog/spawn"); S.wait_ticks(3)
        frog = "@e[tag=slf.mud_frog,limit=1]"
        self.assertIn("is 58.0", S.cmd(f"attribute {frog} minecraft:max_health base get"))   # 10 + 3 a level
        self.assertIn("is 1.6", S.cmd(f"attribute {frog} minecraft:scale base get"))
        S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:iron_sword"); S.wait_ticks(2)
        S.as_player(f"damage {frog} 6 minecraft:player_attack by @s"); S.wait_ticks(4)
        self.assertAlmostEqual(self.health(frog), 58 - 6 + 4, delta=0.01)                     # the mud soaks up most of a sword hit
        self.assertIn("slowness", S.effects())                                                # and it splashed the player
        self.assertLess(float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health")).group(1)), 20)
        S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:mace"); S.cmd(f"data merge entity {frog} {{HurtTime:0s}}"); S.wait_ticks(12)
        before = self.health(frog); S.as_player(f"damage {frog} 6 minecraft:player_attack by @s"); S.wait_ticks(4)
        self.assertAlmostEqual(self.health(frog), before - 6, delta=0.01)                    # blunt weapons do full damage
        S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10")

    def test_swamp_frogs_become_mud_frogs(self):
        S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:swamp")
        for i in range(4): S.as_player(f'summon minecraft:frog ~{i - 2} ~ ~3 {{Tags:["slf.test"]}}')
        S.as_player('summon minecraft:frog ~ ~ ~-3 {Tags:["slf.test","named"],CustomName:"Kermit"}')
        S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("Count: 4", S.cmd("execute if entity @e[tag=slf.test,tag=slf.mud_frog]"))
        self.assertIn("failed", S.cmd("execute if entity @e[tag=named,tag=slf.mud_frog]"))
        S.cmd("kill @e[tag=slf.test]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")
        for i in range(4): S.as_player(f'summon minecraft:frog ~{i - 2} ~ ~3 {{Tags:["slf.test"]}}')
        S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.test,tag=slf.mud_frog]"), "frogs outside swamps became Mud Frogs")

class GroundSheep(Base):
    """The horned ram of the Diremarsh's high ground: it charges, and is open to attack when it stops."""
    RAM = "@e[tag=slf.ground_sheep,limit=1]"

    def life(self, who): return float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {who} Health")).group(1))
    def has(self, sel): return "passed" in S.cmd(f"execute if entity @e[{sel}]")

    def tearDown(self):
        S.cmd("kill @e[tag=slf.mob]"); S.cmd(f"effect clear {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.cmd(f"gamemode creative {S.player}")

    def spawn(self, away=8):
        S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 16")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/ground_sheep/spawn"); S.wait_ticks(2)

    def test_stats_and_body(self):
        S.cmd(f"gamemode creative {S.player}"); self.spawn()
        self.assertIn("Ground Sheep Lv.16", S.cmd(f"data get entity {self.RAM} CustomName"))
        for stat, n in (("max_health", 84.0), ("attack_damage", 8.0), ("armor", 10.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.RAM} minecraft:{stat} base get"))
        self.assertIn("Count: 7", S.cmd('execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part]'))
        self.assertIn("slf:ground_sheep_drops", S.cmd(f"data get entity {self.RAM} DeathLootTable"))

    def test_charges_and_is_open_when_it_stops(self):
        """Whoever steps aside after the scream isn't hit; whoever stays is hit harder than by its horns alone, and thrown."""
        for leave in (True, False):
            with self.subTest(leave=leave):
                S.cmd(f"effect clear {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); self.spawn(); S.cmd(f"gamemode survival {S.player}")
                self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gs_paw"), 8), "no warning"); before = self.life(S.player)
                self.assertTrue(self.wait_for(lambda: S.score("slf.sheep", self.RAM) >= 15, 4))
                if leave: S.as_player("tp @s ~4 ~ ~")
                self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gs_skid"), 4), "it never stops"); hurt = before - self.life(S.player)
                if leave: self.assertEqual(hurt, 0)
                else: self.assertGreaterEqual(hurt, 10)                 # 7 + 4 (a little may have healed)
                self.assertIn("is 0.0", S.cmd(f"attribute {self.RAM} minecraft:armor base get"))
                S.cmd(f"gamemode creative {S.player}"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.gs_skid"), 5))
                self.assertIn("is 10.0", S.cmd(f"attribute {self.RAM} minecraft:armor base get")); self.assertNotIn("1b", S.cmd(f"data get entity {self.RAM} NoAI"))
                self.assertFalse(self.has("tag=slf.gs_struck") or self.has("tag=slf.gs_thrown") or "passed" in S.cmd(f"execute if entity {S.player}[tag=slf.gs_struck]"))

    def test_a_wall_ends_the_charge(self):
        self.spawn(); S.as_player("fill ~-4 ~ ~4 ~4 ~3 ~4 minecraft:stone"); S.cmd(f"gamemode survival {S.player}")
        S.cmd(f"data merge entity {self.RAM} {{NoAI:1b}}"); S.cmd(f"execute as {self.RAM} at @s facing entity {S.player} feet run rotate @s ~ 0")
        S.cmd(f"tag {self.RAM} add slf.gs_charge"); S.cmd(f"scoreboard players set {self.RAM} slf.sheep 20")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gs_skid"), 3)); self.assertIn("passed", S.as_player("execute positioned ~ ~ ~4 if entity @e[tag=slf.ground_sheep,distance=..4.5]"), "it went through the wall")
        S.as_player("fill ~-4 ~ ~4 ~4 ~3 ~4 minecraft:air")

    def test_where_they_come_from(self):
        """In the marsh hoglins on dry ground become Ground Sheep and those in the mud go; one wild sheep in three does. Elsewhere nothing changes."""
        S.cmd(f"gamemode creative {S.player}"); S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:swamp"); S.as_player("setblock ~3 ~-1 ~3 minecraft:mud")
        S.as_player('summon minecraft:hoglin ~-3 ~ ~3 {NoAI:1b,Tags:["slf.test","dry"]}'); S.as_player('summon minecraft:hoglin ~3 ~ ~3 {NoAI:1b,Tags:["slf.test","mud"]}')
        for _ in range(24): S.as_player('summon minecraft:sheep ~ ~ ~-3 {NoAI:1b,Tags:["slf.test"]}')
        S.as_player('summon minecraft:sheep ~ ~ ~-4 {NoAI:1b,Tags:["slf.test","named"],CustomName:"Dolly"}'); S.wait_cycle(); S.wait_ticks(25)
        self.assertTrue(self.has("tag=dry,tag=slf.ground_sheep")); self.assertFalse(self.has("tag=mud"), "it stands in the mud"); self.assertTrue(self.has("tag=named,type=minecraft:sheep"))
        left = int(re.search(r"Count: (\d+)", S.cmd("execute if entity @e[type=minecraft:sheep,tag=slf.test]"))[1]); rams = int(re.search(r"Count: (\d+)", S.cmd("execute if entity @e[tag=slf.ground_sheep]"))[1])
        self.assertEqual(left + rams, 26); self.assertGreater(rams, 1); self.assertGreater(left, 1)
        S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.mob]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains"); S.wait_ticks(24)
        for _ in range(12): S.as_player('summon minecraft:sheep ~ ~ ~-3 {NoAI:1b,Tags:["slf.test"]}')
        S.wait_cycle(); S.wait_ticks(5); self.assertFalse(self.has("tag=slf.ground_sheep")); S.cmd("kill @e[tag=slf.test]"); S.as_player("setblock ~3 ~-1 ~3 minecraft:stone"); S.cmd("kill @e[type=minecraft:item]")

class QuadBeetle(Base):
    """The giant beetle of the Prismatic Forest Grotto: its shell has to break first, by blows or by a wall it flies into."""
    BUG = "@e[tag=slf.quad_beetle,limit=1]"
    life, has = GroundSheep.life, GroundSheep.has

    def tearDown(self): GroundSheep.tearDown(self)

    def spawn(self, away=9):
        S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 28")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/quad_beetle/spawn"); S.wait_ticks(2)

    def armour(self): return float(re.search(r"is ([\d.]+)", S.cmd(f"attribute {self.BUG} minecraft:armor base get"))[1])
    def parts(self): return int(re.search(r"Count: (\d+)", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]"))[1])

    def fly(self):
        """Sends it straight at the player, as if it had just finished its warning."""
        S.cmd(f"data merge entity {self.BUG} {{NoAI:1b}}"); S.cmd(f"execute as {self.BUG} at @s facing entity {S.player} feet run rotate @s ~ 0")
        S.cmd(f"tag {self.BUG} add slf.qb_drill"); S.cmd(f"scoreboard players set {self.BUG} slf.beetle 24")

    def test_stats_and_body(self):
        S.cmd(f"gamemode creative {S.player}"); self.spawn(); self.assertIn("Quad Beetle Lv.28", S.cmd(f"data get entity {self.BUG} CustomName"))
        for stat, n in (("max_health", 78.0), ("attack_damage", 11.0), ("armor", 20.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.BUG} minecraft:{stat} base get"))
        self.assertEqual(self.parts(), 8); self.assertIn("slf:quad_beetle_drops", S.cmd(f"data get entity {self.BUG} DeathLootTable"))

    def test_the_shell_breaks_at_the_eighth_blow(self):
        S.cmd(f"gamemode creative {S.player}"); self.spawn(); S.cmd(f"scoreboard players set {self.BUG} slf.beetle -32000"); S.cmd(f"data merge entity {self.BUG} {{NoAI:1b}}"); lost = []
        for n in range(1, 10):
            before = self.life(self.BUG); S.cmd(f"damage {self.BUG} 6 minecraft:player_attack by {S.player}"); S.wait_ticks(12)
            self.assertEqual(S.score("slf.shell", self.BUG), max(0, 8 - n)); self.assertEqual(self.armour(), 20 if n < 8 else 0); lost.append(before - self.life(self.BUG))
        self.assertLess(max(lost[:8]), 2); self.assertAlmostEqual(lost[8], 6, 1); self.assertEqual(self.parts(), 6)

    def test_the_drill(self):
        """It warns first; who stays in its way is hit hard, once, and so is a monster. Without a wall it lands unhurt."""
        self.spawn(); S.cmd(f"gamemode survival {S.player}"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.qb_lift"), 8), "no warning"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24)
        self.spawn(6); S.cmd(f"effect give {S.player} instant_health 1 10"); S.wait_ticks(2); S.as_player('summon minecraft:zombie ~ ~ ~3.5 {NoAI:1b,Silent:1b,Tags:["slf.test","slf.seen"],equipment:{head:{id:"minecraft:stone_button",count:1}}}')
        before = self.life(S.player); self.fly(); self.assertTrue(self.wait_for(lambda: self.life(S.player) < before, 3)); hurt = before - self.life(S.player); self.assertGreaterEqual(hurt, 15)                        # 11 + 5 (a little may have healed)
        S.cmd(f"gamemode creative {S.player}"); self.assertFalse(self.has("tag=slf.test") and self.life("@e[tag=slf.test,limit=1]") > 10, "the zombie is unhurt")
        self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.qb_drill"), 4)); self.assertEqual((S.score("slf.shell", self.BUG), self.armour()), (8, 20)); self.assertNotIn("1b", S.cmd(f"data get entity {self.BUG} NoAI"))
        self.assertFalse(self.has("tag=slf.qb_struck") or "passed" in S.cmd(f"execute if entity {S.player}[tag=slf.qb_struck]")); S.cmd("kill @e[tag=slf.test]")

    def test_a_wall_cracks_it(self):
        """Two walls and the shell is gone; it lies stunned without its armour in between."""
        S.cmd(f"gamemode creative {S.player}"); self.spawn(); S.as_player("fill ~-5 ~ ~3 ~5 ~5 ~3 minecraft:stone")
        for left in (4, 0):
            self.fly(); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.qb_stun"), 4)); self.assertEqual((S.score("slf.shell", self.BUG), self.armour()), (left, 0))
            self.assertIn("passed", S.as_player("execute positioned ~ ~ ~8 if entity @e[tag=slf.quad_beetle,distance=..5]"), "it went through the wall")
            self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.qb_stun"), 6)); self.assertEqual(self.armour(), 20 if left else 0); S.cmd(f"execute as {self.BUG} at @s run tp @s ~ ~ ~2"); S.wait_ticks(2)
        self.assertEqual(self.parts(), 6); S.as_player("fill ~-5 ~ ~3 ~5 ~5 ~3 minecraft:air")

    def test_where_they_come_from(self):
        """Lush caves: some zombies are replaced where a beetle fits, none where it doesn't; so are the Grotto's hoglins, one at a time."""
        S.cmd("scoreboard players set #grotto slf.tmp 1"); self.addCleanup(S.cmd, "scoreboard players reset #grotto slf.tmp")                 # beetles, not bees
        S.cmd(f"gamemode creative {S.player}"); S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:lush_caves"); zombie = '{Silent:1b,PersistenceRequired:1b,Tags:["slf.test"],equipment:{head:{id:"minecraft:stone_button",count:1}}}'
        S.as_player("fill ~-7 ~2 ~-7 ~7 ~2 ~7 minecraft:stone")                                                                # a ceiling two blocks up
        for _ in range(24): S.as_player(f"summon minecraft:zombie ~ ~ ~4 {zombie}")
        S.wait_cycle(); S.wait_ticks(25); self.assertFalse(self.has("tag=slf.quad_beetle"), "no room for it here"); S.cmd("kill @e[tag=slf.test]"); S.as_player("fill ~-7 ~2 ~-7 ~7 ~2 ~7 minecraft:air"); S.wait_ticks(24)
        for _ in range(40): S.as_player(f"summon minecraft:zombie ~ ~ ~4 {zombie}")
        self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.test,tag=!slf.seen"), 4)); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.quad_beetle]")); S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24)
        for x in (-4, 4): S.as_player(f'summon minecraft:hoglin ~{x} ~ ~4 {{NoAI:1b,Tags:["slf.test"]}}')
        self.assertTrue(self.wait_for(lambda: "Count: 1" in S.cmd("execute if entity @e[type=minecraft:hoglin]"), 5)); self.assertTrue(self.has("tag=slf.quad_beetle"))
        S.cmd("kill @e[tag=slf.test]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains"); S.cmd("kill @e[type=minecraft:item]")

class EmpireBees(Base):
    """Workers are peaceful, Hunters are not, and a Queen makes them fight as one until she dies."""
    QUEEN, HUNTER, WORKER = (f"@e[tag=slf.empire_bee_{k},limit=1]" for k in ("queen", "hunter", "worker")); life, has = GroundSheep.life, GroundSheep.has

    def tearDown(self): GroundSheep.tearDown(self)

    def count(self, sel): return int((re.search(r"Count: (\d+)", S.cmd(f"execute if entity @e[{sel}]")) or [0, 0])[1])

    def spawn(self, *kinds, lv=None, away=5):
        for k in kinds:
            if lv: S.cmd(f"scoreboard players set #spawn_lv slf.mob_level {lv}")
            S.as_player(f"execute positioned ~ ~1 ~{away} run function slf:mob/empire_bee_{k}/spawn")
        S.wait_ticks(2)

    def clear(self): S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd(f"effect give {S.player} instant_health 1 10")

    def test_stats_and_bodies(self):
        self.clear()
        for k, name, lv, hp, atk, parts in (("worker", "Worker", 20, 20, 5, 3), ("hunter", "Hunter", 24, 26, 6, 3), ("queen", "Queen", 35, 130, 12, 6)):
            self.spawn(k, lv=lv); bee = f"@e[tag=slf.empire_bee_{k},limit=1]"; self.assertIn(f"Empire Bee {name} Lv.{lv}", S.cmd(f"data get entity {bee} CustomName"))
            self.assertIn(f"is {float(hp)}", S.cmd(f"attribute {bee} minecraft:max_health base get")); self.assertIn(f"is {float(atk)}", S.cmd(f"attribute {bee} minecraft:attack_damage base get"))
            self.assertEqual(self.life(bee), hp); self.assertIn(f"slf:empire_bee_{k}_drops", S.cmd(f"data get entity {bee} DeathLootTable")); self.assertEqual(self.count("type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part"), parts)
            S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24)

    def test_a_hunter_stings_again_and_again_without_venom(self):
        self.clear(); self.spawn("hunter"); S.cmd(f"gamemode survival {S.player}"); stings, venom, before = 0, 0, self.life(S.player)
        for _ in range(60):
            S.wait_ticks(4); now = self.life(S.player); stings += now < before - 2; venom += "poison" in S.cmd(f"data get entity {S.player} active_effects") and (S.wait_ticks(2) or "poison" in S.cmd(f"data get entity {S.player} active_effects"))   # (the pack takes it away a tick later)
            if now < 12: S.cmd(f"effect give {S.player} instant_health 1 10")
            before = self.life(S.player)
            if stings >= 2: break
        self.assertGreaterEqual(stings, 2, "a real bee stings only once"); self.assertEqual(venom, 0); self.assertTrue(self.has("tag=slf.empire_bee_hunter")); self.assertIn("0b", S.cmd(f"data get entity {self.HUNTER} HasStung"))

    def test_a_worker_only_fights_back(self):
        self.clear(); self.spawn("worker", away=3); S.cmd(f"gamemode survival {S.player}"); S.wait_ticks(60); self.assertEqual(self.life(S.player), 20); self.assertIn("-1L", S.cmd(f"data get entity {self.WORKER} anger_end_time"))
        S.cmd(f"damage {self.WORKER} 1 minecraft:player_attack by {S.player}"); S.wait_ticks(3); self.assertNotIn("-1L", S.cmd(f"data get entity {self.WORKER} anger_end_time"))

    def test_the_queens_command(self):
        """She calls two Hunters and the whole swarm hunts; when she dies it falls apart, and no one hunts any more."""
        self.clear(); self.spawn("queen", "worker", away=7); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 60 4 true")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.eb_call"), 6)); self.assertTrue(self.wait_for(lambda: self.count("tag=slf.eb_swarm") == 3, 4)); self.assertEqual(self.count("tag=slf.empire_bee"), 4)
        self.assertEqual(S.score("slf.brood", self.QUEEN), 2); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.eb_call"), 4)); self.assertLess(S.score("slf.call", self.QUEEN), -150)
        self.assertTrue(self.wait_for(lambda: "-1L" not in S.cmd(f"data get entity {self.WORKER} anger_end_time"), 3), "the Worker doesn't obey")
        S.cmd(f"gamemode creative {S.player}"); S.cmd(f"kill {self.QUEEN}"); self.assertTrue(self.wait_for(lambda: self.count("tag=slf.eb_lost") == 3, 4)); self.assertFalse(self.has("tag=slf.eb_swarm"))
        S.cmd(f"gamemode survival {S.player}"); S.wait_ticks(40)
        for kind in ("hunter", "worker"): self.assertIn("-1L", S.cmd(f"data get entity @e[tag=slf.empire_bee_{kind},limit=1] anger_end_time"))

    def test_she_calls_only_three_times_for_hunters(self):
        self.clear(); self.spawn("queen"); made = []
        for _ in range(5): S.cmd(f"execute as {self.QUEEN} at @s run function slf:mob/empire_bee_queen/shriek"); S.wait_ticks(2); made.append(self.count("tag=slf.empire_bee_hunter")); S.cmd("kill @e[tag=slf.empire_bee_hunter]")
        self.assertEqual(made, [2, 2, 2, 0, 0])

    def test_where_they_come_from(self):
        """In the Grotto a swarm comes instead of a cave monster, now and then with its Queen; one swarm at a time. With no one near they go."""
        self.clear(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:lush_caves"); S.cmd("scoreboard players set #grotto slf.tmp 2"); S.cmd("scoreboard players set #queen slf.bee 1")
        for n in ("#grotto slf.tmp", "#queen slf.bee"): self.addCleanup(S.cmd, f"scoreboard players reset {n}")
        for _ in range(3): S.as_player('summon minecraft:hoglin ~ ~ ~4 {NoAI:1b,Tags:["slf.test"]}')
        self.assertTrue(self.wait_for(lambda: self.count("type=minecraft:hoglin") == 0, 6)); self.assertEqual([self.count(f"tag=slf.empire_bee_{k}") for k in ("queen", "worker", "hunter")], [1, 1, 3])
        self.assertFalse(self.has("tag=slf.quad_beetle")); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains"); S.cmd("tag @e[tag=slf.empire_bee] add slf.stay")
        S.as_player("execute positioned ~ ~ ~90 run forceload add ~ ~"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.as_player("execute positioned ~ ~ ~90 run function slf:mob/empire_bee_worker/spawn")
        self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.empire_bee_worker"), 5), "it stays for ever"); S.as_player("execute positioned ~ ~ ~90 run forceload remove ~ ~")

class GeneralDullahan(Base):
    """The headless knight: its charge cuts at the height of a neck, so ducking saves you; after it, its armour doesn't count."""
    HIM = "@e[tag=slf.general_dullahan,limit=1]"; life, has = GroundSheep.life, GroundSheep.has

    def tearDown(self): S.bot.press(); GroundSheep.tearDown(self)

    def spawn(self, away=7):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd(f"effect clear {S.player}"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 44")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/general_dullahan/spawn"); S.cmd(f"tag {self.HIM} remove slf.night_mob"); S.wait_ticks(2)

    def armour(self): return float(re.search(r"is ([\d.]+)", S.cmd(f"attribute {self.HIM} minecraft:armor base get"))[1])

    def ride(self):
        """Sends it straight at the player, as if it had just finished its warning."""
        S.cmd(f"data merge entity {self.HIM} {{NoAI:1b}}"); S.cmd(f"execute as {self.HIM} at @s facing entity {S.player} feet run rotate @s ~ 0"); S.cmd(f"tag {self.HIM} add slf.gd_charge"); S.cmd(f"scoreboard players set {self.HIM} slf.ride 28")

    def test_stats_and_body(self):
        self.spawn(); self.assertIn("General Dullahan Lv.44", S.cmd(f"data get entity {self.HIM} CustomName"))
        for stat, n in (("max_health", 188.0), ("attack_damage", 15.0), ("armor", 14.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.HIM} minecraft:{stat} base get"))
        self.assertIn("Count: 10", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]")); self.assertIn("slf:general_dullahan_drops", S.cmd(f"data get entity {self.HIM} DeathLootTable"))

    def test_it_warns_before_it_charges(self):
        self.spawn(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 30 4 true"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gd_rear"), 8)); self.assertFalse(self.has("tag=slf.gd_charge"))
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gd_charge"), 4))

    def test_who_stands_is_cut_and_who_ducks_is_missed(self):
        for duck in (False, True):
            self.spawn(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} health_boost 30 9 true"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.bot.press(sneak=duck); S.wait_ticks(4); before = self.life(S.player); S.cmd(f"scoreboard players set {S.player} slf.notice 0"); S.cmd(f"tag {S.player} add slf.gd_met"); self.ride()             # (met: by one that died in mid-charge)
            self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gd_skid"), 5)); lost = before - self.life(S.player); S.bot.press(); S.cmd(f"gamemode creative {S.player}")
            if duck: self.assertLess(lost, 1, "the blade hit someone who ducked"); self.assertGreater(S.score("slf.notice"), 0, "nothing says it missed")
            else: self.assertGreaterEqual(lost, 23)                                                               # 15 + 10 (a little may have healed)
            self.assertEqual(self.armour(), 0); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.gd_skid"), 5)); self.assertEqual(self.armour(), 14); self.assertNotIn("1b", S.cmd(f"data get entity {self.HIM} NoAI"))
            self.assertNotIn("passed", S.cmd(f"execute if entity {S.player}[tag=slf.gd_met]"))

    def test_where_it_comes_from(self):
        """Badlands, by night and under the open sky, one at a time; it leaves at dawn."""
        self.spawn(); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:badlands"); S.cmd("scoreboard players set #dullahan slf.tmp 1"); self.addCleanup(S.cmd, "scoreboard players reset #dullahan slf.tmp"); self.addCleanup(S.cmd, "time set 6000")
        S.cmd("time set 6000"); z = '{Silent:1b,PersistenceRequired:1b,Tags:["slf.test"],equipment:{head:{id:"minecraft:stone_button",count:1}}}'; S.as_player(f"summon minecraft:zombie ~ ~ ~4 {z}")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.test,tag=slf.seen"), 5)); self.assertFalse(self.has("tag=slf.general_dullahan"), "by day"); S.cmd("kill @e[tag=slf.test]"); S.cmd("time set 18000"); S.wait_ticks(24)
        for x in (-3, 3): S.as_player(f"summon minecraft:zombie ~{x} ~ ~4 {z}")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.general_dullahan"), 5)); S.wait_ticks(25); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.general_dullahan]")); self.assertIn("Count: 1", S.cmd("execute if entity @e[type=minecraft:zombie,tag=slf.test]"))
        S.cmd("time set 1000"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.general_dullahan"), 5), "it stays by day"); S.cmd("kill @e[tag=slf.test]"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")

class CrystalScorpion(Base):
    """The Crystal Scorpion: hidden until someone comes near, then a charge or its sting, which gets stuck in the ground."""
    IT = "@e[tag=slf.crystal_scorpion,limit=1]"; tearDown, life, has = GroundSheep.tearDown, GroundSheep.life, GroundSheep.has

    def spawn(self, away=7, how="spawn"):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd(f"effect clear {S.player}"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 105")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/crystal_scorpion/{how}"); S.wait_ticks(2)

    def ready_player(self): S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} health_boost 30 19 true"); S.cmd(f"effect give {S.player} instant_health 1 10"); S.wait_ticks(4); return self.life(S.player)

    def armour(self): return float(re.search(r"is ([\d.]+)", S.cmd(f"attribute {self.IT} minecraft:armor base get"))[1])

    def test_stats_and_body(self):
        self.spawn(); self.assertIn("Crystal Scorpion Lv.105", S.cmd(f"data get entity {self.IT} CustomName"))
        for stat, n in (("max_health", 235.0), ("attack_damage", 21.0), ("armor", 18.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.IT} minecraft:{stat} base get"))
        self.assertIn("Count: 7", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]")); self.assertIn("slf:crystal_scorpion_drops", S.cmd(f"data get entity {self.IT} DeathLootTable"))

    def test_hidden_ones_wake_together(self):
        """Without a name and without moving, until someone is within 6 blocks; a blow wakes them too."""
        for blow in (False, True):
            self.spawn(7, "ambush"); S.as_player("execute positioned ~5 ~ ~7 run function slf:mob/crystal_scorpion/ambush"); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 30 4 true"); S.wait_ticks(10)
            self.assertIn("Count: 2", S.cmd("execute if entity @e[tag=slf.cs_sleep]")); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} CustomNameVisible"))
            S.cmd(f"damage {self.IT} 1 minecraft:player_attack by {S.player}" if blow else f"execute at {S.player} run tp {S.player} ~ ~ ~2"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.cs_sleep"), 3), blow)
            self.assertIn("1b", S.cmd(f"data get entity {self.IT} CustomNameVisible")); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.cs_wake"), 3))

    def test_the_charge(self):
        self.spawn(); before = self.ready_player(); S.cmd(f"data merge entity {self.IT} {{NoAI:1b}}"); S.cmd(f"tag {self.IT} add slf.cs_brace"); S.cmd(f"scoreboard players set {self.IT} slf.scorp 1")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.cs_charge"), 4)); self.assertTrue(self.wait_for(lambda: before - self.life(S.player) >= 25, 3)); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.cs_charge"), 4)); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))

    def test_the_sting_hits_who_stays_and_gets_stuck(self):
        for leave in (False, True):
            self.spawn(2.6); before = self.ready_player(); S.cmd(f"data merge entity {self.IT} {{NoAI:1b}}"); S.cmd(f"tag {self.IT} add slf.cs_stab"); S.cmd(f"scoreboard players set {self.IT} slf.scorp 100")
            if leave: self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_scorpion_warn"), 3)); S.as_player("tp @s ~-5 ~ ~")
            self.assertTrue(self.wait_for(lambda: self.armour() == 0, 4)); lost = before - self.life(S.player)
            self.assertLess(lost, 1, "it hit someone who had left") if leave else self.assertGreaterEqual(lost, 30)                # 21 + 12
            self.assertIn("1b", S.cmd(f"data get entity {self.IT} NoAI")); S.cmd(f"gamemode creative {S.player}"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.cs_stab"), 4)); self.assertEqual(self.armour(), 18)

    def test_where_they_come_from(self):
        """On the ice spikes, two or three together and hidden; not where some are already."""
        self.spawn(); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:ice_spikes"); self.addCleanup(S.as_player, "fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")
        S.as_player('summon minecraft:zombie ~-1 ~ ~1 {Silent:1b,NoAI:1b,Tags:["slf.seen","slf.test"]}'); S.cmd("execute as @e[tag=slf.test] at @s run function slf:mob/crystal_scorpion/replace"); S.wait_ticks(4)
        self.assertRegex(S.cmd("execute if entity @e[tag=slf.cs_sleep]"), "Count: [23]"); self.assertFalse(self.has("tag=slf.test,nbt={DeathTime:0s}"))
        S.as_player('summon minecraft:zombie ~-1 ~ ~-5 {Silent:1b,NoAI:1b,Tags:["slf.seen","slf.test2"]}'); S.cmd("execute as @e[tag=slf.test2] at @s run function slf:mob/crystal_scorpion/replace"); self.assertTrue(self.has("tag=slf.test2")); S.cmd("kill @e[tag=slf.test2]")
        S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24)
        for _ in range(40):                                                                                       # one zombie in five makes way
            S.as_player('summon minecraft:zombie ~-1 ~ ~1 {Silent:1b,Tags:["slf.test"],equipment:{head:{id:"minecraft:stone_button",count:1}}}'); S.wait_ticks(12)
            if self.has("tag=slf.cs_sleep"): break
            S.cmd("tp @e[tag=slf.test] ~ -400 ~"); S.cmd("kill @e[tag=slf.test]")
        else: self.fail("no scorpions on the ice spikes")

class GoldenScorpion(Base):
    """The rare night hunter: poison that eats armour, a rest in the moonlight that a blow ends, and a stinger that can be cut off."""
    IT = "@e[tag=slf.golden_scorpion,limit=1]"; tearDown, life, has, ready_player, armour = GroundSheep.tearDown, GroundSheep.life, GroundSheep.has, CrystalScorpion.ready_player, CrystalScorpion.armour

    def spawn(self, away=7):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd(f"effect clear {S.player}"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 115")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/golden_scorpion/spawn"); S.cmd(f"tag {self.IT} remove slf.night_mob"); S.wait_ticks(2)

    def start(self, at, *tags):
        S.cmd(f"data merge entity {self.IT} {{NoAI:1b}}")
        for t in tags: S.cmd(f"tag {self.IT} add {t}")
        S.cmd(f"scoreboard players set {self.IT} slf.scorp {at}")

    def test_stats_and_body(self):
        self.spawn(); self.assertIn("Golden Scorpion Lv.115", S.cmd(f"data get entity {self.IT} CustomName"))
        for stat, n in (("max_health", 430.0), ("attack_damage", 23.0), ("armor", 12.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.IT} minecraft:{stat} base get"))
        self.assertIn("Count: 7", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]"))

    def test_the_poison_hits_who_stays_and_eats_armour(self):
        for tags, leave in ((("slf.gs_spray",), False), (("slf.gs_spray", "slf.gs_wide"), False), (("slf.gs_spray",), True)):
            self.spawn(5 if len(tags) > 1 else 7); before = self.ready_player(); S.cmd(f"item replace entity {S.player} armor.chest with minecraft:leather_chestplate"); self.addCleanup(S.cmd, f"item replace entity {S.player} armor.chest with air"); self.start(200, *tags)
            if leave: self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_acid_shot_warn"), 3)); S.as_player("tp @s ~-6 ~ ~")
            self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_acid_wide" if len(tags) > 1 else "tag=slf.fx_acid_shot"), 4)); S.wait_ticks(2); lost = before - self.life(S.player); worn = S.cmd(f"data get entity {S.player} equipment.chest"); S.cmd(f"gamemode creative {S.player}")
            self.assertLess(lost, 1, "it hit someone who had left") if leave else self.assertGreaterEqual(lost, 15, tags); self.assertEqual("minecraft:damage" in worn, not leave, worn)
            self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.gs_spray"), 4)); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))

    def test_the_stinger_can_be_cut_off(self):
        """Only blows while it is stuck count; then it is gone for good: no part, no poison, and it isn't dropped twice."""
        self.spawn(3.4); S.cmd("kill @e[type=item]"); S.cmd(f"damage {self.IT} 80 minecraft:generic"); self.start(100, "slf.cs_stab"); self.assertTrue(self.wait_for(lambda: self.armour() == 0, 4)); S.cmd(f"damage {self.IT} 40 minecraft:generic"); S.wait_ticks(3)
        self.assertFalse(self.has("tag=slf.gs_broken"), "it broke too early"); S.wait_ticks(8); S.cmd(f"damage {self.IT} 40 minecraft:generic"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gs_broken"), 2)); S.wait_ticks(2)
        self.assertFalse(self.has("tag=slf.bone_sting,predicate=slf:has_vehicle")); self.assertIn("gleaming_crystal_stinger", S.cmd("execute as @e[type=item] run data get entity @s Item")); self.assertEqual(self.armour(), 12); self.assertIn("broken", S.cmd(f"data get entity {self.IT} DeathLootTable"))

    def test_it_heals_in_the_moonlight_until_someone_hits_it(self):
        S.cmd("time set 18000"); self.addCleanup(S.cmd, "time set 1000"); hp = lambda: float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {self.IT} Health"))[1])
        self.spawn(); S.cmd(f"data modify entity {self.IT} Health set value 300f"); S.cmd(f"scoreboard players set {self.IT} slf.scorp 0"); S.wait_ticks(4); self.assertFalse(self.has("tag=slf.gs_bask"), "it is hardly hurt")
        S.cmd(f"data modify entity {self.IT} Health set value 100f"); S.cmd(f"scoreboard players set {self.IT} slf.scorp 0"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gs_bask"), 3)); S.wait_ticks(44); self.assertGreater(hp(), 125)
        S.cmd(f"damage {self.IT} 1 minecraft:generic"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.gs_bask"), 2)); now = hp(); S.cmd(f"scoreboard players set {self.IT} slf.scorp 0"); S.wait_ticks(20); self.assertLessEqual(hp(), now, "it heals again at once")
        S.cmd("time set 6000"); S.cmd(f"scoreboard players set {self.IT} slf.moon 0"); S.cmd(f"scoreboard players set {self.IT} slf.scorp 0"); S.wait_ticks(4); self.assertFalse(self.has("tag=slf.gs_bask"), "there is no moon by day")

    def test_where_it_comes_from(self):
        """On the ice spikes at night under the open sky, one at a time, gone at dawn; what it leaves behind."""
        self.spawn(); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:ice_spikes"); S.cmd("scoreboard players set #golden slf.tmp 1"); S.cmd("time set 18000")
        for c in ("scoreboard players reset #golden slf.tmp", "time set 1000"): self.addCleanup(S.cmd, c)
        self.addCleanup(S.as_player, "fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")
        for n in range(2): S.as_player('summon minecraft:zombie ~-1 ~ ~1 {Silent:1b,IsBaby:0b,Tags:["slf.test"]}'); S.wait_ticks(24); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.golden_scorpion]")); S.cmd("tp @e[tag=slf.test] ~ -400 ~"); S.cmd("kill @e[tag=slf.test]")
        S.wait_ticks(24); S.cmd("time set 1000"); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.golden_scorpion"), 6), "it stays by day")
        S.cmd("kill @e[type=item]"); self.spawn()
        for t in ("golden_scorpion_drops", "golden_scorpion_broken_drops"): self.assertNotRegex(S.as_player(f"loot spawn ~ ~ ~3 kill {self.IT}" if t == "golden_scorpion_drops" else "loot spawn ~ ~ ~3 loot slf:golden_scorpion_stinger"), "(?i)unknown|error|incorrect")

class RavenousSnake(Base):
    """The Rampant Forest area boss: an invisible ravager hitbox with a 3D head and a body chain that follows it."""
    SNAKE = "@e[tag=slf.snake,limit=1]"

    def tearDown(self):
        S.cmd("kill @e[tag=slf.snake]"); S.wait_ticks(2); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect clear {S.player}")

    def test_stats_body_and_one_at_a_time(self):
        S.cmd(f"tag {S.player} remove slf.ume_ravenous_snake"); self.set("slf.sp_points", 0)
        S.platform(); S.as_player("function slf:test/mob/boss_ravenous_snake"); S.wait_ticks(4)
        self.assertIn("Ravenous Snake Lv.15", S.cmd(f"data get entity {self.SNAKE} CustomName"))
        self.assertIn("is 240.0", S.cmd(f"attribute {self.SNAKE} minecraft:max_health base get"))
        self.assertIn("minecraft:invisibility", S.cmd(f"data get entity {self.SNAKE} active_effects"))
        self.assertIn("Count: 21", S.cmd("execute if entity @e[tag=slf.snake_part]"))        # head (6 parts), 7 coils, tail (8)
        S.wait_ticks(65)                                                                       # its intro card shows first
        self.assertIn("shown", S.cmd("bossbar get slf:ravenous_snake visible"))
        self.assertEqual(S.score("slf.sp_points"), 0, "an area boss is not a Unique Monster: no encounter points")
        S.as_player("function slf:mob/boss/ravenous_snake/spawn"); S.wait_ticks(2)
        self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.snake]"))               # an area boss is unique

    def test_body_follows_the_head(self):
        S.platform(); S.as_player("function slf:test/mob/boss_ravenous_snake"); S.wait_ticks(4)
        S.cmd(f"execute as {self.SNAKE} at @s run tp @s ~6 ~ ~"); S.wait_ticks(4)
        self.assertIn("passed", S.cmd(f"execute at {self.SNAKE} if entity @e[tag=slf.seg0,distance=..0.5]"))
        self.assertIn("passed", S.cmd("execute at @e[tag=slf.seg0,limit=1] if entity @e[tag=slf.seg1,distance=1.3..1.7]"))
        self.assertIn("passed", S.cmd("execute at @e[tag=slf.seg7,limit=1] if entity @e[tag=slf.seg8,distance=1.3..1.7]"))

    def test_tail_leaves_poison(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 30 4 true")
        S.as_player("execute positioned ^ ^ ^5 run function slf:mob/boss/ravenous_snake/spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new")
        S.cmd(f"execute as {self.SNAKE} run data merge entity @s {{NoAI:1b}}")
        for _ in range(8):
            S.wait_cycle()
            if "passed" in S.cmd("execute if entity @e[tag=slf.snake_poison]"): break
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.snake_poison]"), "no poison pool after 8 seconds")
        S.cmd(f"tp {S.player} @e[tag=slf.snake_poison,limit=1]"); S.wait_ticks(30)
        self.assertIn("poison", S.effects())

    def test_strikes_at_its_prey_and_opens_its_tail(self):
        HEAD, TAIL = "@e[tag=slf.main_ravenous_snake_head,limit=1]", "@e[tag=slf.main_ravenous_snake_tail,limit=1]"
        S.platform(); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect give {S.player} resistance 30 4 true")
        S.as_player("execute positioned ^ ^ ^4 run function slf:mob/boss/ravenous_snake/spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new"); S.wait_ticks(3)
        now = lambda: (S.score("slf.pose", HEAD), S.score("slf.pose", TAIL))
        self.assertTrue(set(now()) <= {0, 1}, now())                                           # it leaves creative players alone
        S.cmd(f"gamemode survival {S.player}"); seen = set(); warned = False
        for _ in range(150):
            seen |= {now()[0], now()[1] * 10}; warned |= "passed" in S.cmd("execute if entity @e[tag=slf.fx_snake_warn]")
            if {2, 30} <= seen and warned: break
            S.wait_ticks(1)
        self.assertLessEqual({2, 30}, seen); self.assertTrue(warned, "no ring before the poison")
        self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.snake_poison]"), 3))
        S.cmd(f"gamemode creative {S.player}")                                                 # nobody to fight: both calm again
        self.assertTrue(self.wait_for(lambda: set(now()) <= {0, 1}, 6), now())

    def test_its_own_poison_does_not_hurt_it(self):
        S.platform(); S.as_player("function slf:test/mob/boss_ravenous_snake"); S.wait_ticks(3); S.cmd(f"data merge entity {self.SNAKE} {{NoAI:1b}}")
        S.cmd(f"execute at {self.SNAKE} run function slf:mob/boss/ravenous_snake/pool"); S.wait_ticks(60)
        self.assertIn("240.0f", S.cmd(f"data get entity {self.SNAKE} Health"))

    def test_an_old_snake_gets_the_new_body(self):
        S.platform(); S.as_player("function slf:test/mob/boss_ravenous_snake"); S.wait_ticks(3)
        S.cmd("tag @e[tag=slf.snake_part] remove slf.part3"); S.wait_ticks(3)
        self.assertIn("Count: 21", S.cmd("execute if entity @e[tag=slf.snake_part,tag=slf.part3]"))
        self.assertIn("Count: 21", S.cmd("execute if entity @e[tag=slf.snake_part]"))

    def test_kill_reward_drops_and_cleanup(self):
        S.platform(); self.grant("swordsman"); self.set("slf.level", 40); self.set("slf.exp", 0); self.set("slf.boss_gate", 0)
        S.as_player("execute positioned ^ ^ ^3 run function slf:mob/boss/ravenous_snake/spawn"); S.wait_ticks(4); S.cmd(f"gamemode survival {S.player}")
        out = S.as_player(f"damage {self.SNAKE} 100000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(10)
        self.assertEqual(S.score("slf.exp"), 15 + 2 + 300)
        self.assertEqual(S.score("slf.boss_gate"), 0)                                          # not an Altar boss
        self.assertEqual(S.score("slf.pose", "@e[tag=slf.main_ravenous_snake_head,limit=1]"), 7, "it does not roll over")
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:devourers_scale"]'))
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:ravenous_fang"]'))   # always drops
        S.wait_cycle(); self.assertIn("hidden", S.cmd("bossbar get slf:ravenous_snake visible"))
        S.wait_ticks(40); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.snake_part]"), "body parts outlived the snake")

class SnakesLair(Base):
    """With a lair set (slf:mob/boss/ravenous_snake/lair/*) the snake guards the bridge and appears nowhere else."""
    SNAKE = "@e[tag=slf.snake,limit=1]"; AT = (6000, 250, 6000)                                 # a floor of its own, high in the air; the bridge begins 28 blocks west of the middle
    floor = False

    def setUp(self):
        super().setUp(); x, y, z = self.AT; S.cmd(f"tag {S.player} remove slf.bridge_open"); S.cmd(f"tp {S.player} {x} {y} {z} 90 0"); S.cmd(f"forceload add {x - 48} {z - 16} {x + 64} {z + 16}"); S.wait_ticks(60); self.assertIn("filled", S.cmd(f"fill {x - 40} {y - 1} {z - 14} {x + 64} {y - 1} {z + 14} minecraft:stone") + "filled" * self.floor); type(self).floor = True
        S.as_player("function slf:mob/boss/ravenous_snake/lair/set"); S.as_player("execute positioned ~-28 ~ ~ run function slf:mob/boss/ravenous_snake/lair/set_gate")
        S.cmd(f"effect give {S.player} resistance 600 4 true"); self.stand(40); S.cmd(f"gamemode survival {S.player}"); S.wait_ticks(25)

    def tearDown(self):
        S.cmd(f"gamemode creative {S.player}"); self.stand(0); S.wait_ticks(5); S.as_player("function slf:mob/boss/ravenous_snake/lair/remove"); S.cmd("kill @e[tag=slf.snake]"); S.wait_ticks(90); S.cmd("forceload remove all"); S.cmd(f"effect clear {S.player}"); S.cmd(f"tag {S.player} remove slf.bridge_open")

    def stand(self, dx, dy=0): x, y, z = self.AT; S.cmd(f"tp {S.player} {x + dx} {y + dy} {z} 90 0")
    def here(self): return "passed" in S.cmd(f"execute if entity {self.SNAKE}")
    def x(self, who): return float(re.search(r"\[(-?[\d.]+)d", S.cmd(f"data get entity {who} Pos")).group(1)) - self.AT[0]

    def test_it_waits_in_the_clearing_and_stays_there(self):
        self.assertFalse(self.here(), "it is out before anyone comes"); self.stand(15); self.assertTrue(self.wait_for(self.here, 4), "nobody guards the bridge"); self.assertLess(abs(self.x(self.SNAKE)), 15)
        S.cmd(f"data merge entity {self.SNAKE} {{NoAI:1b,Health:50f}}"); S.cmd(f"execute as {self.SNAKE} at @s run tp @s ~32 ~ ~"); self.assertTrue(self.wait_for(lambda: abs(self.x(self.SNAKE)) < 1, 4), "it left its clearing")
        self.assertNotIn("240.0f", S.cmd(f"data get entity {self.SNAKE} Health"), "it heals in the middle of a fight"); self.stand(60); self.assertTrue(self.wait_for(lambda: "240.0f" in S.cmd(f"data get entity {self.SNAKE} Health"), 4), "it does not heal once everyone is gone")

    def test_the_bridge_opens_when_it_is_beaten(self):
        self.stand(-32); S.wait_ticks(6); self.assertAlmostEqual(self.x(S.player), -25, delta=1.5, msg="the bridge is open"); self.stand(8); self.assertTrue(self.wait_for(self.here, 4))
        S.as_player(f"damage {self.SNAKE} 100000 minecraft:player_attack by @s"); S.wait_ticks(10); self.stand(-32); S.wait_ticks(6); self.assertAlmostEqual(self.x(S.player), -32, delta=1, msg="the bridge is still shut")
        self.stand(5); S.wait_ticks(120); self.assertFalse(self.here(), "it is back at once"); S.cmd("scoreboard players set #snake_rest slf.timer 500"); S.wait_ticks(45); self.assertFalse(self.here(), "it bothers those who beat it")
        self.set("slf.q.guardian", 1); self.set("slf.q.snake", 0); self.assertTrue(self.wait_for(self.here, 4), "the quest cannot be done after the bridge is open")

    def test_the_quest_points_to_the_lair(self):
        S.as_player("function slf:quest/start/guardian"); self.assertEqual((S.score("slf.note1"), S.score("slf.note2")), (self.AT[0], self.AT[2])); self.assertFalse(self.here(), "the quest summoned another snake")

    def test_who_beat_it_before_may_cross(self): self.set("slf.q.guardian", 2); self.stand(-32); S.wait_ticks(6); self.assertAlmostEqual(self.x(S.player), -32, delta=1)


class UpperTierGate(Base):
    """The gate of Thirdrema's Upper Tier (slf:town/upper/set) sends back whoever is below level 30."""
    AT = (6000, 250, 8000); floor = False

    def setUp(self):
        super().setUp(); x, y, z = self.AT; S.cmd(f"tp {S.player} {x} {y} {z} 90 0"); S.cmd(f"forceload add {x - 32} {z - 16} {x + 16} {z + 16}"); S.wait_ticks(60); self.assertIn("filled", S.cmd(f"fill {x - 32} {y - 1} {z - 8} {x + 16} {y - 1} {z + 8} stone"))
        S.as_player("function slf:town/upper/set"); S.cmd(f"gamemode survival {S.player}")

    def tearDown(self):
        x, y, z = self.AT; S.cmd(f"gamemode creative {S.player}"); S.cmd(f"tp {S.player} {x} {y} {z}"); S.wait_ticks(5); S.as_player("function slf:town/upper/remove"); S.cmd(f"fill {x - 32} {y - 1} {z - 8} {x + 16} {y - 1} {z + 8} air"); S.cmd("forceload remove all"); super().tearDown()

    def past(self, dx): x, y, z = self.AT; S.cmd(f"tp {S.player} {x + dx} {y} {z} 90 0"); S.wait_ticks(45); return float(re.search(r"\[(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos")).group(1)) - x

    def test_only_from_level_30(self):
        self.set("slf.level", 29); self.assertGreater(self.past(-20), 2, "level 29 gets in"); self.assertAlmostEqual(self.past(8), 8, delta=1, msg="sent back from before the gate")
        self.set("slf.level", 30); self.assertAlmostEqual(self.past(-20), -20, delta=1, msg="level 30 does not get in")
        self.set("slf.level", 5); S.as_player("function slf:town/upper/remove"); self.assertAlmostEqual(self.past(-20), -20, delta=1, msg="remove does not open it")


class MoonDoor(Base):
    """The way into the Hidden Garden (slf:town/moon_door): shut by day, open on a night of the full moon to whoever comes close, and never a trap."""
    AT = (6000, 250, 9000); floor = False

    def setUp(self):
        super().setUp(); x, y, z = self.AT; S.cmd(f"gamemode creative {S.player}"); S.cmd("time set 6000"); S.cmd(f"tp {S.player} {x + 12} {y - 1} {z}"); S.cmd(f"forceload add {x - 16} {z - 16} {x + 16} {z + 16}"); S.wait_ticks(60)
        self.assertIn("filled", S.cmd(f"fill {x - 14} {y - 2} {z - 4} {x + 14} {y - 2} {z + 4} stone")); S.cmd(f"fill {x} {y - 1} {z - 3} {x} {y + 2} {z + 3} waxed_chiseled_copper"); S.cmd(f"execute as {S.player} positioned {x + 0.5} {y} {z + 0.5} run function slf:town/moon_door/set")

    def tearDown(self):
        x, y, z = self.AT; S.cmd("kill @e[type=minecraft:marker,tag=slf.moon_door]"); S.cmd(f"fill {x - 14} {y - 2} {z - 4} {x + 14} {y + 2} {z + 4} air"); S.cmd("time set 1000"); S.cmd("forceload remove all"); super().tearDown()

    def stand(self, dx): x, y, z = self.AT; S.cmd(f"tp {S.player} {x + dx + 0.5} {y - 1} {z + 0.5} 90 0"); S.wait_ticks(45)
    def door(self): x, y, z = self.AT; return next((b for b in ("air", "moss_block", "waxed_chiseled_copper") if "passed" in S.cmd(f"execute if block {x} {y + 1} {z - 1} {b}")), "?")

    def test_only_at_full_moon(self):
        glow = "waxed_chiseled_copper"; self.stand(2); self.assertEqual(self.door(), glow, "open by day")
        S.cmd("time set 42000"); self.stand(2); self.assertEqual(self.door(), glow, "open on the second night")
        S.cmd("time set 18000"); self.stand(12); self.assertEqual(self.door(), "moss_block", "the moss still glows"); self.stand(2); self.assertEqual(self.door(), "air", "shut at full moon")
        S.cmd("time set 30000"); self.stand(3); self.assertEqual(self.door(), "air", "shuts on someone"); self.stand(12); self.assertEqual(self.door(), glow, "stays open")
        self.stand(-3); self.assertEqual(self.door(), "air", "locked in")


class MagicDoor(Base):
    """Secondil's back alley and the inn in Rabituza (slf:town/magic_door): through the one, out of the other, and not straight back."""
    A, B = (6000, 250, 9400), (6400, 240, 9400); floor = False

    def setUp(self):
        super().setUp(); S.cmd(f"gamemode creative {S.player}"); S.cmd("tag @a remove slf.rabituza_guest")
        for (x, y, z), key, yaw in ((self.A, "secondil", 180), (self.B, "rabituza", -90)):
            S.cmd(f"tp {S.player} {x + 6} {y} {z}"); S.cmd(f"forceload add {x - 8} {z - 8} {x + 8} {z + 8}"); S.wait_ticks(60); self.assertIn("filled", S.cmd(f"fill {x - 8} {y - 1} {z - 8} {x + 8} {y - 1} {z + 8} stone"))
            S.cmd(f"execute as {S.player} positioned {x + 0.5} {y} {z + 0.5} rotated {yaw} 0 run function slf:town/magic_door/set {{id:\"{key}\"}}")
        S.cmd("forceload remove all"); S.wait_ticks(5)

    def tearDown(self):
        S.cmd("function slf:town/magic_door/unlock")
        for x, y, z in (self.A, self.B): S.cmd(f"forceload add {x - 8} {z - 8} {x + 8} {z + 8}"); S.wait_ticks(40); S.cmd("function slf:town/magic_door/remove"); S.cmd(f"fill {x - 8} {y - 1} {z - 8} {x + 8} {y - 1} {z + 8} air")
        S.cmd("tag @a remove slf.rabituza_guest"); S.cmd("forceload remove all"); super().tearDown()

    def step(self, at): x, y, z = at; S.cmd(f"tp {S.player} {x + 0.5} {y} {z + 0.5} 0 0"); S.wait_ticks(70); return [float(v) for v in re.findall(r"(-?[0-9.]+)d", S.cmd(f"data get entity {S.player} Pos"))]

    def test_there_and_back(self):
        x, y, z = self.B; at = self.step(self.A); self.assertAlmostEqual(at[0], x + 2.5, delta=0.3); self.assertAlmostEqual(at[1], y, delta=0.1); self.assertAlmostEqual(at[2], z + 0.5, delta=0.3)
        x, y, z = self.A; at = self.step(self.B); self.assertAlmostEqual(at[0], x + 0.5, delta=0.3); self.assertAlmostEqual(at[2], z - 1.5, delta=0.3)

    def test_for_invited_guests_only(self):
        S.cmd("function slf:town/magic_door/lock"); self.assertAlmostEqual(self.step(self.A)[0], self.A[0] + 0.5, delta=0.3); S.cmd(f"tag {S.player} add slf.rabituza_guest"); self.assertAlmostEqual(self.step(self.A)[0], self.B[0] + 2.5, delta=0.3)
        S.cmd("tag @a remove slf.rabituza_guest"); self.assertAlmostEqual(self.step(self.B)[0], self.A[0] + 0.5, delta=0.3, msg="a guest is locked in")


class DiremarshPlaces(Base):
    """With places set (slf:spot/set) the marsh's quests happen there, and only once the player comes."""
    AT = (6000, 250, 7000)

    def setUp(self):
        super().setUp(); x, y, z = self.AT; S.cmd(f"tp {S.player} {x} {y} {z} 90 0"); S.cmd(f"forceload add {x - 16} {z - 16} {x + 80} {z + 16}"); S.wait_ticks(60); self.assertIn("filled", S.cmd(f"fill {x - 16} {y - 1} {z - 16} {x + 80} {y - 1} {z + 16} stone"))
        for q in ("miner", "reeds", "thirdrema", "wave"): self.set(f"slf.q.{q}", 0)
        S.cmd("scoreboard players set #digger_rest slf.timer 0"); S.cmd(f"effect give {S.player} resistance 600 4 true")

    def tearDown(self):
        S.cmd(f"gamemode creative {S.player}"); self.stand(0); S.wait_ticks(3); S.as_player("function slf:spot/remove")
        for tag in ("camp_redcap", "patrol", "reeds_camp", "miner_site", "mud_digger", "digger_part"): S.cmd(f"kill @e[tag=slf.{tag}]")
        S.cmd("kill @e[type=minecraft:item]"); S.cmd("time set 1000"); S.cmd("forceload remove all"); S.cmd(f"effect clear {S.player}")

    def stand(self, dx): x, y, z = self.AT; S.cmd(f"tp {S.player} {x + dx} {y} {z} 90 0")
    def place(self, what): self.stand(0); S.as_player(f'function slf:spot/set {{id:"{what}"}}')
    def there(self, tag): return "passed" in S.cmd(f"execute if entity @e[tag=slf.{tag}]")
    def noted(self): self.assertEqual((S.score("slf.note1"), S.score("slf.note2")), (self.AT[0], self.AT[2]))

    def test_tomics_dig(self):
        self.place("miner"); self.stand(70); S.as_player("function slf:quest/start/miner"); self.assertEqual(S.score("slf.q.miner"), 1); self.noted(); S.wait_ticks(45); self.assertFalse(self.there("miner_site"), "the finds lie there before anyone comes")
        self.stand(20); self.assertTrue(self.wait_for(lambda: self.there("miner_site"), 4)); S.wait_ticks(45); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.miner_site]")); self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:tomic_journal"]'))

    def test_the_redcaps_camp(self):
        self.place("redcaps"); self.stand(70); S.cmd("time set 18000"); self.set("slf.q.reeds", 2); S.as_player("function slf:quest/reeds/patrol"); self.assertEqual((S.score("slf.q.reeds"), S.score("slf.q.wave")), (3, 1)); self.noted(); S.wait_ticks(65)
        self.assertEqual(S.score("slf.q.wave"), 1, "waves count as beaten before the camp is found"); self.assertFalse(self.there("camp_redcap")); self.stand(20); self.assertTrue(self.wait_for(lambda: self.there("camp_redcap"), 4)); self.assertIn("Count: 2", S.cmd("execute if entity @e[tag=slf.patrol]"))
        S.cmd("kill @e[tag=slf.patrol]"); S.cmd("kill @e[tag=slf.camp_redcap]"); self.assertTrue(self.wait_for(lambda: S.score("slf.q.wave") == 2, 4)); self.assertIn("Count: 4", S.cmd("execute if entity @e[tag=slf.camp_redcap]"))
        S.cmd("kill @e[tag=slf.camp_redcap]"); self.assertTrue(self.wait_for(lambda: S.score("slf.q.wave") == 3, 4)); self.assertIn("passed", S.cmd("execute if items entity @e[type=minecraft:item] contents minecraft:black_banner"))

    def test_the_mud_diggers_canyon(self):
        self.place("digger"); self.stand(75); S.cmd(f"gamemode survival {S.player}"); S.as_player("function slf:quest/start/thirdrema"); self.noted(); S.wait_ticks(45); self.assertFalse(self.there("mud_digger"), "it is out before anyone comes")
        self.stand(20); self.assertTrue(self.wait_for(lambda: self.there("mud_digger"), 4)); self.stand(78); self.assertTrue(self.wait_for(lambda: not self.there("mud_digger"), 6), "it stays when everyone has left"); S.wait_ticks(5); self.assertFalse(self.there("digger_part"))
        self.stand(20); self.assertTrue(self.wait_for(lambda: self.there("mud_digger"), 4), "it does not come back"); S.wait_ticks(25); S.as_player("damage @e[tag=slf.mud_digger,limit=1] 100000 minecraft:player_attack by @s"); S.wait_ticks(8); self.assertEqual(S.score("slf.q.thirdrema"), 2)
        S.wait_ticks(120); self.assertFalse(self.there("mud_digger"), "it is back at once"); S.cmd("scoreboard players set #digger_rest slf.timer 500"); S.wait_ticks(45); self.assertFalse(self.there("mud_digger"), "it bothers those who beat it"); self.set("slf.q.thirdrema", 1); self.assertTrue(self.wait_for(lambda: self.there("mud_digger"), 4), "the quest cannot be done")


class Almiraj(Base):
    """The one-horned rabbit of the Rampant Forest: it charges, and its horn gets stuck in whatever it runs into."""
    IT = "@e[tag=slf.almiraj,limit=1]"
    life, has, tearDown = GroundSheep.life, GroundSheep.has, GroundSheep.tearDown

    def spawn(self, away=6):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 6")
        S.as_player(f"execute positioned ~ ~ ~{away} run function slf:mob/almiraj/spawn"); S.wait_ticks(2)

    def test_stats_body_and_drop(self):
        self.spawn(); self.assertIn("Almiraj Lv.6", S.cmd(f"data get entity {self.IT} CustomName"))
        for stat, n in (("max_health", 26.0), ("attack_damage", 4.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.IT} minecraft:{stat} base get"))
        self.assertIn("Count: 5", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]"))
        S.cmd("kill @e[type=minecraft:item]"); S.cmd(f"damage {self.IT} 100"); S.wait_ticks(4); self.assertIn("almiraj_meat", S.as_player("data get entity @n[type=minecraft:item,distance=..12] Item.components")); S.cmd("kill @e[type=minecraft:item]")

    def test_the_charge(self):
        for leave in (True, False):
            with self.subTest(leave=leave):
                self.spawn(); S.cmd(f"effect give {S.player} instant_health 1 10"); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"scoreboard players set {self.IT} slf.alm 0")
                self.assertTrue(self.wait_for(lambda: self.has("tag=slf.al_aim"), 8), "no warning"); before = self.life(S.player); self.assertTrue(self.wait_for(lambda: S.score("slf.alm", self.IT) >= 12, 3))
                if leave: S.as_player("tp @s ~4 ~ ~")
                self.assertTrue(self.wait_for(lambda: S.score("slf.alm", self.IT) < 0, 4), "it never stops"); lost = before - self.life(S.player); S.cmd(f"gamemode creative {S.player}")
                (self.assertEqual if leave else self.assertGreaterEqual)(lost, 0 if leave else 5); self.assertFalse(self.has("tag=slf.al_dash")); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))

    def test_its_horn_gets_stuck(self):
        self.spawn(5); S.as_player("fill ~-4 ~ ~2 ~4 ~3 ~2 minecraft:oak_log"); S.cmd(f"data merge entity {self.IT} {{NoAI:1b}}"); S.cmd(f"execute as {self.IT} at @s facing entity {S.player} feet run rotate @s ~ 0")
        S.cmd(f"tag {self.IT} add slf.al_dash"); S.cmd(f"scoreboard players set {self.IT} slf.alm 16"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.al_stuck"), 3)); S.wait_ticks(20); self.assertTrue(self.has("tag=slf.al_stuck")); self.assertIn("passed", S.as_player("execute positioned ~ ~ ~5 if entity @e[tag=slf.almiraj,distance=..2.8]"), "it went through the trunk")
        self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.al_stuck"), 4)); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI")); S.as_player("fill ~-4 ~ ~2 ~4 ~3 ~2 minecraft:air")

    def test_wild_rabbits_make_way(self):
        S.cmd("kill @e[tag=slf.mob]"); S.cmd(f"gamemode creative {S.player}"); S.platform(); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:forest")
        for i in range(15): S.as_player(f'summon minecraft:rabbit ~{i % 5 - 2} ~ ~{i // 5 + 2} {{Tags:["slf.test"]}}')
        S.wait_cycle(); S.wait_ticks(5); self.assertTrue(self.has("tag=slf.almiraj")); S.cmd("kill @e[tag=slf.test]")


class HerdCamp(Base):
    """The Missing Herd: the raiders camp on open ground outside Firstia's walls, whatever direction chance gives."""
    AT = (7000, 100, 7000); floor = False

    def test_never_in_town_or_on_a_roof(self):
        x, y, z = self.AT; self.addCleanup(S.cmd, "forceload remove all"); S.cmd(f"forceload add {x - 64} {z - 64} {x + 64} {z + 64}"); S.wait_ticks(80); S.cmd(f"tp {S.player} {x} {y} {z}")
        for a, b in ((-50, -1), (0, 50)): self.assertIn("illed", S.cmd(f"fill {x + a} {y - 1} {z - 50} {x + b} {y - 1} {z - 1} grass_block") + S.cmd(f"fill {x + a} {y - 1} {z} {x + b} {y - 1} {z + 50} grass_block"))
        S.cmd(f"fill {x - 50} {y} {z + 10} {x + 50} {y} {z + 50} stone_bricks"); S.cmd(f"summon marker {x - 100} {y} {z} {{Tags:[\"slf.area\",\"slf.area.firstia\",\"slf.test\"]}}"); S.cmd(f"summon marker {x} {y} {z} {{Tags:[\"slf.npc.farmer\",\"slf.test\"]}}"); S.cmd(f"forceload add {x - 101} {z}"); S.wait_ticks(20)
        for _ in range(12):
            S.as_player("function slf:quest/start/herd"); p = [float(v) for v in re.findall(r"(-?[\d.]+)d", S.cmd("data get entity @e[tag=slf.npc.daughter,limit=1] Pos"))]; self.assertEqual(round(p[1]), y, "on a roof"); self.assertGreater(math.dist(p, (x - 99.5, y, z + .5)), 93, "inside the walls"); self.assertLess(p[2], z + 10)
            for t in ("slf.npc.daughter", "slf.herd", "slf.raider", "slf.mob"): S.cmd(f"kill @e[tag={t}]")
            S.cmd("kill @e[tag=slf.npc]"); S.wait_ticks(2)
        S.cmd("kill @e[tag=slf.test]"); S.as_player("scoreboard players set @s slf.q.herd 0")
        for q in ((-50, -1, -50, -1), (0, 50, -50, -1), (-50, -1, 0, 50), (0, 50, 0, 50)): S.cmd(f"fill {x + q[0]} {y - 1} {z + q[2]} {x + q[1]} {y} {z + q[3]} air")


class AlphaWorld(Base):
    """The EXP rate of a world, and the end of the alpha."""
    def tearDown(self):
        S.cmd("function slf:admin/exp_rate {n:1}"); S.cmd("scoreboard players reset #alpha slf.exp_seen"); S.as_player("tag @s remove slf.alpha_done")

    def test_exp_counts_as_often_as_the_world_says(self):
        # (the rate last: the second must not tick between the EXP and what was seen of it)
        self.grant("swordsman"); self.set("slf.level", 40); self.set("slf.exp", 100); self.set("slf.exp_seen", 100); S.cmd("function slf:admin/exp_rate {n:15}"); S.wait_cycle(); self.assertEqual(S.score("slf.exp"), 100, "EXP from before was counted")
        S.cmd(f"scoreboard players add {S.player} slf.exp 10"); S.wait_cycle(); S.wait_ticks(5); self.assertEqual(S.score("slf.exp"), 250); S.wait_cycle(); S.wait_cycle(); self.assertEqual(S.score("slf.exp"), 250, "it was counted again")
        S.cmd(f"scoreboard players add {S.player} slf.exp 320"); S.wait_cycle(); S.wait_cycle(); S.wait_ticks(5); self.assertEqual((S.score("slf.level"), S.score("slf.exp")), (41, 50)); S.wait_cycle(); self.assertEqual(S.score("slf.exp"), 50)
        S.cmd("function slf:admin/exp_rate {n:1}"); S.cmd(f"scoreboard players add {S.player} slf.exp 10"); S.wait_cycle(); S.wait_cycle(); self.assertEqual(S.score("slf.exp"), 60)

    def test_arriving_in_thirdrema_ends_it_once(self):
        self.grant("swordsman"); self.addCleanup(S.cmd, "kill @e[type=minecraft:marker,tag=slf.area.thirdrema]"); S.as_player("function slf:area/set/thirdrema"); S.wait_cycle(); S.wait_cycle(); S.wait_cycle()
        self.assertIn("failed", S.cmd("execute if entity @a[tag=slf.alpha_done]"), "it ended in an ordinary world"); S.cmd("function slf:alpha/start"); S.wait_cycle(); S.wait_cycle(); S.wait_cycle()
        self.assertIn("passed", S.cmd("execute if entity @a[tag=slf.alpha_done]")); self.assertEqual(int(re.search(r"has (-?\d+)", S.cmd("scoreboard players get #exp_rate slf.exp_seen"))[1]), 1, "the alpha has an EXP rate of its own")



class OwnMonsters(Base):
    """A world with only our own monsters (admin/own_monsters): zombies become what lives in the area, the rest of the game's wild monsters goes."""

    def setUp(self): super().setUp(); S.platform(); S.cmd("time set 18000"); S.cmd("function slf:admin/own_monsters {on:1}")
    def tearDown(self):
        S.cmd("function slf:admin/own_monsters {on:0}"); S.cmd("time set 6000"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains"); S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[tag=!slf.mob,type=#slf:wild_monsters]")

    def zombies(self, n):
        for i in range(n): S.as_player(f"summon minecraft:zombie ~{i % 5 - 2} ~ ~{i // 5 % 3 + 3} {{IsBaby:0b,Silent:1b}}")
        S.wait_cycle(); S.wait_ticks(6)
    def count(self, sel): m = re.search(r"Count: (\d+)", S.cmd(f"execute if entity @e[{sel}]")); return int(m[1]) if m else 0

    def test_only_ours_are_left(self):
        for biome, tag, most in (("minecraft:forest", "slf.forest_mob", 9), ("minecraft:swamp", "slf.red_hat_goblin", 4), ("minecraft:plains", "slf.goblin", 3)):
            with self.subTest(biome):
                S.cmd("kill @e[tag=slf.mob]"); S.platform(); S.as_player(f"fillbiome ~-8 190 ~-8 ~8 210 ~8 {biome}")
                for _ in range(4): self.zombies(30)
                self.assertGreater(self.count(f"tag={tag}"), 0); self.assertLessEqual(self.count("tag=slf.mob,type=zombie"), most)
                self.assertEqual(self.count("type=#slf:wild_monsters,tag=!slf.mob"), 0)

    def test_the_games_others_go_and_placed_ones_stay(self):
        for m in ("creeper", "skeleton", "spider", "enderman", "witch", "slime"): S.as_player(f"summon minecraft:{m} ~2 ~ ~3")
        S.as_player('summon minecraft:creeper ~-3 ~ ~3 {CustomName:"Bob",NoAI:1b}'); S.as_player("summon minecraft:skeleton ~-3 ~ ~-3 {PersistenceRequired:1b,NoAI:1b}"); S.wait_cycle(); S.wait_ticks(6)
        self.assertEqual((self.count("type=#slf:wild_monsters"), self.count("type=creeper"), self.count("type=skeleton")), (2, 1, 1))

    def test_a_monster_hits_as_hard_as_its_level_says(self):
        """What it holds is invisible and adds nothing: a stone axe in a goblin's hand once made 3 damage into 11."""
        for name, tag, formula in (("goblin", "goblin", lambda l: l // 2 + 1), ("red_hat_goblin", "red_hat_goblin", lambda l: l // 3 + 1), ("goblin_chief", "goblin_chief", lambda l: l // 3 + 2)):
            with self.subTest(name):
                S.cmd("kill @e[tag=slf.mob]"); S.as_player(f"function slf:mob/{name}/spawn"); S.wait_ticks(5); e = f"@e[tag=slf.{tag},limit=1]"
                level = int(re.search(r"has (\d+)", S.cmd(f"scoreboard players get {e} slf.mob_level"))[1])
                self.assertEqual(float(re.search(r"is ([\d.]+)", S.cmd(f"attribute {e} minecraft:attack_damage get"))[1]), formula(level))

class GoblinCamp(Base):
    """A goblin camp (mob/camp): it wakes when a player comes, its chest opens when the last goblin is down, and it fills again. And the chief's war cry."""
    CHIEF, GANG = "@e[tag=slf.goblin_chief,limit=1]", "@e[tag=slf.camp_mob]"
    has = GroundSheep.has

    def setUp(self):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[tag=slf.camp]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0")

    def tearDown(self):
        S.cmd(f"gamemode creative {S.player}"); S.as_player("function slf:mob/camp/remove"); S.cmd("kill @e[tag=slf.camp]"); S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[type=minecraft:item]")

    def state(self): return S.score("slf.camp", "@e[tag=slf.camp,limit=1]")
    def chest(self, path=""): return S.cmd(f"execute at @e[tag=slf.camp,limit=1] run data get block ~ ~ ~ {path}")

    def test_a_camp_from_first_to_last(self):
        S.as_player("execute positioned ~ ~ ~4 run function slf:mob/camp/place"); S.wait_cycle(); S.wait_cycle(); self.assertEqual(self.state(), 0, "it woke for a player in creative"); self.assertIn("goblin_key", self.chest("lock"))
        S.cmd(f"effect give {S.player} resistance 60 4"); S.cmd(f"gamemode survival {S.player}"); self.assertTrue(self.wait_for(lambda: self.state() == 1, 4)); self.assertIn("Count: 5", S.cmd(f"execute if entity {self.GANG}")); self.assertTrue(self.has("tag=slf.goblin_chief,tag=slf.camp_mob"))
        self.assertIn("home_radius: 9", S.cmd(f"data get entity {self.CHIEF}")); self.assertNotIn("LootTable", self.chest())
        S.cmd("kill @e[tag=slf.camp_mob,tag=slf.goblin]"); S.wait_cycle(); S.wait_cycle(); self.assertEqual(self.state(), 1, "the chief still stands"); self.assertIn("goblin_key", self.chest("lock"))
        S.cmd(f"tag {S.player} add slf.class_chosen"); self.set("slf.level", 40); self.set("slf.exp", 0); S.cmd(f"kill {self.CHIEF}"); self.assertTrue(self.wait_for(lambda: self.state() == 2, 5)); self.assertEqual(S.score("slf.exp"), 60, "nothing for beating a camp"); S.cmd(f"tag {S.player} remove slf.class_chosen"); self.assertIn("slf:goblin_camp", self.chest("LootTable")); self.assertNotIn("goblin_key", self.chest())
        S.cmd(f"gamemode creative {S.player}"); S.cmd("scoreboard players remove @e[tag=slf.camp] slf.camp_t 30000"); S.wait_cycle(); S.wait_cycle(); self.assertEqual(self.state(), 2, "it filled again in front of a player")
        S.as_player("tp @s ~ ~ ~-50"); self.assertTrue(self.wait_for(lambda: self.state() == 0, 5)); self.assertIn("goblin_key", self.chest("lock")); S.as_player("tp @s ~ ~ ~50")

    def test_they_go_home_when_everyone_leaves(self):
        S.as_player("execute positioned ~ ~ ~4 run function slf:mob/camp/place"); S.cmd(f"effect give {S.player} resistance 60 4"); S.cmd(f"gamemode survival {S.player}"); self.assertTrue(self.wait_for(lambda: self.state() == 1, 4)); S.cmd(f"gamemode creative {S.player}")
        self.assertTrue(self.wait_for(lambda: self.state() == 0, 5)); self.assertFalse(self.has("tag=slf.camp_mob")); self.assertIn("goblin_key", self.chest("lock"))

    def cry(self):
        S.as_player("execute positioned ~ ~ ~6 run function slf:mob/goblin_chief/spawn"); S.as_player("execute positioned ~2 ~ ~7 run function slf:mob/goblin/spawn"); S.cmd(f"effect give {S.player} resistance 60 4"); S.cmd(f"gamemode survival {S.player}"); S.wait_ticks(2); S.cmd(f"scoreboard players set {self.CHIEF} slf.cry 0")
        self.assertTrue(self.wait_for(lambda: self.has("tag=slf.gc_roar"), 8), "it never draws breath")

    def test_the_war_cry(self):
        self.cry(); self.assertTrue(self.wait_for(lambda: "strength" in S.cmd("data get entity @e[tag=slf.goblin,limit=1] active_effects"), 4)); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.gc_roar"), 4)); self.assertNotIn("1b", S.cmd(f"data get entity {self.CHIEF} NoAI")); self.assertLess(S.score("slf.cry", self.CHIEF), -150)

    def test_a_hit_chokes_it(self):
        self.cry(); self.assertTrue(self.wait_for(lambda: S.score("slf.cry", self.CHIEF) >= 4, 3)); S.as_player(f"damage {self.CHIEF} 2 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertFalse(self.has("tag=slf.gc_roar")); self.assertLess(S.score("slf.cry", self.CHIEF), -270); S.wait_ticks(20); self.assertNotIn("strength", S.cmd("data get entity @e[tag=slf.goblin,limit=1] active_effects"))

    def test_the_chief(self):
        S.cmd("scoreboard players set #spawn_lv slf.mob_level 12"); S.as_player("execute positioned ~ ~ ~4 run function slf:mob/goblin_chief/spawn"); S.wait_ticks(2); self.assertIn("Goblin Chief Lv.12", S.cmd(f"data get entity {self.CHIEF} CustomName"))
        for stat, n in (("max_health", 90.0), ("attack_damage", 6.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.CHIEF} minecraft:{stat} base get"))
        self.set("slf.q.outskirts", 1); self.set("slf.q.goblins", 0); S.as_player(f"damage {self.CHIEF} 1000 minecraft:player_attack by @s"); S.wait_ticks(4); self.assertEqual(S.score("slf.q.goblins"), 1); self.set("slf.q.outskirts", 0)
        self.assertIn("passed", S.cmd("execute if items entity @e[type=minecraft:item] contents minecraft:paper[minecraft:custom_data~{slf:{item:'mahni_purse'}}]"))


class WyvernZombie(Base):
    """The canyon's bone dragon: a pounce that curses, and a heap of bones that stands up again unless it is smashed or struck by something holy."""
    IT, F = "@e[tag=slf.wyvern_zombie,limit=1]", "slf:mob/wyvern_zombie/"
    life, has, ready_player = GroundSheep.life, GroundSheep.has, CrystalScorpion.ready_player

    def tearDown(self):
        for c in ("function slf:holy/lift", "scoreboard players reset @s slf.holy", "tag @s remove slf.was_priest", "effect clear @s"): S.as_player(c)
        S.cmd("kill @e[tag=slf.wz_spot]"); GroundSheep.tearDown(self)

    def spawn(self, away=6):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0"); S.cmd("scoreboard players set #spawn_lv slf.mob_level 40")
        S.as_player(f"execute positioned ~ ~ ~{away} run function {self.F}spawn"); S.cmd(f"tag {self.IT} remove slf.night_mob"); S.cmd(f"scoreboard players set {self.IT} slf.wyv -30000"); S.wait_ticks(2)

    def heap(self):
        self.spawn(3); S.cmd(f"data modify entity {self.IT} Health set value 25f"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.wz_heap"), 2)); self.assertIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))

    def test_stats_and_body(self):
        self.spawn(); self.assertIn("Wyvern Zombie Lv.40", S.cmd(f"data get entity {self.IT} CustomName"))
        for stat, n in (("max_health", 90.0), ("attack_damage", 12.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.IT} minecraft:{stat} base get"))
        self.assertIn("Count: 7", S.as_player("execute if entity @e[type=minecraft:item_display,predicate=slf:has_vehicle,tag=!slf.boss,tag=!slf.npc_part,distance=..24]"))

    def test_the_pounce_curses_who_stays_in_the_ring(self):
        for step, holy in ((False, False), (True, False), (False, True)):
            self.spawn(); before = self.ready_player()
            if holy: S.as_player("scoreboard players set @s slf.holy 60")
            S.as_player("function slf:holy/lift"); S.cmd(f"scoreboard players set {self.IT} slf.wyv 0"); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.wz_spot"), 4), "no warning")
            if step: S.as_player("tp @s ~-5 ~ ~")
            self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_wyvern_land"), 4)); S.wait_ticks(2); lost = before - self.life(S.player); hexed = "slf:hex" in S.cmd(f"data get entity {S.player} attributes"); S.cmd(f"gamemode creative {S.player}")
            (self.assertLess if step else self.assertGreater)(lost, 1 if step else 10, (step, holy)); self.assertEqual(hexed, not step and not holy, (step, holy)); self.assertFalse(self.has("tag=slf.wz_spot")); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))

    def test_the_heap_stands_up_once(self):
        self.heap(); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.wz_heap") and not self.has("tag=slf.wz_wake"), 7)); self.assertAlmostEqual(self.life(self.IT), 54, delta=1); self.assertNotIn("1b", S.cmd(f"data get entity {self.IT} NoAI"))
        S.cmd(f"data modify entity {self.IT} Health set value 25f"); S.wait_ticks(6); self.assertFalse(self.has("tag=slf.wz_heap"), "a second time")

    def test_a_holy_blow_scatters_the_heap(self):
        self.heap(); S.cmd(f"damage {self.IT} 2 minecraft:player_attack by {S.player}"); S.wait_ticks(4); self.assertTrue(self.has("tag=slf.wz_heap"), "an ordinary blow was enough")
        S.wait_ticks(12); S.as_player("tag @s add slf.was_priest"); S.cmd(f"damage {self.IT} 2 minecraft:player_attack by {S.player}"); S.wait_ticks(4); self.assertFalse(self.has("tag=slf.wz_heap,nbt={DeathTime:0s}"))

    def test_where_it_comes_from(self):
        self.spawn(); S.cmd("kill @e[tag=slf.mob]"); S.wait_ticks(24); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:badlands"); self.addCleanup(S.cmd, "time set 6000")
        for n, v in (("#wyvern", 1), ("#dullahan", 2)): S.cmd(f"scoreboard players set {n} slf.tmp {v}"); self.addCleanup(S.cmd, f"scoreboard players reset {n} slf.tmp")
        z = '{IsBaby:0b,Silent:1b,PersistenceRequired:1b,Tags:["slf.test"],equipment:{head:{id:"minecraft:stone_button",count:1}}}'
        for t, comes in ((6000, False), (18000, True)):
            S.cmd(f"time set {t}"); S.wait_ticks(4); S.as_player(f"summon minecraft:zombie ~ ~ ~4 {z}"); S.wait_ticks(26); self.assertEqual(self.has("tag=slf.wyvern_zombie"), comes, t); S.cmd("kill @e[tag=slf.test]")


class HummingLich(Base):
    """The boss of the Canyon of the Ancient Souls: only holy power hurts it, its miasma curses, and it splits into seven bodies with one health."""
    IT, MAIN, SHADE, F = "@e[tag=slf.humming_lich,limit=1]", "@e[tag=slf.main_humming_lich,limit=1]", "@e[tag=slf.lich_shade,limit=1]", "slf:mob/boss/humming_lich/"
    life, has, ready_player = GroundSheep.life, GroundSheep.has, CrystalScorpion.ready_player

    def setUp(self):
        self.clear(); S.platform(); S.as_player("tp @s ~ ~ ~ 0 0")

    def clear(self):
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.humming_lich]"); S.wait_ticks(4); S.cmd("kill @e[tag=slf.lich_part]"); S.cmd("kill @e[tag=slf.lich_shade]"); S.cmd("kill @e[tag=slf.strike]")
        for c in ("function slf:holy/lift", "scoreboard players reset @s slf.holy", "effect clear @s", "tag @s remove slf.was_priest", "clear @s"): S.as_player(c)
    tearDown = clear

    def spawn(self, away=6):
        S.as_player(f"execute positioned ~ ~ ~{away} run function {self.F}spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new"); S.cmd(f"data merge entity {self.IT} {{NoAI:1b}}"); S.cmd(f"scoreboard players set {self.IT} slf.timer 1000"); S.wait_ticks(3)

    def play(self, n): S.cmd(f"execute as {self.IT} at @s run function {self.F}play {{pose:{n}}}")

    def holy(self, what): S.as_player(f"execute store result score @s slf.tmp run function slf:holy/{what}"); return S.score("slf.tmp", S.player) == 1

    def lost(self, who, hit):
        S.wait_ticks(12); before = self.life(who); S.cmd(f"damage {who} {hit} by {S.player}"); return before - self.life(who)

    def test_stats_body_and_one_at_a_time(self):
        self.spawn(); self.assertIn("Humming Lich Lv.50", S.cmd(f"data get entity {self.IT} CustomName"))
        for stat, n in (("max_health", 600.0), ("attack_damage", 12.0)): self.assertIn(f"is {n}", S.cmd(f"attribute {self.IT} minecraft:{stat} base get"))
        self.assertIn("Count: 7", S.cmd("execute if entity @e[tag=slf.lich_part]")); S.as_player(f"function {self.F}spawn"); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.humming_lich]"))

    def test_only_holy_power_hurts_it(self):
        self.spawn(); S.as_player("scoreboard players set @s slf.notice_t 0"); weak = self.lost(self.IT, "20 minecraft:player_attack"); self.assertTrue(2 < weak < 5, weak)
        self.assertEqual(S.score("slf.notice_t", S.player) > 0, True, "nobody told the player")
        self.assertGreater(self.lost(self.IT, "20 minecraft:indirect_magic"), 18, "magic")
        for name, on, off in (("a Priest", "tag @s add slf.was_priest", "tag @s remove slf.was_priest"), ("Holy Water", "function slf:holy/drink", "scoreboard players reset @s slf.holy"),
                              ("Smite", 'item replace entity @s weapon.mainhand with minecraft:iron_sword[minecraft:enchantments={"minecraft:smite":1}]', "clear @s"), ("Caledfwlch", "function slf:give/caledfwlch", "clear @s")):
            S.as_player("item replace entity @s weapon.mainhand with minecraft:air"); S.cmd(f"execute as {S.player} run clear @s"); S.as_player(on)
            if name == "Caledfwlch": S.as_player("item replace entity @s weapon.mainhand from entity @s hotbar.0")
            self.assertGreater(self.lost(self.IT, "20 minecraft:player_attack"), 15, name); self.assertTrue(self.holy("blow"), name); S.as_player(off)
        self.assertTrue(2 < self.lost(self.IT, "20 minecraft:player_attack") < 5, "it stayed holy")

    def test_the_grudge_curses_who_stays(self):
        for ward, leave in ((False, False), (True, False), (False, True)):
            self.clear(); self.spawn(); before = self.ready_player()
            if ward: S.as_player("function slf:holy/drink")
            self.play(3); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.grudge"), 2))
            if leave:                                                                          # the three rings around it are random: only the one under the player counts here
                S.wait_ticks(2); S.cmd(f"execute at {S.player} run kill @e[tag=slf.grudge,distance=2..]"); S.as_player("tp @s ~-5 ~ ~")
            self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_lich_grudge"), 3)); S.wait_ticks(2); lost = before - self.life(S.player); hexed = "slf:hex" in S.cmd(f"data get entity {S.player} attributes")
            S.cmd(f"gamemode creative {S.player}")
            (self.assertLess if leave else self.assertGreater)(lost, 1 if leave else 5, (ward, leave)); self.assertEqual(hexed, not ward and not leave, (ward, leave))

    def test_the_curse_and_the_blessing_end(self):
        S.as_player("function slf:holy/curse"); full = lambda: float(re.search(r"is ([\d.]+)", S.cmd(f"attribute {S.player} minecraft:max_health get"))[1]); cursed = full()
        S.cmd(f"scoreboard players set {S.player} slf.hex 1"); S.wait_ticks(24); self.assertAlmostEqual(cursed / full(), 0.75, places=2)
        S.as_player("function slf:holy/curse"); S.as_player("function slf:holy/drink"); self.assertGreater(full(), cursed); S.as_player("function slf:holy/curse"); self.assertGreater(full(), cursed, "cursed in spite of Holy Water")
        self.assertIn("180", S.cmd(f"scoreboard players get {S.player} slf.holy")); S.cmd(f"scoreboard players set {S.player} slf.holy 1"); S.wait_ticks(24); self.assertFalse(self.holy("ward"))

    def test_its_song(self):
        for away, hit in ((5, True), (7, False)):
            self.clear(); self.spawn(away); before = self.ready_player()
            if not hit: S.as_player("tp @s ~ ~ ~-2")
            self.play(4); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_lich_song_warn"), 2)); self.assertTrue(self.wait_for(lambda: self.has("tag=slf.fx_lich_song"), 4)); S.wait_ticks(2); lost = before - self.life(S.player); S.cmd(f"gamemode creative {S.player}")
            self.assertEqual(lost > 4, hit, (away, lost)); self.assertTrue(self.wait_for(lambda: "1b" not in S.cmd(f"data get entity {self.IT} NoAI"), 3), "it never moves again")

    def test_seven_bodies_share_one_health(self):
        self.spawn(1); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 60 4 true"); S.cmd(f"data modify entity {self.IT} Health set value 299f")
        self.assertTrue(self.wait_for(lambda: "Count: 6" in S.cmd("execute if entity @e[tag=slf.lich_shade]"), 6), "it never splits"); S.wait_ticks(3); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"scoreboard players set {self.IT} slf.timer 1000")
        for w in ("sword", "spear", "axe", "bow", "scythe", "hammer"): self.assertIn("Count: 1", S.cmd(f"execute if entity @e[tag=slf.ls_{w}]")); self.assertIn("Count: 1", S.cmd(f"execute if entity @e[tag=slf.bone_{w},predicate=slf:has_vehicle]"))
        self.assertIn("Count: 24", S.cmd(f"execute at {S.player} if entity @e[tag=slf.mob_bone,predicate=slf:has_vehicle,distance=..24]"))
        S.wait_ticks(20); before = self.life(self.IT); S.as_player("tag @s add slf.was_priest"); S.cmd(f"damage @e[tag=slf.ls_axe,limit=1] 30 minecraft:player_attack by {S.player}"); S.wait_ticks(4); self.assertTrue(24 < before - self.life(self.IT) < 31, "it didn't feel it")
        S.wait_ticks(14); S.cmd(f"damage @e[tag=slf.ls_axe,limit=1] 200 minecraft:player_attack by {S.player}"); S.wait_ticks(30); self.assertIn("Count: 5", S.cmd("execute if entity @e[tag=slf.lich_shade]")); self.assertTrue(55 < before - self.life(self.IT) < 62, before - self.life(self.IT))
        # the last blow against any of them ends all of them, and counts for whoever struck it
        S.cmd("kill @e[type=item]"); self.set("slf.level", 50); self.set("slf.exp", 0); exp = 0; S.cmd(f"data modify entity {self.IT} Health set value 5f"); S.wait_ticks(10); S.cmd(f"damage @e[tag=slf.ls_sword,limit=1] 20 minecraft:player_attack by {S.player}"); S.wait_ticks(4)
        self.assertIn("passed", S.cmd('execute if entity @e[type=item,nbt={Item:{components:{"minecraft:item_model":"slf:grudge_bone_shard"}}}]'))
        self.assertFalse(self.has("tag=slf.lich_shade")); self.assertTrue(self.wait_for(lambda: not self.has("tag=slf.lich_part"), 5)); self.assertGreaterEqual((S.score("slf.exp", S.player) or 0) - exp, 1400)


class MudDigger(Base):
    """The Diremarsh area boss: dives and bursts out at its target, Phase 2 quake and launch, solo trophy."""
    DIG, MAIN = "@e[tag=slf.mud_digger,limit=1]", "@e[tag=slf.main_mud_digger,limit=1]"

    def height(self): return float(re.search(r"(-?[\d.]+)f", S.cmd(f"data get entity {self.MAIN} transformation.translation[1]").split("data:")[-1]).group(1))

    def tearDown(self):
        S.cmd("kill @e[tag=slf.mud_digger]"); S.wait_ticks(2); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect clear {S.player}")

    def spawn_near(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} resistance 60 4 true")
        S.as_player("execute positioned ^ ^ ^6 run function slf:mob/boss/mud_digger/spawn"); S.cmd("tag @e[tag=slf.boss_new] remove slf.boss_new"); S.wait_ticks(3)

    def test_stats_model_and_one_at_a_time(self):
        S.platform(); S.as_player("function slf:test/mob/boss_mud_digger"); S.wait_ticks(4)
        self.assertIn("Mud Digger Lv.25", S.cmd(f"data get entity {self.DIG} CustomName"))
        self.assertIn("is 400.0", S.cmd(f"attribute {self.DIG} minecraft:max_health base get"))
        self.assertIn("Count: 8", S.cmd("execute if entity @e[tag=slf.digger_part]"))
        S.as_player("function slf:mob/boss/mud_digger/spawn"); S.wait_ticks(2)
        self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.mud_digger]"))

    def test_walks_and_snaps_its_jaws(self):
        self.spawn_near(); seen = set(); S.as_player("tp @s ^ ^ ^-7")
        for _ in range(70):
            seen.add(S.score("slf.pose", self.MAIN))
            if {1, 2} <= seen: break
            S.wait_ticks(1)
        self.assertLessEqual({1, 2}, seen)                                                     # walking, biting

    def test_dives_then_bursts_out_at_its_target(self):
        self.spawn_near()
        self.assertTrue(self.wait_for(lambda: "passed" in S.cmd("execute if entity @e[tag=slf.mud_digger,tag=slf.dug]"), 10), "never dived")
        self.assertIn("1b", S.cmd(f"data get entity {self.DIG} Invulnerable"))                 # can't be hurt underground
        S.wait_ticks(20); self.assertLess(self.height(), -1.2)                                 # only the fin shows
        self.assertTrue(self.wait_for(lambda: "failed" in S.cmd("execute if entity @e[tag=slf.mud_digger,tag=slf.dug]"), 5), "never came back up")
        S.wait_ticks(30); self.assertGreater(self.height(), 1)
        # where it comes up: send it under again, move the player away, and make it burst out now; it must come up beside
        # its (solo) target. Measured straight away and horizontally: the burst throws the player and its bite knocks them back.
        S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/dive"); S.as_player("tp @s ~10 ~ ~"); S.wait_ticks(3)
        S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/warn"); S.wait_ticks(1)
        self.assertIn("passed", S.cmd(f"execute at {S.player} if entity @e[tag=slf.fx_digger_warn,distance=..4]"), "no ring where it will come up")
        S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/emerge")
        self.assertIn("passed", S.cmd(f"execute at {S.player} positioned ~-4 ~-12 ~-4 if entity @e[tag=slf.mud_digger,dx=8,dy=24,dz=8]"))

    def test_its_fin_comes_after_you_and_the_ring_can_be_left(self):
        self.spawn_near(); S.cmd(f"data merge entity {self.DIG} {{NoAI:1b}}"); S.cmd(f"scoreboard players set {self.DIG} slf.timer -100"); S.as_player("tp @s ^ ^ ^-6")      # 12 blocks away
        for f in ("dive", "stalk"): S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/{f}")
        S.wait_ticks(16); self.assertIn("passed", S.cmd(f"execute at {S.player} if entity @e[tag=slf.mud_digger,distance=..3.5]"), "it did not come closer")
        S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/warn"); S.as_player("tp @s ^ ^ ^-5"); S.cmd(f"effect clear {S.player}")
        S.cmd(f"execute as {self.DIG} at @s run function slf:mob/boss/mud_digger/emerge"); S.wait_ticks(3)
        self.assertNotIn("levitation", S.effects(), "hit outside the ring")
        S.wait_ticks(90); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.fx,tag=!slf.fx_snap]"), "effects stay behind")    # (a new bite is fine)

    def test_phase2_quake_paralyses_in_mud_and_launches(self):
        self.spawn_near(); S.as_player("fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:mud")
        S.cmd(f"data merge entity {self.DIG} {{Health:70f}}")
        self.assertTrue(self.wait_for(lambda: "slowness" in S.effects(), 5), "no quake paralysis while standing in mud")
        self.assertIn(S.effects().get("slowness"), (255, -1))   # amplifier 255 is saved as the signed byte -1
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.mud_digger,tag=slf.phase2]"))
        self.assertTrue(self.wait_for(lambda: "levitation" in S.effects(), 6), "the Phase 2 burst never launched the player")
        self.assertGreaterEqual(S.effects().get("levitation", 0), 24)

    def test_kill_reward_and_drops(self):
        self.grant("swordsman"); self.set("slf.level", 30); self.set("slf.exp", 0); self.set("slf.boss_gate", 0); S.cmd(f"clear {S.player}")
        self.spawn_near()
        out = S.as_player(f"damage {self.DIG} 100000 minecraft:player_attack by @s"); self.assertIn("Applied", out); S.wait_ticks(10)
        self.assertEqual(S.score("slf.exp"), 25 + 2 + 800)
        self.assertEqual(S.score("slf.boss_gate"), 0)
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:mud_digger_tooth"]'))
        self.assertEqual(S.score("slf.pose", self.MAIN), 7, "it does not fall over")
        S.wait_ticks(40); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.digger_part]"))
        S.cmd(f"clear {S.player}")

    TROPHY = 'execute if items entity {} container.* *[minecraft:item_model="slf:solo_killers_trophy"]'

    def kill_it(self):
        self.assertIn("Applied", S.as_player(f"damage {self.DIG} 100000 minecraft:player_attack by @s")); S.wait_ticks(45); S.cmd("kill @e[type=minecraft:item]")

    def test_beating_it_alone_wins_the_trophy_once(self):
        self.grant("swordsman"); self.set("slf.level", 30); S.cmd(f"clear {S.player}")
        # someone else was in the fight: no trophy
        self.spawn_near(); S.as_player(f"damage {self.DIG} 10 minecraft:player_attack by @s"); S.wait_ticks(2)
        self.assertEqual(S.score("slf.pid", "#digger"), S.score("slf.pid"))
        S.cmd("scoreboard players set #digger slf.pid 99999"); self.kill_it()
        self.assertEqual(S.score("slf.pid", "#digger"), -1); self.assertIn("failed", S.cmd(self.TROPHY.format(S.player))); self.assertNotIn("slf.solo_killer", S.tags())
        # alone
        self.spawn_near(); self.assertEqual(S.score("slf.pid", "#digger"), 0); self.kill_it()
        self.assertIn("Count: 1", S.cmd(self.TROPHY.format(S.player))); self.assertIn("slf.solo_killer", S.tags())
        self.assertIn("passed", S.cmd(f"execute if entity @a[name={S.player},team=slf.solo_killer]"))
        self.spawn_near(); self.kill_it(); self.assertIn("Count: 1", S.cmd(self.TROPHY.format(S.player)))              # once
        S.as_player("function slf:admin/reset_player"); self.assertIn("failed", S.cmd(f"execute if entity @a[name={S.player},team=slf.solo_killer]"))
        S.cmd(f"clear {S.player}")

    def test_being_hit_by_it_counts_as_fighting(self):
        self.spawn_near(); S.cmd("scoreboard players set #digger slf.pid 0")
        S.cmd(f"damage {S.player} 1 minecraft:mob_attack by {self.DIG}"); S.wait_ticks(2)
        self.assertEqual(S.score("slf.pid", "#digger"), S.score("slf.pid"))

class Mahni(Base):
    """Mahni currency: purses turn into Mahni on pickup; the balance shows on the status sheet."""

    def test_purses_turn_into_mahni(self):
        self.grant("swordsman"); self.set("slf.mahni", 0); S.cmd(f"clear {S.player}")
        for _ in range(3): S.as_player("function slf:give/mahni_purse")
        S.wait_ticks(4)
        self.assertEqual(S.score("slf.mahni"), 30)
        self.assertIn("failed", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:mahni_purse"]'))
        S.as_player("function slf:give/mahni_purse"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.mahni"), 40)                                # the pickup fires every time, not just once

    def test_status_sheet_and_reset(self):
        self.grant("swordsman"); self.set("slf.mahni", 123)
        text, _ = self.window("trigger slf.menu set 7")
        self.assertIn("Mahni123", plain(text))
        S.as_player("function slf:admin/reset_player"); self.assertEqual(S.score("slf.mahni"), 0)

    def test_monsters_drop_purses(self):
        S.platform(); self.grant("swordsman"); self.set("slf.mahni", 0); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode survival {S.player}")   # room to pick up
        S.as_player("execute positioned ^ ^ ^2 run function slf:mob/red_hat_goblin/spawn"); S.wait_ticks(3)
        S.as_player("damage @e[tag=slf.red_hat_goblin,limit=1,sort=nearest] 1000 minecraft:player_attack by @s"); S.wait_ticks(4)
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:mahni_purse"]'), "no purse dropped")
        S.as_player("tp @e[type=minecraft:item,distance=..16] @s"); S.wait_ticks(20)    # walk over the drops
        self.assertGreaterEqual(S.score("slf.mahni"), 10)
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.mob]"); S.cmd(f"clear {S.player}")

class Quests(Base):
    """Firstia NPCs and side quests: offers, accepting through the trigger, progress, hand-ins and rewards."""

    def setUp(self):
        super().setUp(); S.platform(); self.grant("swordsman"); S.cmd(f"clear {S.player}"); self.set("slf.level", 40)

    def tearDown(self):
        S.cmd("kill @e[tag=slf.npc]"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def talk(self, npc):
        S.cmd("kill @e[tag=slf.npc]"); S.as_player(f"execute positioned ^ ^ ^2 run function slf:npc/place/{npc}"); S.wait_ticks(2)
        return self.hear("function slf:npc/talk_nearest")

    def accept(self, n):
        S.as_player(f"trigger slf.quest set {n}"); S.wait_ticks(3)

    def has(self, item):
        return "passed" in S.cmd(f"execute if items entity {S.player} container.* {item}")

    def count(self, sel):
        m = re.search(r"Count: (\d+)", S.cmd(f"execute if entity @e[{sel}]")); return int(m[1]) if m else 0

    def yaw(self, npc): return float(re.search(r"\[(-?[\d.]+)f", S.cmd(f"data get entity @e[tag=slf.npc.{npc},limit=1] Rotation"))[1]) % 360

    def test_npc_is_a_safe_person_with_a_click_area(self):
        S.as_player("execute positioned ^ ^ ^2 run function slf:npc/place/elder"); S.wait_ticks(2)
        data = S.cmd("data get entity @e[tag=slf.npc.elder,limit=1]")
        for part in ("immovable: 1b", "Invulnerable: 1b", "Town Elder", "slf:entity/npc/elder", "slf:npc/elder_head"): self.assertIn(part, data)
        self.assertEqual(self.count("type=minecraft:interaction,tag=slf.npc_touch"), 1)
        S.wait_ticks(45); self.assertEqual(self.count("type=minecraft:interaction,tag=slf.npc_touch"), 1)      # not one more every second
        S.cmd("kill @e[tag=slf.npc]"); S.wait_ticks(25); self.assertEqual(self.count("tag=slf.npc_touch"), 0)  # and it goes with them

    def test_rabbits_of_rabituza(self):
        S.as_player("execute positioned ~ ~ ~40 run function slf:npc/body/emul"); S.as_player("execute positioned ~ ~ ~44 run function slf:npc/body/rabbit"); S.as_player("execute positioned ~4 ~ ~40 rotated 0 0 run function slf:npc/body/vysache")
        count = lambda: (self.count("tag=slf.npc_rabbit"), self.count("tag=slf.npc_part"), self.count("tag=slf.npc_touch"))
        S.wait_ticks(25); self.assertEqual(count(), (3, 6, 3)); S.wait_ticks(45); self.assertEqual(count(), (3, 6, 3))       # head, arm and name; head; head and name - and not more every second
        S.cmd("execute as @e[tag=slf.npc.emul] at @s run tp @s ~ ~ ~8"); S.wait_ticks(25); self.assertEqual(count(), (3, 6, 3))        # moved: the head comes along
        self.assertIn("passed", S.cmd("execute at @e[tag=slf.npc.emul] if entity @e[tag=slf.head.emul,distance=..1]"))
        S.cmd("kill @e[tag=slf.npc]"); S.wait_ticks(25); self.assertEqual(count(), (0, 0, 0))
        for npc, name in (("emul", "[Emul] "), ("vysache", "[Vysache] "), ("bilac", "[Bilac] "), ("rabbit", "[Rabituza Rabbit] ")): self.assertIn(name, " ".join(self.talk(npc)))

    def test_bilac_swings_her_mallet_for_a_visitor(self):
        arm = lambda: S.cmd("data get entity @e[tag=slf.arm.bilac,limit=1] transformation.left_rotation").split("data: ")[1]
        S.as_player("execute positioned ~ ~ ~12 run function slf:npc/body/bilac"); S.wait_ticks(25); rest = arm(); S.cmd("execute as @e[tag=slf.npc.bilac] at @s run tp @s ~ ~ ~-9"); seen = set()
        for _ in range(40): seen.add(arm()); S.wait_ticks(0)
        self.assertGreaterEqual(len(seen), 3, seen); S.wait_ticks(40); self.assertEqual(arm(), rest)

    def test_vysache_only_turns_his_head(self):
        S.as_player("execute positioned ~1.5 ~ ~-4 rotated 0 0 run function slf:npc/body/vysache"); S.as_player("execute positioned ~3 ~ ~ rotated 0 0 run function slf:npc/body/emul"); S.wait_ticks(8)
        head = lambda: float(re.search(r"\[(-?[\d.]+)f", S.cmd("data get entity @e[tag=slf.head.vysache,limit=1] Rotation"))[1])
        self.assertEqual(self.yaw("vysache"), 0); self.assertTrue(5 < abs((head() + 180) % 360 - 180) < 40, head()); self.assertAlmostEqual(self.yaw("emul"), 90, delta=3)
        S.cmd(f"execute at {S.player} run tp @e[tag=slf.npc.vysache] ~ ~ ~4"); S.wait_ticks(25); self.assertEqual((self.yaw("vysache"), head()), (0, 0))      # behind him: he looks ahead

    def test_old_villager_npcs_become_people(self):
        for who in ("garren", "elder", "guard_captain"): S.as_player('execute positioned ^ ^ ^12 run summon minecraft:villager ~ ~ ~ {Tags:["slf.npc","slf.npc.%s"],NoAI:1b,Invulnerable:1b,Rotation:[90f,0f]}' % who)
        S.as_player('execute positioned ^ ^ ^14 run summon minecraft:villager ~ ~ ~ {Tags:["slf.npc","slf.npc.daughter"],NoAI:1b,Invulnerable:1b,Age:-24000}'); S.cmd("scoreboard players set @e[tag=slf.npc.daughter] slf.pid 77")
        S.wait_ticks(30)
        self.assertEqual(self.count("type=minecraft:villager,tag=slf.npc"), 0)
        self.assertIn("has 77 ", S.cmd("scoreboard players get @e[type=minecraft:mannequin,tag=slf.npc.daughter,limit=1] slf.pid"))        # still part of that player's quest
        for who in ("garren", "elder", "guard_captain"): self.assertEqual((who, self.count(f"type=minecraft:mannequin,tag=slf.npc.{who}"), self.yaw(who)), (who, 1, 90))

    def test_they_look_at_you_and_back(self):
        S.as_player("execute positioned ~3 ~ ~ rotated 0 0 run function slf:npc/body/garren"); S.wait_ticks(6)
        self.assertAlmostEqual(self.yaw("garren"), 90, delta=8)                                                # west, to the player
        S.cmd(f"execute at {S.player} run tp @e[tag=slf.npc.garren] ~ ~ ~20"); S.wait_ticks(6)
        self.assertAlmostEqual((self.yaw("garren") + 180) % 360, 180, delta=1)

    def test_the_guards_of_thirdrema_stand_to_attention(self):
        S.as_player("execute positioned ~3 ~ ~ rotated 0 0 run function slf:npc/body/thirdrema_guard"); S.wait_ticks(8)      # their shoulders and skirt would turn without the body
        self.assertAlmostEqual((self.yaw("thirdrema_guard") + 180) % 360, 180, delta=1); self.assertIn("thirdrema_spear", S.cmd("data get entity @e[tag=slf.npc.thirdrema_guard,limit=1] equipment.mainhand"))

    def test_townsfolk_have_something_to_say(self):
        for who, name in (("townsman", "Townsman"), ("townswoman", "Townswoman"), ("town_guard", "Town Guard"), ("thirdrema_guard", "Thirdrema Guard"), ("merchant", "Merchant"), ("adventurer", "Adventurer"), ("child", "Child")):
            self.assertIn(f"[{name}]", " ".join(self.talk(who)))

    def test_a_pioneers_awakening(self):
        chat = self.talk("elder")
        self.assertTrue(any("A Pioneer's Awakening" in c for c in chat), chat[-4:])
        self.assertTrue(any(cmd == "/trigger slf.quest set 1" for _, cmd in S.bot.clicks_since(0)), "no [Accept] button")
        self.accept(1); self.assertEqual(S.score("slf.q.awaken"), 1)
        self.talk("alchemist"); self.assertEqual(S.score("slf.q.awaken"), 2)
        for _ in range(4): S.as_player("function slf:give/wild_herb")
        chat = self.talk("elder")
        self.assertTrue(any("You have 4" in c for c in chat), chat[-3:]); self.assertEqual(S.score("slf.q.awaken"), 2)   # not enough herbs
        S.as_player("function slf:give/wild_herb"); self.set("slf.exp", 0)
        chat = self.talk("elder")
        self.assertEqual(S.score("slf.q.awaken"), 3); self.assertEqual(S.score("slf.exp"), 50)
        self.assertFalse(self.has('*[minecraft:item_model="slf:wild_herb"]'))
        self.assertIn("Count: 3", S.cmd(f'execute if items entity {S.player} container.* minecraft:potion'))
        self.accept(1); self.assertEqual(S.score("slf.q.awaken"), 3)                       # a finished quest can't be taken again

    def test_clearing_the_outskirts_then_the_brute_threat(self):
        self.talk("guard_captain"); self.accept(3); self.assertEqual(S.score("slf.q.brute"), 0)   # brute needs the outskirts first
        self.accept(2); self.assertEqual(S.score("slf.q.outskirts"), 1)
        S.cmd(f"gamemode survival {S.player}")
        for i in range(5):
            S.cmd("scoreboard players set #spawn_lv slf.mob_level 3"); S.as_player("execute positioned ^ ^ ^3 run function slf:mob/goblin/spawn"); S.wait_ticks(2)
            S.as_player("damage @e[tag=slf.goblin,limit=1,sort=nearest] 1000 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertEqual(S.score("slf.q.goblins"), 5)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.talk("guard_captain")
        self.assertEqual((S.score("slf.q.outskirts"), S.score("slf.exp"), S.score("slf.mahni")), (2, 100, 20))
        self.assertTrue(self.has('*[minecraft:item_model="slf:iron_dagger"]'))
        chat = self.talk("guard_captain"); self.assertTrue(any("The Brute Threat" in c for c in chat), chat[-3:])
        self.accept(3); self.assertEqual(S.score("slf.q.brute"), 1)
        for i in range(2):
            S.cmd("scoreboard players set #spawn_lv slf.mob_level 10"); S.as_player("execute positioned ^ ^ ^3 run function slf:mob/orc/spawn"); S.wait_ticks(2)
            S.as_player("damage @e[tag=slf.orc,limit=1,sort=nearest] 1000 minecraft:player_attack by @s"); S.wait_ticks(3)
            S.cmd("kill @e[tag=slf.goblin]")
        self.assertEqual(S.score("slf.q.orcs"), 2)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.talk("guard_captain")
        self.assertEqual((S.score("slf.q.brute"), S.score("slf.exp"), S.score("slf.mahni")), (2, 150, 40))
        self.assertTrue(self.has("minecraft:leather_chestplate"))

    def test_kills_before_accepting_do_not_count(self):
        S.cmd(f"gamemode survival {S.player}"); S.as_player("execute positioned ^ ^ ^3 run function slf:mob/goblin/spawn"); S.wait_ticks(2)
        S.as_player("damage @e[tag=slf.goblin,limit=1,sort=nearest] 1000 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertEqual(S.score("slf.q.goblins"), 0)

    def test_quest_log_and_herbs_from_grass(self):
        text, _ = self.window("trigger slf.menu set 10")
        self.assertIn("No quests on", text)
        self.set("slf.q.outskirts", 1); self.set("slf.q.goblins", 3)
        text, _ = self.window("trigger slf.menu set 10")
        self.assertIn("Clearing the Outskirts", text); self.assertIn("3/5", text)
        S.cmd("kill @e[type=minecraft:item]")
        for i in range(60):                                    # 8% each: 60 grass blocks give none ~0.7% of the time
            S.as_player(f"setblock ~{i % 8 - 4} ~ ~{i // 8 + 2} minecraft:short_grass")
            S.as_player(f"setblock ~{i % 8 - 4} ~ ~{i // 8 + 2} minecraft:air destroy")
        S.wait_ticks(3)
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:wild_herb"]'))

class MainQuests(Base):
    """Firstia's main questline end to end: The Missing Herd (a per-player camp), The Serpent's Shadow, the Ravenous Snake
    quest and the Secondil delivery to Garren."""

    def setUp(self):
        super().setUp(); S.platform(); self.grant("swordsman"); S.cmd(f"clear {S.player}"); self.set("slf.level", 40)

    def tearDown(self):
        for tag in ("slf.npc", "slf.herd", "slf.raider", "slf.snake"): S.cmd(f"kill @e[tag={tag}]")
        S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def place(self, npc, offset):
        S.as_player(f"execute positioned ~{offset} ~ ~2 run function slf:npc/place/{npc}"); S.wait_ticks(2)

    def talk(self, selector):
        return self.hear(f"execute positioned as {selector} run function slf:npc/talk_nearest")

    def accept(self, n): S.as_player(f"trigger slf.quest set {n}"); S.wait_ticks(3)

    def test_the_whole_main_questline(self):
        FARMER, CAPT = "@e[tag=slf.npc.farmer,limit=1]", "@e[tag=slf.npc.guard_captain,limit=1]"
        self.place("farmer", -3); self.place("guard_captain", 3)
        chat = self.talk(FARMER); self.assertTrue(any("The Missing Herd" in c for c in chat), chat[-3:])
        self.accept(4); self.assertEqual(S.score("slf.q.herd"), 1); S.wait_ticks(5)
        # the camp is this player's own: daughter, three cows, three raiders
        pid = S.score("slf.pid"); self.assertGreaterEqual(pid, 1)
        self.assertIn(f"has {pid} ", S.cmd("scoreboard players get @e[tag=slf.npc.daughter,limit=1] slf.pid"))
        self.assertIn("Count: 3", S.cmd("execute if entity @e[tag=slf.herd]")); self.assertIn("Count: 3", S.cmd("execute if entity @e[tag=slf.raider]"))
        # she won't leave while her captors are about
        self.talk("@e[tag=slf.npc.daughter,limit=1]"); self.assertEqual(S.score("slf.q.daughter"), 0)
        S.cmd("kill @e[tag=slf.raider]"); S.wait_ticks(2)
        self.talk("@e[tag=slf.npc.daughter,limit=1]"); self.assertEqual(S.score("slf.q.daughter"), 1)
        self.assertIn("passed", S.cmd(f"execute at {FARMER} if entity @e[tag=slf.npc.daughter,distance=..3]"))   # she ran home
        # herd the cows home (teleported, standing in for leading them)
        chat = self.talk(FARMER); self.assertEqual(S.score("slf.q.herd"), 1)                              # cows still out there
        S.cmd(f"execute at {FARMER} run tp @e[tag=slf.herd] ~2 ~ ~"); S.wait_cycle(); S.wait_ticks(5)
        self.assertEqual(S.score("slf.q.cows"), 3)
        self.set("slf.exp", 0); self.set("slf.mahni", 0)
        chat = self.talk(FARMER)
        self.assertEqual((S.score("slf.q.herd"), S.score("slf.exp"), S.score("slf.mahni")), (2, 120, 30))
        self.assertIn("passed", S.cmd(f"execute if items entity {S.player} container.* minecraft:milk_bucket"))
        self.assertTrue(any("The Serpent's Shadow" in c for c in chat), chat[-3:])
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.npc.daughter]"))                       # scene cleaned up
        # The Serpent's Shadow -> the Guard Captain
        self.accept(5); self.assertEqual(S.score("slf.q.serpent"), 1)
        self.set("slf.exp", 0); chat = self.talk(CAPT)
        self.assertEqual((S.score("slf.q.serpent"), S.score("slf.exp")), (2, 50))
        self.assertTrue(any("Rampant Forest Guardian" in c for c in chat), chat[-3:])
        # The Rampant Forest Guardian: the snake appears, the player kills it, reports back
        self.accept(6); self.assertEqual(S.score("slf.q.guardian"), 1); S.wait_ticks(4)
        self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.snake]"))
        S.cmd(f"gamemode survival {S.player}")
        S.as_player("damage @e[tag=slf.snake,limit=1] 100000 minecraft:player_attack by @s"); S.wait_ticks(8)
        self.assertEqual(S.score("slf.q.snake"), 1)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.talk(CAPT)
        self.assertEqual((S.score("slf.q.guardian"), S.score("slf.exp"), S.score("slf.mahni")), (2, 300, 100))
        self.assertIn("passed", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:devourers_scale"]'))
        # Secondil Supply Delivery: the farmer's package to Garren
        chat = self.talk(FARMER); self.assertTrue(any("Secondil Supply Delivery" in c for c in chat), chat[-3:])
        self.accept(7); self.assertEqual(S.score("slf.q.delivery"), 1)
        self.assertIn("passed", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:beef_package"]'))
        self.place("garren", 0)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.talk("@e[tag=slf.npc.garren,limit=1]")
        self.assertEqual((S.score("slf.q.delivery"), S.score("slf.exp"), S.score("slf.mahni")), (2, 250, 50))
        self.assertIn("failed", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:beef_package"]'))
        self.assertIn("passed", S.cmd(f"execute if items entity {S.player} container.* minecraft:chainmail_chestplate"))

    def test_the_captain_still_gives_his_other_quests_while_the_snake_lives(self):
        CAPT = "@e[tag=slf.npc.guard_captain,limit=1]"; self.place("guard_captain", 3)
        for q, v in (("herd", 2), ("serpent", 2), ("guardian", 1)): self.set(f"slf.q.{q}", v)
        self.assertTrue(any("Clearing the Outskirts" in c for c in self.talk(CAPT))); self.accept(2); self.set("slf.q.goblins", 5); self.talk(CAPT); self.assertEqual(S.score("slf.q.outskirts"), 2)
        self.accept(3); self.set("slf.q.orcs", 2); self.talk(CAPT); self.assertEqual(S.score("slf.q.brute"), 2)
        self.assertTrue(any("still holds the bridge" in c for c in self.talk(CAPT)))

    def test_quests_out_of_order_are_refused(self):
        for n in (5, 6, 7): self.accept(n)
        self.assertEqual((S.score("slf.q.serpent"), S.score("slf.q.guardian"), S.score("slf.q.delivery")), (0, 0, 0))

    def test_each_player_gets_a_number(self):
        S.as_player("function slf:player/init_scores")
        self.assertGreaterEqual(S.score("slf.pid"), 1)

class Secondil(Base):
    """Secondil's NPCs, side quests and Mahni shops."""

    def setUp(self):
        super().setUp(); S.platform(); self.grant("swordsman"); S.cmd(f"clear {S.player}"); self.set("slf.level", 40); self.set("slf.exp", 0); self.set("slf.mahni", 0)

    def tearDown(self):
        for tag in ("slf.npc", "slf.sighting"): S.cmd(f"kill @e[tag={tag}]")
        S.cmd("time set 1000"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def place(self, npc, dx=0):
        S.as_player(f"execute positioned ~{dx} ~ ~2 run function slf:npc/place/{npc}"); S.wait_ticks(2)

    def talk(self, npc):
        return self.hear(f"execute positioned as @e[tag=slf.npc.{npc},limit=1] run function slf:npc/talk_nearest")

    def trig(self, obj, n): S.as_player(f"trigger {obj} set {n}"); S.wait_ticks(3)
    def has(self, item): return "passed" in S.cmd(f"execute if items entity {S.player} container.* {item}")

    def test_a_soft_bed_at_last(self):
        self.place("marrow"); self.talk("marrow"); self.trig("slf.quest", 8); self.assertEqual(S.score("slf.q.bed"), 1)
        S.cmd(f"advancement grant {S.player} only slf:quest/slept"); S.wait_ticks(3)     # what lying in a bed does
        self.assertEqual((S.score("slf.q.bed"), S.score("slf.exp")), (2, 75))
        self.assertIn("slf.secondil_spawn", S.tags()); self.assertTrue(self.has("minecraft:mushroom_stew"))
        S.cmd(f"advancement grant {S.player} only slf:quest/slept"); S.wait_ticks(3)
        self.assertEqual(S.score("slf.exp"), 75)                                         # sleeping again pays nothing

    def test_antidote_run(self):
        self.place("lysa", -2); self.place("marrow", 2)
        chat = self.talk("lysa"); self.assertTrue(any("Antidote Run" in c for c in chat), chat[-3:])
        self.trig("slf.quest", 9); self.assertEqual(S.score("slf.q.antidote"), 1)
        self.assertIn("Count: 3", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:antidote_bundle"]'))
        self.talk("marrow")
        self.assertEqual((S.score("slf.q.antidote"), S.score("slf.exp"), S.score("slf.mahni")), (2, 100, 30))
        self.assertIn("Count: 2", S.cmd(f"execute if items entity {S.player} container.* minecraft:honey_bottle"))

    def shop(self, name):
        """Open a shop's window: (its text, what its lit buttons say)."""
        text, buttons = self.window(f"function slf:shop/visit/{name}"); return text, [l for l, c in buttons if c != "trigger slf.shop set 100"]

    def buy(self, n):
        """Press Buy: the window's text afterwards."""
        S.as_player("scoreboard players enable @s slf.shop"); return self.window(f"trigger slf.shop set {n}")[0]

    def test_shops_take_mahni(self):
        self.place("lysa"); self.place("bartender", 2)
        text, buttons = self.shop("lysa"); self.assertIn("Mahni 0", text); self.assertIn("15 M", text); self.assertEqual(buttons, [])      # nothing they can afford
        self.assertIn("Not enough Mahni", self.buy(1)); self.assertFalse(self.has("minecraft:honey_bottle"))
        self.set("slf.mahni", 40); self.assertEqual(self.shop("lysa")[1], ["Buy: Antidote", "Buy: Basic Health Potion", "Buy: Holy Water"])
        text = self.buy(1); self.assertIn("You bought: Antidote.", text); self.assertIn("Mahni 25", text)
        self.assertEqual(S.score("slf.mahni"), 25); self.assertTrue(self.has("minecraft:honey_bottle"))
        self.assertNotIn("You bought", self.shop("lysa")[0])                                                    # said once
        self.buy(2); self.assertEqual(S.score("slf.mahni"), 5); self.assertTrue(self.has("minecraft:potion"))
        self.assertEqual(self.shop("bartender")[1], ["Buy: Secondil Stew"])
        self.buy(4); self.assertEqual(S.score("slf.mahni"), 0); self.assertTrue(self.has("minecraft:mushroom_stew"))
        S.cmd("kill @e[tag=slf.npc]"); self.set("slf.mahni", 100); self.assertIn("too far", self.buy(1)); self.assertEqual(S.score("slf.mahni"), 100)

    def test_the_alchemists_shop_in_firstia(self):
        """Potions and a shield before the snake, but never an antidote."""
        self.place("alchemist"); self.set("slf.q.awaken", 3); self.set("slf.mahni", 60); text, buttons = self.shop("alchemist"); self.assertEqual(buttons, ["Buy: Basic Health Potion", "Buy: Wood Shield"]); self.assertNotIn("Antidote", text)
        self.buy(40); self.assertEqual(S.score("slf.mahni"), 40); self.assertTrue(self.has("minecraft:potion")); self.buy(41); self.assertEqual(S.score("slf.mahni"), 5); self.assertTrue(self.has("minecraft:shield"))

    def test_garrens_shop_repairs_and_discount(self):
        wear = lambda slot: S.cmd(f'data get entity {S.player} equipment.{slot}.components."minecraft:damage"')
        self.place("garren"); self.set("slf.mahni", 500)
        self.talk("garren"); self.assertEqual(self.shop("garren"), ("", []))                                     # not a customer yet
        self.buy(6); self.assertEqual(S.score("slf.mahni"), 500); self.assertFalse(self.has("minecraft:iron_helmet"))
        S.as_player("tag @s add slf.garren_customer"); self.set("slf.q.delivery", 2)
        text, buttons = self.shop("garren"); self.assertIn("50 M", text); self.assertIn("Nothing to mend", text); self.assertFalse(any("Repair" in b for b in buttons), buttons)
        self.buy(6); self.assertEqual(S.score("slf.mahni"), 450); self.assertTrue(self.has("minecraft:iron_helmet"))
        self.buy(5); self.assertEqual(S.score("slf.mahni"), 450)                                                 # nothing to mend
        for slot, item in (("head", "iron_helmet[damage=100]"), ("chest", "iron_chestplate[damage=101]")): S.cmd(f"item replace entity {S.player} armor.{slot} with minecraft:{item}")
        text, buttons = self.shop("garren"); self.assertIn("21 M", text); self.assertIn("Repair: Armour Repair", buttons)      # 201 points of wear, 10 a Mahni, rounded up
        self.assertIn("Good as new", self.buy(5)); self.assertEqual(S.score("slf.mahni"), 429)
        for slot in ("head", "chest"): self.assertNotRegex(wear(slot), r": [1-9]")
        # Trusted of Garren (A Brother's Letter): 10% off everything, rounded up
        S.as_player("tag @s add slf.trusted_of_garren"); S.cmd(f"item replace entity {S.player} armor.head with minecraft:iron_helmet[damage=101]")
        text, _ = self.shop("garren"); self.assertIn("72 M", text); self.assertIn("10 M", text)
        self.buy(5); self.buy(7); self.assertEqual(S.score("slf.mahni"), 429 - 10 - 72); self.assertTrue(self.has("minecraft:iron_chestplate"))
        self.set("slf.mahni", 35); self.buy(9); self.assertEqual(S.score("slf.mahni"), 35); self.assertFalse(self.has("minecraft:iron_boots"))
        self.set("slf.mahni", 36); self.buy(9); self.assertEqual(S.score("slf.mahni"), 0); self.assertTrue(self.has("minecraft:iron_boots"))
        S.cmd("kill @e[tag=slf.npc]"); self.set("slf.mahni", 100); self.buy(6); self.assertEqual(S.score("slf.mahni"), 100)    # not from afar

    def test_the_forgemaster_sells_makes_and_raises(self):
        self.place("forgemaster"); self.set("slf.mahni", 1000); S.cmd(f"tag {S.player} remove slf.greeted_forgemaster")
        held = lambda path: S.cmd(f"data get entity {S.player} SelectedItem.components.{path}")
        ore = lambda **k: [S.as_player(f"function slf:give/{n}") for n, c in k.items() for _ in range(c)]
        left = lambda n: int((re.search(r"Count: (\d+)", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:{n}"]')) or [0, 0])[1])
        said = self.talk("forgemaster"); self.assertTrue(any("Diremarsh Waste" in c for c in said), said); self.assertTrue(any("finished" in c for c in self.talk("forgemaster")))
        # for Mahni
        text, buttons = self.shop("staffs"); self.assertIn("Buy: Fossil Rod", buttons); self.assertEqual(len([b for b in buttons if "Buy" in b]), 5)
        text, buttons = self.shop("forgemaster"); self.assertIn("60 M", text); self.assertEqual(len([b for b in buttons if "Buy" in b]), 4); self.assertTrue({"Forge", "Staffs and Shields", "Marsh Weapons"} <= set(buttons), buttons)
        self.assertIn("You bought: Iron Sword.", self.buy(10)); self.assertEqual(S.score("slf.mahni"), 940); self.assertTrue(self.has('minecraft:iron_sword[minecraft:item_model="slf:iron_sword"]'))
        # from ore: nothing is taken while something is missing
        text, buttons = self.shop("forge"); self.assertIn("0/5", text); self.assertEqual([b for b in buttons if "Make" in b or "Raise" in b], [])
        ore(gray_ore=4, marshcoffin_fossil=1); S.cmd(f"give {S.player} minecraft:raw_iron 5"); text = self.shop("forge")[0]; self.assertIn("4/5", text); self.assertIn("1/1", text)
        self.assertIn("don't have everything", self.buy(18)); self.assertEqual((left("gray_ore"), left("marshcoffin_fossil"), S.score("slf.mahni")), (4, 1, 940))
        ore(gray_ore=2); self.assertIn("Make: Two Marsh Daggers", self.shop("forge")[1]); self.assertIn("Done: Two Marsh Daggers.", self.buy(18))
        self.assertEqual((left("gray_ore"), left("marshcoffin_fossil"), left("marsh_dagger"), S.score("slf.mahni")), (1, 0, 2, 790))
        ore(gray_ore=1, silver_ore=6, marshcoffin_fossil=2); self.buy(19); self.buy(20)
        self.assertTrue(self.has("minecraft:diamond_pickaxe")); self.assertTrue(self.has("minecraft:netherite_pickaxe")); self.assertEqual((left("gray_ore"), left("silver_ore"), left("marshcoffin_fossil"), S.score("slf.mahni")), (0, 0, 0, 370))
        # raising what is in the hand, twice and no further
        S.cmd(f"clear {S.player}"); S.as_player("function slf:give/iron_hammer"); S.cmd(f'item modify entity {S.player} weapon.mainhand {{function:"minecraft:set_damage",damage:0.5}}')
        self.assertIn("15 M", self.shop("forge")[0]); ore(gray_ore=11, silver_ore=2)
        self.assertIn("Version 2", self.buy(17)); self.assertIn("Iron Hammer (Version 2)", held('"minecraft:item_name"')); self.assertIn(": 450", held('"minecraft:max_damage"')); self.assertNotRegex(held('"minecraft:damage"'), r": [1-9]")
        self.assertEqual((left("gray_ore"), left("silver_ore"), S.score("slf.mahni")), (6, 2, 290)); self.buy(17)
        self.assertIn("Version 3", held('"minecraft:item_name"')); self.assertIn(": 600", held('"minecraft:max_damage"')); self.assertEqual(held('"minecraft:attribute_modifiers"').count("slf:raised"), 1)
        self.assertIn(" 11.0", S.cmd(f"attribute {S.player} minecraft:attack_damage get"))                         # 1 of their own, 1 from Power Slash, 7 of the hammer, 2 for its versions
        self.assertEqual((left("gray_ore"), S.score("slf.mahni")), (0, 90)); self.assertIn("as good as he can make it", self.shop("forge")[0]); self.buy(17); self.assertEqual(S.score("slf.mahni"), 90)
        # mending
        S.cmd(f'item modify entity {S.player} weapon.mainhand {{function:"minecraft:set_components",components:{{"minecraft:damage":101}}}}'); self.assertIn("11 M", self.shop("forge")[0])
        self.assertIn("Good as new", self.buy(16)); self.assertEqual(S.score("slf.mahni"), 79); self.assertNotRegex(held('"minecraft:damage"'), r": [1-9]")
        S.cmd("kill @e[tag=slf.npc]"); self.assertIn("too far", self.buy(16))

    def test_the_forgemaster_makes_marsh_weapons(self):
        """A tab of its own: three from fossils, three from mud. They can be raised like his others, and the spear stays a real spear."""
        self.place("forgemaster"); self.set("slf.mahni", 1000); ore = lambda n, c: [S.as_player(f"function slf:give/{n}") for _ in range(c)]
        text, buttons = self.shop("marsh"); self.assertIn("0/1", text); self.assertIn("Forge", buttons); self.assertIn("Weapon Shop", buttons); self.assertEqual([b for b in buttons if "Make" in b], [])
        self.assertIn("don't have everything", self.buy(21)); ore("gray_ore", 12); ore("marshcoffin_fossil", 3)
        for item, name in ((21, "Fossil Nail Dagger"), (22, "Fossil Tail Sword"), (23, "Fossil Spine Spear")):
            self.assertIn(f"Make: {name}", self.shop("marsh")[1]); self.assertIn(f"Done: {name}.", self.buy(item))
        self.assertEqual(S.score("slf.mahni"), 610); self.assertFalse(self.has('*[minecraft:item_model="slf:gray_ore"]')); self.assertFalse(self.has('*[minecraft:item_model="slf:marshcoffin_fossil"]'))
        self.assertTrue(self.has('minecraft:iron_spear[minecraft:item_model="slf:fossil_spine_spear",minecraft:kinetic_weapon]'))
        S.cmd(f"clear {S.player}"); S.as_player("function slf:give/fossil_spine_spear"); ore("gray_ore", 5); self.assertIn("Version 2", self.buy(17))
        self.assertIn(": 210", S.cmd(f'data get entity {S.player} SelectedItem.components."minecraft:max_damage"'))
        text = S.cmd(f'data get entity {S.player} SelectedItem.components."minecraft:lore"'); self.assertIn('"+6"', text); self.assertIn('"210"', text)       # the tooltip says so too
        S.cmd(f"clear {S.player}"); self.set("slf.mahni", 1000); ore("gray_ore", 9); ore("stone", 12); ore("mud_frog_skin", 4)
        for item, name in ((27, "Mire Straight Sword"), (28, "Bog Spear"), (29, "Mudclod Stone Hammer")): self.assertIn(f"Done: {name}.", self.buy(item))
        self.assertEqual(S.score("slf.mahni"), 640); self.assertFalse(self.has('*[minecraft:item_model="slf:stone_lump"]')); self.assertFalse(self.has("minecraft:book")); S.cmd("kill @e[tag=slf.npc]")

    def test_bilac_makes_gear_and_ascends_daggers(self):
        """Her smithy opens once her quest is done. Marsh Daggers have to be Version 3, raised by the forgemaster."""
        give = lambda n, c=1: [S.as_player(f"function slf:give/{n}") for _ in range(c)]; model = lambda n: self.has(f'*[minecraft:item_model="slf:{n}"]')
        self.place("bilac"); self.set("slf.mahni", 5000); self.set("slf.q.horn", 0)
        self.assertEqual(self.shop("bilac")[1], []); self.set("slf.q.horn", 2)
        text, buttons = self.shop("bilac"); self.assertIn("0/2", text); self.assertIn("Gear from the Deep", buttons); self.assertEqual([b for b in buttons if "Make" in b or "Ascend" in b], [])
        give("silver_ore", 17); give("gray_ore", 6); give("rabbit_neckband", 2); give("mud_digger_tooth", 2); give("digger_hide"); give("ravenous_fang"); give("python_white_hair", 2); give("lycagons_fang"); give("marshcoffin_fossil", 2)
        for item, name in ((30, "Vorpal Sledge"), (31, "Giant-Killing Skewer"), (32, "Super Cat-Teaser Lv.100"), (34, "Darkhelm Spear Zanbaralia")): self.assertIn(f"Done: {name}.", self.buy(item))
        self.assertEqual(S.score("slf.mahni"), 3600); self.assertFalse(model("mud_digger_tooth")); self.assertFalse(model("lycagons_fang"))
        # two daggers, but one is only Version 2: nothing is taken
        S.cmd(f"clear {S.player}"); S.as_player("function slf:give/marsh_dagger"); give("silver_ore", 10); give("gray_ore", 22); give("marshcoffin_fossil"); S.cmd("kill @e[tag=slf.npc]"); self.place("forgemaster")
        self.assertIn("Version 2", self.buy(17)); self.assertIn("Version 3", self.buy(17)); S.cmd(f"item replace entity {S.player} container.9 from entity {S.player} container.0"); S.cmd(f"item replace entity {S.player} container.0 from entity {S.player} container.1")
        S.cmd(f"item replace entity {S.player} container.1 with minecraft:air"); self.assertIn("Version 2", self.buy(17)); S.cmd("kill @e[tag=slf.npc]"); self.place("bilac")
        self.assertIn("1/2", self.shop("bilac")[0]); self.assertIn("don't have everything", self.buy(33)); self.assertTrue(model("marsh_dagger"))
        S.cmd(f"item replace entity {S.player} container.0 from entity {S.player} container.9"); self.assertIn("Ascend: Two Ducusram", self.shop("bilac")[1]); self.assertIn("Done: Two Ducusram.", self.buy(33))
        self.assertTrue(model("ducusram")); self.assertFalse(model("marsh_dagger"))
        # from the deep sea
        S.cmd(f"clear {S.player}"); self.set("slf.mahni", 3000); give("silver_ore", 15); give("flamehair_fin", 8); give("mirror_bone", 2)
        for item, name in ((35, "Blue Predator"), (36, "Dis Pater"), (37, "Lacedaemon Helm"), (38, "Lacedaemon Girdle")): self.assertIn(f"Done: {name}.", self.buy(item))
        self.assertEqual(S.score("slf.mahni"), 550); self.assertFalse(self.has("minecraft:paper")); S.cmd("kill @e[tag=slf.npc]"); self.assertIn("too far", self.buy(35))

    def test_new_drops_and_starting_gear(self):
        """What Bilac works with comes from the Colossi, a Rust Saber from a goblin now and then, and a Mercenary starts with Twinblades."""
        loot = lambda table: S.as_player(f"loot give @s loot slf:{table}"); model = lambda n: self.has(f'*[minecraft:item_model="slf:{n}"]')
        loot("ctarnidd_drops"); loot("boss/lycagon"); self.assertTrue(all(model(n) for n in ("flamehair_fin", "mirror_bone", "lycagons_fang")))
        S.cmd(f"clear {S.player}"); S.as_player("function slf:admin/reset_player"); S.wait_ticks(2); S.as_player("function slf:class/grant/mercenary"); held = S.cmd(f"data get entity {S.player} Inventory")
        self.assertEqual(held.count("Mercenary Twinblade"), 2, held); self.assertNotIn("minecraft:shield", held)

    def test_marsh_dagger_spares_itself_after_a_critical_hit(self):
        wear = lambda: int((re.search(r": (\d+)$", S.cmd(f'data get entity {S.player} SelectedItem.components."minecraft:damage"').strip()) or [0, 0])[1])
        S.as_player("function slf:give/marsh_dagger"); S.cmd(f'item modify entity {S.player} weapon.mainhand {{function:"minecraft:set_components",components:{{"minecraft:damage":50}}}}')
        S.cmd(f"scoreboard players reset {S.player} slf.marsh_t"); S.cmd(f"scoreboard players set {S.player} slf.marsh_n 0")
        for _ in range(4): S.as_player("function slf:mob/marsh_dagger/hit")
        self.assertEqual(wear(), 50)                                                                             # standing: an ordinary hit
        S.as_player("execute store result score #now slf.tmp run time query gametime"); S.as_player("function slf:mob/marsh_dagger/critical")
        for _ in range(4): S.as_player("function slf:mob/marsh_dagger/hit")
        self.assertEqual(wear(), 48)                                                                             # every second point comes back

    def test_the_night_watch(self):
        self.place("halvor"); self.talk("halvor"); self.trig("slf.quest", 10); self.assertEqual(S.score("slf.q.watch"), 1)
        S.cmd("time set 1000"); S.wait_cycle(); S.wait_cycle(); self.assertEqual(S.score("slf.q.watch_t"), 0)   # daytime: no watch
        S.cmd("time set 18000"); self.set("slf.q.watch_t", 9); S.wait_cycle(); S.wait_ticks(5)
        self.assertIn("Count: 2", S.cmd("execute if entity @e[tag=slf.sighting]"))                       # the red hoods appear
        # hitting one spoils the watch
        S.cmd(f"gamemode survival {S.player}")
        S.as_player("damage @e[tag=slf.sighting,limit=1,sort=nearest] 1 minecraft:player_attack by @s"); S.wait_ticks(4)
        self.assertEqual(S.score("slf.q.watch"), 1); self.assertLessEqual(S.score("slf.q.watch_t"), 2)   # the watch started over
        S.cmd(f"gamemode creative {S.player}"); S.cmd("kill @e[tag=slf.red_hat_goblin]")
        self.set("slf.q.watch_t", 44); S.wait_cycle(); S.wait_ticks(5); self.assertEqual(S.score("slf.q.watch"), 2)
        self.set("slf.exp", 0); self.talk("halvor")
        self.assertEqual((S.score("slf.q.watch"), S.score("slf.exp"), S.score("slf.mahni")), (3, 125, 40))
        self.assertIn("slf.garren_quest_unlocked", S.tags()); self.assertTrue(self.has("minecraft:leather_chestplate"))

    def test_bar_talk(self):
        self.place("borric", -2); self.place("bartender", 2)
        self.talk("borric"); self.trig("slf.quest", 11)
        stories = [c for _ in range(3) for c in self.talk("borric")]
        self.assertTrue(any("humming" in c for c in stories), stories)
        self.assertEqual(S.score("slf.q.bar"), 4)
        self.talk("bartender"); self.trig("slf.quest", 13); self.assertEqual(S.score("slf.q.bar"), 4)   # the wrong answer
        self.talk("bartender"); self.trig("slf.quest", 12)
        self.assertEqual((S.score("slf.q.bar"), S.score("slf.exp"), S.score("slf.mahni")), (5, 60, 20))
        self.assertTrue(self.has("minecraft:potion"))

    def test_emuls_book(self):
        self.place("emul"); said = self.talk("emul"); self.assertTrue(any("[Every Magician Needs a Book]" in c for c in said), said); self.trig("slf.quest", 20); self.assertEqual(S.score("slf.q.book"), 1)
        for item in ("lapis_lazuli 8", "carrot 16"): S.cmd(f"give {S.player} minecraft:{item}")
        S.as_player("function slf:give/quad_beetle_shell"); self.talk("emul")                                    # a book underneath, but not for her
        self.assertEqual(S.score("slf.q.book"), 1); self.assertTrue(self.has("minecraft:carrot"))
        S.cmd(f"give {S.player} minecraft:book"); self.talk("emul")
        self.assertEqual((S.score("slf.q.book"), S.score("slf.exp"), S.score("slf.mahni")), (2, 120, 40)); self.assertTrue(self.has("minecraft:potion"))
        self.assertFalse(self.has("minecraft:carrot")); self.assertFalse(self.has("minecraft:lapis_lazuli")); self.assertTrue(self.has("minecraft:book[minecraft:custom_model_data]")); self.assertFalse(self.has("minecraft:book[!minecraft:custom_model_data]"))
        self.assertIn("jump_boost", S.cmd(f"data get entity {S.player} active_effects")); S.cmd(f"effect clear {S.player}")
        said = self.talk("emul"); self.assertFalse(any("Every Magician" in c for c in said), said)                 # small talk again

    def test_vysaches_someone_stronger(self):
        def beat(level):
            self.set("slf.level", level); S.as_player("execute positioned ^ ^ ^3 run summon minecraft:enderman ~ ~ ~ {NoAI:1b,Tags:[\"slf.t_elite\"]}"); S.wait_ticks(3)
            S.as_player("damage @e[tag=slf.t_elite,limit=1] 1000 minecraft:player_attack by @s"); S.wait_ticks(5)
        self.place("vysache", 0); beat(1); self.assertEqual(S.score("slf.q.soul"), 0)                              # before the quest: doesn't count
        self.talk("vysache"); self.trig("slf.quest", 21); self.assertEqual(S.score("slf.q.soul"), 1)
        beat(21); self.assertEqual(S.score("slf.q.soul"), 1); self.assertTrue(any("scared you" in c for c in self.talk("vysache")))      # level 40: only 19 above
        beat(20); self.assertEqual(S.score("slf.q.soul"), 2)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.set("slf.sp_points", 0); self.talk("vysache")
        self.assertEqual([S.score(f"slf.{k}") for k in ("q.soul", "exp", "mahni", "sp_points")], [3, 300, 100, 10])
        self.assertTrue(self.has('minecraft:iron_sword[minecraft:item_model="slf:vorpal_chopper"]')); self.talk("vysache"); self.assertEqual(S.score("slf.exp"), 300)

    def test_bilacs_helm(self):
        self.place("bilac"); self.talk("bilac"); self.trig("slf.quest", 22); self.assertEqual(S.score("slf.q.horn"), 1)
        S.as_player("function slf:give/mud_digger_tooth"); S.as_player("function slf:give/digger_hide"); S.cmd(f"give {S.player} minecraft:iron_ingot 7")
        self.assertTrue(any("half a helmet" in c for c in self.talk("bilac"))); self.assertTrue(self.has("minecraft:iron_ingot"))
        S.cmd(f"give {S.player} minecraft:iron_ingot 3"); self.set("slf.exp", 0); self.talk("bilac")
        self.assertEqual((S.score("slf.q.horn"), S.score("slf.exp")), (2, 300)); self.assertTrue(self.has("minecraft:iron_helmet")); self.assertFalse(self.has("minecraft:paper"))
        self.assertIn("2 matching", S.cmd(f"clear {S.player} minecraft:iron_ingot 0"))

class Building(Base):
    """The building blocks (tools/gen_blocks.py) and ready-made buildings (tools/gen_buildings.py)."""
    def is_ours(self, block, at): return "passed" in S.cmd(f"execute if block {at[0]} {at[1]} {at[2]} {blocks.block(block, sum(at) % 2)}")
    def count(self, sel): m = re.search(r"Count: (\d+)", S.cmd(f"execute if entity @e[{sel}]")); return int(m[1]) if m else 0
    def spot(self): return [math.floor(float(v)) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]

    def test_blocks_side_by_side_stay_as_they_are_and_drop_themselves(self):
        x, y, z = self.spot(); y += 6; put = {}
        for i, b in enumerate(blocks.BLOCKS):
            for d in range(8): at = (x + i % 8 * 2 + d % 2, y + i // 8 * 2 + d // 2 % 2, z + 6 + d // 4); put[at] = b; S.cmd(f"execute positioned {at[0]} {at[1]} {at[2]} run function slf:block/set/{b}")
        try:
            S.wait_ticks(4); self.assertEqual([(b, at) for at, b in put.items() if not self.is_ours(b, at)], [])
            for at, b in list(put.items())[::8]: self.assertIn(f"[{blocks.BLOCKS[b][0]}]", S.cmd(f"loot spawn {x} {y} {z} mine {at[0]} {at[1]} {at[2]} minecraft:iron_axe"))
        finally: S.cmd(f"fill {x} {y} {z + 6} {x + 15} {y + 9} {z + 7} minecraft:air"); S.cmd("kill @e[type=minecraft:item]")

    def test_the_item_becomes_the_block(self):
        x, y, z = self.spot(); at = (x, y + 1, z + 3); S.cmd(f"tp {S.player} {x}.5 {y} {z}.5 0 0"); S.wait_ticks(3); S.cmd(f"setblock {at[0]} {at[1]} {at[2]} minecraft:petrified_oak_slab[type=double]")
        try: S.as_player("function slf:block/placed/paper_window"); S.wait_ticks(2); self.assertTrue(self.is_ours("paper_window", at))
        finally: S.cmd(f"setblock {at[0]} {at[1]} {at[2]} minecraft:air")

    def test_buildings_in_every_direction(self):
        x, y, z = self.spot(); y += 20
        ways = {0: ((1, 0), (0, 1)), 90: ((0, 1), (-1, 0)), 180: ((-1, 0), (0, -1)), -90: ((0, -1), (1, 0))}
        for i, bid in enumerate(buildings.BUILDINGS):
            yaw = list(ways)[i % 4]; left, ahead = ways[yaw]; ox, oz = x + i % 2 + 3 * ahead[0], z + 3 * ahead[1]; plan = buildings.BUILDINGS[bid]()
            S.cmd(f"execute as {S.player} positioned {x + i % 2}.5 {y} {z}.5 rotated {yaw} 0 run tp @s ~ ~ ~ ~ ~"); S.as_player(f"function slf:build/{bid}"); S.wait_ticks(2)
            wrong = [p for p, b in plan.b.items() if b in blocks.BLOCKS and not self.is_ours(b, (ox + p[0] * left[0] + p[2] * ahead[0], y + p[1], oz + p[0] * left[1] + p[2] * ahead[1]))]
            self.assertEqual((bid, wrong), (bid, [])); self.assertEqual((self.count("tag=slf.building"), self.count("tag=slf.build_part")), (1, 1 if plan.els else 0), bid)
            S.as_player("function slf:build/remove"); S.wait_ticks(2); self.assertEqual((self.count("tag=slf.building"), self.count("tag=slf.build_part")), (0, 0), bid)
            a, b = plan.box[:3], plan.box[3:]; at = lambda p: f"{ox + p[0] * left[0] + p[2] * ahead[0]} {y + p[1]} {oz + p[0] * left[1] + p[2] * ahead[1]}"; S.cmd(f"fill {at((a[0], -1, a[2]))} {at((b[0], -1, b[2]))} minecraft:air")


class Palace(Base):
    """The palace on the giant tree (tools/gen_palace.py), at the live server's view distance of 3 chunks: it has to load its own ground."""
    is_ours, count = Building.is_ours, Building.count

    def test_it_grows_and_goes_in_two_directions(self):
        import gen_palace as P
        P.plan(); mine = [(tuple(int(v) for v in q + P.LO), P.names[P.V[tuple(q)]]) for q in P.np.argwhere(P.V > 0)]; ours = [m for m in mine if m[1] in blocks.BLOCKS][::23]; hung = [m for m in mine if "ladder" in m[1] or "lantern" in m[1]]
        for yaw, left, ahead, x0 in ((0, (1, 0), (0, 1), 600), (90, (0, 1), (-1, 0), 1000)):
            S.cmd(f"tp {S.player} {x0}.5 -60 600.5 {yaw} 0"); S.wait_ticks(20); S.as_player("function slf:build/palace/start"); S.wait_ticks(20)
            self.assertTrue(self.wait_for(lambda: self.count("tag=slf.palace,tag=!slf.palace_new"), 90), "never finished"); self.assertIn("No force loaded", S.cmd("forceload query"))
            ox, oz = [math.floor(x0 + 57 * ahead[0]), 600 + 57 * ahead[1]]; off = (ox - 60 + oz) % 2; ox, oz = ox + off * ahead[0], oz + off * ahead[1]; at = lambda p: (ox + p[0] * left[0] + p[2] * ahead[0], p[1] - 60, oz + p[0] * left[1] + p[2] * ahead[1])
            S.cmd(f"tp {S.player} {ox}.5 -12 {oz}.5"); S.wait_ticks(40)
            here = lambda p: "passed" in S.cmd("execute if loaded {} {} {}".format(*at(p)))
            self.assertEqual([(p, b) for p, b in ours if here(p) and not self.is_ours(b, at(p))], []); self.assertGreater(sum(here(p) for p, _ in ours), 100)
            self.assertEqual([(p, b) for p, b in hung if "passed" not in S.cmd("execute if block {} {} {} {}".format(*at(p), b.split("[")[0]))], [], "fell off")
            self.assertEqual([self.count(f"tag={t}") for t in ("slf.palace_part", "slf.npc.vysache", "slf.npc.emul", "slf.npc.bilac", "slf.npc_rabbit")], [5, 1, 1, 1, 7]); self.assertIn("passed", S.cmd(f"execute if biome {ox} -10 {oz} slf:rabituza"))
            S.as_player("function slf:build/palace/remove"); self.assertTrue(self.wait_for(lambda: not self.count("tag=slf.palace"), 60)); S.wait_ticks(25)
            self.assertEqual([self.count(f"tag={t}") for t in ("slf.palace_part", "slf.npc", "slf.palace_load")], [0, 0, 0]); self.assertEqual([p for p, _ in ours + hung if here(p) and "passed" not in S.cmd("execute if block {} {} {} minecraft:air".format(*at(p)))], [])
            self.assertIn("No force loaded", S.cmd("forceload query")); self.assertIn("passed", S.cmd(f"execute if block {ox} -61 {oz} minecraft:grass_block"))


class TestWorld(Base):
    """The full test world (tools/gen_test_world.py), at a view distance of 3 chunks: built, walked by its signs' places, and taken away."""
    count = Building.count

    def test_it_is_built_and_goes(self):
        import gen_test_world as W
        x, z = 1801, 1800; Y = 150                  # (in open air: underground, gravel falls from the ceiling onto the goblins)
        S.cmd(f"tp {S.player} {x}.5 {Y} {z}.5 0 0"); S.wait_ticks(20); S.as_player("function slf:test/world/build")
        done = lambda: S.score("slf.timer", "#palace_want") == 0             # (the palace is out of sight from here)
        self.assertTrue(self.wait_for(done, 90), "never finished"); self.assertEqual(self.count("tag=slf.world,tag=!slf.world_new"), 1); self.assertIn("No force loaded", S.cmd("forceload query"))
        want = dict(almiraj=1, goblin_chief=1, goblin=3, red_hat_goblin=1, orc=1, vorpal_bunny=2, mud_frog=1, ground_sheep=1, quad_beetle=1, empire_bee_worker=1, empire_bee_hunter=1, empire_bee_queen=1, general_dullahan=1, wyvern_zombie=1, crystal_scorpion=1, golden_scorpion=1)                     # (the Orc brings two goblins)
        self.assertEqual({k: self.count(f"tag=slf.showcase_mob,tag=slf.{k}") for k in want}, want); self.assertEqual({k: self.count(f"tag=slf.showcase_mob,type=minecraft:{k}") for _, k in W.show.TIER_MOBS} | {"zombie": 1}, {k: 1 for _, k in W.show.TIER_MOBS})
        self.assertTrue(self.wait_for(lambda: self.count("type=minecraft:armor_stand,tag=slf.showcase") == len(W.show.SETS), 20), "armour stands")
        S.as_player("function slf:test/world/build"); self.assertEqual(self.count("tag=slf.world"), 1, "a second one on top of the first")
        for a, b, (dx, dy, dz, yaw) in W.TOUR:                    # room to stand, and a floor within a block or two
            S.cmd(f"tp {S.player} {x + dx}.5 {Y + dy} {z + dz}.5"); S.wait_ticks(30); free = lambda y: "passed" in S.cmd(f"execute if block {x + dx} {y} {z + dz} #minecraft:replaceable")
            self.assertTrue(self.wait_for(lambda: "passed" in S.cmd(f"execute if loaded {x + dx} {Y + dy} {z + dz}"), 20)); self.assertEqual([free(Y + dy), free(Y + dy + 1), free(Y + dy - 1)], [True, True, False], (a, b))
        S.cmd(f"tp {S.player} {x}.5 {Y + 20} {z + 62}.5"); self.assertTrue(self.wait_for(lambda: self.count("tag=slf.building") == len(W.STREET), 20))
        S.cmd(f"tp {S.player} {x}.5 {Y} {z}.5"); S.wait_ticks(20); S.as_player("function slf:test/world/remove"); self.assertGreater(S.score("slf.timer", "#palace_want"), 0); self.assertTrue(self.wait_for(done, 90)); self.assertEqual(self.count("tag=slf.world"), 0)
        for dz, spots in ((0, (0, -20, 30)), (62, (30, 71, 98)), (-90, (-90, -49))):
            S.cmd(f"tp {S.player} {x}.5 {Y} {z + dz}.5"); S.wait_ticks(60)
            self.assertEqual([t for t in ("slf.building", "slf.build_part", "slf.world_part", "slf.showcase", "slf.npc", "slf.showcase_mob", "slf.palace", "slf.palace_part") if self.count(f"tag={t}")], [])
            if dz == 0: self.assertIn("passed", S.cmd(f"execute if block {x + W.show.WING} {Y - 1} {z} minecraft:grass_block"), "the armour wing is still there")
            self.assertEqual([b for b in spots if "passed" not in S.cmd(f"execute if block {x} {Y - 1} {z + b} minecraft:grass_block")], [])
        self.assertIn("No force loaded", S.cmd("forceload query"))


class SerpentSpear(Base):
    """The Ravenous Serpent Spear: Garren makes it from the Ravenous Snake's materials, and it poisons what it hits."""
    SPEAR = 'minecraft:iron_spear[minecraft:item_model="slf:ravenous_serpent_spear"]'

    def setUp(self):
        super().setUp(); S.platform(); S.cmd(f"clear {S.player}"); S.cmd(f"tag {S.player} remove slf.spear_offered")

    def tearDown(self):
        S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.npc]"); S.cmd("kill @e[type=minecraft:item]")
        S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def hit(self, kind):
        """One hit with the spear's enchantment. The test bot can't jab: a 26.2 client jabs with a spear by a 'stab'
        player action, which the server ignores from the bot. So the hit is a sword carrying the same enchantment, and
        the spear's own jab was checked in the real client (tests/live/client)."""
        S.cmd(f"gamemode survival {S.player}"); S.cmd(f"clear {S.player}"); S.as_player("function slf:give/ravenous_serpent_spear")
        self.assertIn('"slf:serpent_venom": 1', S.cmd(f"data get entity {S.player} SelectedItem.components"))
        S.cmd(f'item replace entity {S.player} weapon.mainhand with minecraft:iron_sword[minecraft:enchantments={{"slf:serpent_venom":1}}]')
        S.as_player(f'summon minecraft:{kind} ~1.5 ~ ~ {{NoAI:1b,Tags:["slf.test"],PersistenceRequired:1b,attributes:[{{id:"minecraft:max_health",base:200}}],Health:200f}}')
        S.wait_ticks(6); target = S.entity_uuid(f"@e[type=minecraft:{kind},tag=slf.test,limit=1]")
        S.bot.attack(target); S.wait_ticks(4)
        return f"@e[type=minecraft:{kind},tag=slf.test,limit=1]"

    def health(self, sel): return float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {sel} Health")).group(1))

    def test_poisons_the_living(self):
        pig = self.hit("pig")
        self.assertIn("minecraft:poison", S.cmd(f"data get entity {pig} active_effects"))

    def test_venom_on_the_undead(self):
        """Vanilla poison does nothing to zombies (SLF's goblins, orcs and Redcaps): the pack's own venom hurts them."""
        zombie = self.hit("zombie")
        self.assertNotIn("poison", S.cmd(f"data get entity {zombie} active_effects"))
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.test,scores={slf.venom=1..}]"))
        before = self.health(zombie); S.wait_cycle(); S.wait_cycle(); S.wait_cycle()
        self.assertLess(self.health(zombie), before - 1.5, "the venom did no damage over time")

    def test_garren_makes_it(self):
        S.as_player("execute positioned ~-2 ~ ~2 run function slf:npc/place/garren"); S.wait_ticks(2)
        talk = lambda: self.hear("execute positioned as @e[tag=slf.npc.garren,limit=1] run function slf:npc/talk_nearest")
        S.as_player("function slf:give/ravenous_fang"); self.set("slf.mahni", 0)
        chat = talk(); self.assertTrue(any("Ravenous Snake's fang" in c for c in chat), chat[-3:])   # says what it takes, once
        chat = talk(); self.assertFalse(any("Ravenous Snake's fang" in c for c in chat), chat[-3:])
        S.as_player("function slf:give/devourers_scale"); S.as_player("function slf:give/devourers_scale")
        S.as_player("function slf:give/python_white_hair"); self.set("slf.mahni", 130)
        chat = talk(); self.assertTrue(any("Ravenous Serpent Spear" in c for c in chat), chat[-3:])
        self.assertIn("passed", S.cmd(f"execute if items entity {S.player} container.* {self.SPEAR}"))
        self.assertIn("failed", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:item_model="slf:ravenous_fang"]'))
        self.assertEqual(S.score("slf.mahni"), 30)

class GarrensQuests(Base):
    """Garren's questline: The Iron Pickaxe, Splitblade Set, The Missing Miner, Red Hoods in the Reeds, Path to Thirdrema."""

    def setUp(self):
        super().setUp(); S.platform(); self.grant("swordsman"); S.cmd(f"clear {S.player}"); self.set("slf.level", 30)
        S.as_player("execute positioned ~-2 ~ ~2 run function slf:npc/place/garren"); S.as_player("execute positioned ~2 ~ ~2 run function slf:npc/place/halvor"); S.wait_ticks(2)

    def tearDown(self):
        for tag in ("slf.npc", "slf.camp_redcap", "slf.patrol", "slf.reeds_camp", "slf.miner_site", "slf.mud_digger"): S.cmd(f"kill @e[tag={tag}]")
        S.cmd("kill @e[type=minecraft:item]"); S.cmd("time set 1000"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def talk(self, npc):
        return self.hear(f"execute positioned as @e[tag=slf.npc.{npc},limit=1] run function slf:npc/talk_nearest")

    def accept(self, n): S.as_player(f"trigger slf.quest set {n}"); S.wait_ticks(3)
    def has(self, item): return "passed" in S.cmd(f"execute if items entity {S.player} container.* {item}")
    def money(self): self.set("slf.exp", 0); self.set("slf.mahni", 0)

    def test_iron_pickaxe_and_splitblade(self):
        self.set("slf.q.delivery", 2)
        chat = self.talk("garren"); self.assertTrue(any("The Iron Pickaxe" in c for c in chat), chat[-3:])
        self.accept(14); self.assertEqual(S.score("slf.q.pickaxe"), 1); self.assertTrue(self.has("minecraft:iron_pickaxe"))
        S.cmd(f"give {S.player} minecraft:raw_iron 3"); self.talk("garren"); self.assertEqual(S.score("slf.q.pickaxe"), 1)
        S.cmd(f"give {S.player} minecraft:raw_iron 1"); S.as_player("function slf:give/gray_ore"); self.money(); self.talk("garren")
        self.assertEqual((S.score("slf.q.pickaxe"), S.score("slf.exp"), S.score("slf.mahni")), (2, 200, 75))
        self.assertTrue(self.has("minecraft:iron_leggings")); self.assertFalse(self.has("minecraft:raw_iron"))
        self.talk("garren"); self.accept(15); self.assertEqual(S.score("slf.q.splitblade"), 1)
        for _ in range(4): S.as_player("function slf:give/mud_frog_skin")
        self.money(); self.talk("garren")
        self.assertEqual((S.score("slf.q.splitblade"), S.score("slf.exp"), S.score("slf.mahni")), (2, 250, 50))
        for piece in ("mask", "chest", "pants", "boots"):
            self.assertTrue(self.has(f'*[minecraft:custom_model_data={{strings:["slf.{piece}_splitblade"]}}]'), piece)

    def test_missing_miner(self):
        self.set("slf.q.pickaxe", 2); self.set("slf.q.splitblade", 2)
        self.talk("garren"); self.accept(16); self.assertEqual(S.score("slf.q.miner"), 1)
        self.assertIn("passed", S.cmd("execute if entity @e[tag=slf.miner_site]"))
        self.assertIn("passed", S.cmd('execute if items entity @e[type=minecraft:item] contents *[minecraft:item_model="slf:tomic_journal"]'))
        S.as_player("function slf:give/tomic_journal"); S.wait_ticks(3)                   # picking it up
        self.assertEqual(S.score("slf.q.miner"), 2)
        self.money(); chat = self.talk("garren")
        self.assertEqual((S.score("slf.q.miner"), S.score("slf.exp"), S.score("slf.mahni")), (3, 300, 100))
        self.assertTrue(any("Red Hoods in the Reeds" in c for c in chat), chat[-3:])
        self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.miner_site]"))

    def test_red_hoods_in_the_reeds(self):
        self.set("slf.q.miner", 3); self.accept(17); self.assertEqual(S.score("slf.q.reeds"), 1)
        self.talk("halvor"); self.assertEqual(S.score("slf.q.reeds"), 1)                 # no journal on them
        S.as_player("function slf:give/tomic_journal"); S.wait_ticks(2); self.talk("halvor"); self.assertEqual(S.score("slf.q.reeds"), 2)
        S.cmd("time set 1000"); self.talk("halvor"); self.assertEqual(S.score("slf.q.reeds"), 2)   # not by day
        S.cmd("time set 18000"); self.talk("halvor")
        self.assertEqual((S.score("slf.q.reeds"), S.score("slf.q.wave")), (3, 1))
        self.assertIn("Count: 3", S.cmd("execute if entity @e[tag=slf.camp_redcap]")); self.assertIn("Count: 2", S.cmd("execute if entity @e[tag=slf.patrol]"))
        S.cmd("kill @e[tag=slf.camp_redcap]"); S.wait_cycle(); S.wait_ticks(5)
        self.assertEqual(S.score("slf.q.wave"), 2); self.assertIn("Count: 4", S.cmd("execute if entity @e[tag=slf.camp_redcap]"))
        S.cmd("kill @e[tag=slf.camp_redcap]"); S.wait_cycle(); S.wait_ticks(5)
        self.assertEqual(S.score("slf.q.wave"), 3)
        self.assertIn("passed", S.cmd("execute if items entity @e[type=minecraft:item] contents minecraft:black_banner"))
        S.cmd(f"execute as {S.player} run loot give @s loot slf:quest/sigil_banner"); self.money(); self.talk("halvor")
        self.assertEqual((S.score("slf.q.reeds"), S.score("slf.exp"), S.score("slf.mahni")), (4, 400, 125))
        self.assertTrue(self.has("minecraft:iron_axe")); self.assertTrue(self.has("minecraft:black_banner"))

    def test_path_to_thirdrema(self):
        self.set("slf.q.reeds", 4)
        chat = self.talk("garren"); self.assertTrue(any("Path to Thirdrema" in c for c in chat), chat[-3:])
        self.accept(18); self.assertEqual(S.score("slf.q.thirdrema"), 1)
        self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.mud_digger]"))
        S.cmd(f"gamemode survival {S.player}"); S.as_player("damage @e[tag=slf.mud_digger,limit=1] 100000 minecraft:player_attack by @s"); S.wait_ticks(8)
        self.assertEqual(S.score("slf.q.thirdrema"), 2)
        self.money(); self.talk("garren")
        self.assertEqual((S.score("slf.q.thirdrema"), S.score("slf.exp"), S.score("slf.mahni")), (3, 500, 200))
        self.assertTrue(self.has('*[minecraft:item_model="slf:plated_vambraces"]')); self.assertIn("slf.thirdrema_unlocked", S.tags())

class OreVeins(Base):
    """The ore veins (tools/gen_ore.py): dug out, empty, back again. The digging itself takes a real client, so here the block goes and the game's count of it goes up."""
    VEIN = "@e[type=minecraft:item_display,tag=slf.vein,limit=1]"

    def setUp(self):
        super().setUp(); S.platform(); S.cmd(f"clear {S.player}"); S.cmd("kill @e[tag=slf.vein]"); S.cmd("kill @e[type=minecraft:item]"); S.cmd(f"gamemode survival {S.player}")

    def tearDown(self):
        S.as_player("function slf:ore/remove"); S.cmd("kill @e[tag=slf.vein]"); S.cmd("kill @e[type=minecraft:item]"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def place(self, kind): S.as_player(f"execute positioned ~2 ~ ~ run function slf:ore/place/{kind}"); S.wait_ticks(2)
    def rock(self): return "passed" in S.as_player("execute if block ~2 ~ ~ minecraft:reinforced_deepslate")
    def full(self): return "passed" in S.cmd("execute if entity @e[tag=slf.vein,tag=slf.vein_full]")
    def dropped(self, item): return "passed" in S.cmd(f"execute if items entity @e[type=minecraft:item] contents {item}")
    def got(self, item): return self.dropped(item) or "passed" in S.cmd(f"execute if items entity {S.player} container.* {item}")

    def dig(self, tool):
        S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:{tool}"); S.as_player("setblock ~2 ~ ~ air"); self.set("slf.vein_use", 1); S.wait_ticks(3)

    def test_gray_ore_runs_dry_and_grows_back(self):
        self.place("gray"); self.assertTrue(self.rock() and self.full())
        self.dig("stone_pickaxe"); self.assertFalse(self.rock() or self.full())
        self.assertTrue(self.got('minecraft:raw_iron[minecraft:item_model="slf:gray_ore"]')); self.assertTrue(self.got('minecraft:cobblestone[minecraft:item_model="slf:stone_lump"]'))
        S.wait_cycle(); S.wait_cycle(); self.assertFalse(self.rock())                                                  # not yet
        left = S.score("slf.vein_at", self.VEIN) - int(re.search(r"(\d+)\D*$", S.cmd("time query gametime")).group(1)); self.assertTrue(11800 < left <= 12000, left)
        S.cmd(f"scoreboard players remove {self.VEIN} slf.vein_at 6100"); S.wait_cycle(); S.wait_ticks(3)
        self.assertIn("gray_growing", S.cmd(f"data get entity {self.VEIN} item")); self.assertFalse(self.rock())        # half way
        S.cmd(f"scoreboard players remove {self.VEIN} slf.vein_at 6100"); S.wait_cycle(); S.wait_ticks(3)
        self.assertTrue(self.rock() and self.full()); self.assertIn("gray_full", S.cmd(f"data get entity {self.VEIN} item"))

    def test_the_right_pickaxe(self):
        for kind, bad, good, ore in (("gray", "stick", "wooden_pickaxe", "gray_ore"), ("silver", "stone_pickaxe", "iron_pickaxe", "silver_ore"), ("fossil", "stone_pickaxe", "diamond_pickaxe", "marshcoffin_fossil")):
            with self.subTest(kind):
                S.cmd(f"clear {S.player}"); S.cmd("kill @e[type=minecraft:item]"); self.place(kind)
                self.dig(bad); self.assertTrue(self.rock() and self.full()); self.assertFalse(self.dropped("*"))
                self.dig(good); self.assertFalse(self.rock() or self.full()); self.assertTrue(self.got(f'*[minecraft:item_model="slf:{ore}"]'))

    def test_our_own_pickaxes(self):
        for name in ("garrens", "reinforced", "silver", "marshcoffin"):
            for kind in ("gray", "silver", "fossil"):
                with self.subTest(f"{name} on {kind}"):
                    S.cmd(f"clear {S.player}"); S.cmd("kill @e[type=minecraft:item]"); self.place(kind); S.as_player(f"function slf:give/{name}_pickaxe")
                    S.cmd(f"item replace entity {S.player} weapon.mainhand from entity {S.player} hotbar.0"); S.as_player("setblock ~2 ~ ~ air"); self.set("slf.vein_use", 1); S.wait_ticks(3)
                    self.assertFalse(self.rock() or self.full())

    def test_only_mining_empties_it(self):
        """Blown up, taken in creative or never there (a map may hold just the entity): the rock comes back."""
        self.place("silver"); S.as_player("setblock ~2 ~ ~ air"); S.wait_cycle(); S.wait_ticks(3); self.assertTrue(self.rock() and self.full()); self.assertFalse(self.dropped("*"))

    def test_waits_for_whoever_stands_there(self):
        self.place("gray"); self.dig("iron_pickaxe"); S.as_player("tp @s ~2 ~ ~"); S.cmd(f"scoreboard players set {self.VEIN} slf.vein_at 0"); S.wait_cycle(); S.wait_ticks(3); self.assertFalse(self.full())
        S.as_player("tp @s ~-2 ~ ~"); S.wait_cycle(); S.wait_ticks(3); self.assertTrue(self.full())

    def test_quicker_next_to_one_and_removed(self):
        speed = lambda: "slf:vein" in S.cmd(f"data get entity {S.player} attributes")
        self.place("gray"); S.wait_cycle(); S.wait_ticks(3); self.assertTrue(speed())
        S.as_player("function slf:ore/remove"); S.wait_cycle(); S.wait_ticks(3); self.assertFalse(speed() or self.rock()); self.assertIn("failed", S.cmd("execute if entity @e[tag=slf.vein]"))


class Wanderer(Base):
    """The Wanderer's Path: origin choice, traits, the Dream Penalty, Firstia's closed gates, First Survivor, Fellow Survivor
    and A Brother's Letter."""

    def setUp(self):
        super().setUp(); S.platform(); S.cmd(f"clear {S.player}")
        S.cmd("data remove storage slf:world forest"); S.cmd("data remove storage slf:world firstia")

    def tearDown(self):
        S.cmd("kill @e[tag=slf.npc]"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def talk(self, npc):
        return self.hear(f"execute positioned as @e[tag=slf.npc.{npc},limit=1] run function slf:npc/talk_nearest")

    def place(self, npc, dx=0): S.as_player(f"execute positioned ~{dx} ~ ~2 run function slf:npc/place/{npc}"); S.wait_ticks(2)
    def origin(self, n): S.as_player(f"trigger slf.origin set {n}"); S.wait_ticks(3)

    def test_choosing_wanderer_needs_the_warning_and_gives_the_traits(self):
        S.as_player("function slf:wanderer/origin_menu"); S.wait_ticks(2)
        mark = S.bot.mark(); self.origin(2)
        self.assertTrue(any("DREAM PENALTY" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark)[-2:])
        self.assertNotIn("slf.wanderer", S.tags())                                              # the warning alone changes nothing
        self.origin(3)
        tags = S.tags(); self.assertIn("slf.wanderer", tags); self.assertIn("slf.wandering", tags)
        self.assertIn("is 2", S.cmd(f"attribute {S.player} minecraft:luck modifier value get slf:wanderer_luck"))
        self.assertIn("-0.1", S.cmd(f"attribute {S.player} minecraft:armor modifier value get slf:wanderer_defense"))
        self.origin(1); self.assertNotIn("slf.citizen", S.tags())                              # no changing your mind
        S.as_player("function slf:admin/reset_player")

    def test_citizen(self):
        S.as_player("function slf:wanderer/origin_menu"); self.origin(1)
        self.assertIn("slf.citizen", S.tags()); self.assertNotIn("slf.wanderer", S.tags())

    def test_the_dream_penalty(self):
        self.grant("swordsman"); S.as_player("function slf:wanderer/become_wanderer"); S.wait_ticks(3)
        for obj, v in (("slf.level", 20), ("slf.exp", 900), ("slf.mahni", 300), ("slf.sp_points", 7), ("slf.stat.str", 10)): self.set(obj, v)
        S.cmd(f"gamemode survival {S.player}"); mark = S.bot.mark()
        S.cmd(f"kill {S.player}"); S.wait_ticks(20)
        self.assertEqual([S.score(o) for o in ("slf.level", "slf.exp", "slf.mahni", "slf.sp_points", "slf.stat.str")], [1, 0, 0, 0, 0])
        tags = S.tags(); self.assertIn("slf.dreamt", tags); self.assertNotIn("slf.wandering", tags); self.assertIn("slf.was_swordsman", tags)
        self.assertTrue(any("only a dream" in c for c in S.bot.chat_since(mark)), S.bot.chat_since(mark)[-3:])
        # a second death is an ordinary death
        self.set("slf.level", 5); S.cmd(f"kill {S.player}"); S.wait_ticks(20); self.assertEqual(S.score("slf.level"), 5)
        S.as_player("function slf:admin/reset_player")

    def test_citizens_do_not_dream(self):
        self.grant("swordsman"); self.set("slf.level", 20); S.cmd(f"gamemode survival {S.player}")
        S.cmd(f"kill {S.player}"); S.wait_ticks(20); self.assertEqual(S.score("slf.level"), 20)

    def test_firstia_turns_wanderers_away(self):
        self.grant("swordsman"); S.as_player("function slf:wanderer/become_wanderer"); S.wait_ticks(2)
        S.cmd(f"tp {S.player} {HOME}"); S.platform(); self.place("guard_captain")
        chat = self.talk("guard_captain")
        self.assertTrue(any("Halt" in c for c in chat), chat); self.assertFalse(any("Clearing the Outskirts" in c for c in chat))
        S.as_player("function slf:admin/reset_player")

    def test_first_survivor_fellow_survivor_and_the_letter(self):
        self.grant("swordsman"); self.set("slf.level", 40)   # (the next level needs 5000 EXP): rewards are read before any level-up
        S.as_player("function slf:wanderer/become_wanderer"); S.wait_ticks(2)
        S.cmd(f"tp {S.player} {HOME}"); S.platform()
        S.as_player("function slf:mob/area_boss_kill"); self.assertIn("slf.slew_snake", S.tags())   # what killing the snake does
        self.set("slf.q.bed", 1); S.cmd(f"advancement grant {S.player} only slf:quest/slept"); S.wait_ticks(3)
        tags = S.tags(); self.assertIn("slf.first_survivor", tags); self.assertNotIn("slf.wandering", tags)
        self.place("garren", -2); self.place("farmer", 2)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); chat = self.talk("garren")
        self.assertEqual((S.score("slf.q.delivery"), S.score("slf.exp"), S.score("slf.mahni")), (2, 150, 75))
        self.assertIn("slf.fellow_survivor", S.tags())
        chat = self.talk("farmer"); self.assertTrue(any("met my brother" in c for c in chat), chat[-3:])
        S.as_player("trigger slf.quest set 19"); S.wait_ticks(3); self.assertEqual(S.score("slf.q.letter"), 1)
        self.set("slf.exp", 0); self.set("slf.mahni", 0); self.talk("garren")
        self.assertEqual((S.score("slf.q.letter"), S.score("slf.exp"), S.score("slf.mahni")), (2, 250, 100))
        self.assertIn("slf.trusted_of_garren", S.tags()); self.assertIn("passed", S.cmd(f"execute if items entity {S.player} container.* minecraft:bread"))
        S.as_player("function slf:admin/reset_player")

class Diremarsh(Base):
    """The marsh's walking state and the Splitblade set's slash resistance."""

    def tearDown(self):
        S.as_player("function slf:marsh/free"); S.cmd("kill @e[tag=slf.mob]"); S.cmd(f"clear {S.player}"); S.cmd(f"gamemode creative {S.player}")

    def health(self): return float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {S.player} Health")).group(1))

    def test_walking_state_in_the_marsh_and_solid_ground(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 slf:diremarsh")
        S.as_player("fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:mud"); S.wait_ticks(10)
        self.assertIn("slf.in_marsh", S.tags())
        self.assertIn("-0.4", S.cmd(f"attribute {S.player} minecraft:movement_speed modifier value get slf:marsh_walk"))
        self.assertIn("-0.4", S.cmd(f"attribute {S.player} minecraft:jump_strength modifier value get slf:marsh_jump"))
        S.as_player("fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:stone"); S.wait_ticks(10)                  # a rock outcrop
        self.assertNotIn("slf.in_marsh", S.tags())
        self.assertNotIn("-0.4", S.cmd(f"attribute {S.player} minecraft:movement_speed modifier value get slf:marsh_walk"))
        S.as_player("fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:mud"); S.wait_ticks(10); self.assertIn("slf.in_marsh", S.tags())
        S.cmd(f"gamemode creative {S.player}"); S.wait_ticks(10); self.assertNotIn("slf.in_marsh", S.tags())   # not in creative
        S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")

    def test_outside_the_marsh_mud_is_just_mud(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}"); S.as_player("fillbiome ~-8 190 ~-8 ~8 210 ~8 minecraft:plains")
        S.as_player("fill ~-2 ~-1 ~-2 ~2 ~-1 ~2 minecraft:mud"); S.wait_ticks(10)
        self.assertNotIn("slf.in_marsh", S.tags())

    def test_splitblade_resists_slashes(self):
        S.platform(); S.cmd(f"gamemode survival {S.player}")
        S.as_player("execute positioned ^ ^ ^3 run function slf:mob/red_hat_goblin/spawn"); S.wait_ticks(2)
        S.cmd("execute as @e[tag=slf.red_hat_goblin] run data merge entity @s {NoAI:1b}")
        def hit():
            S.cmd(f"effect give {S.player} instant_health 1 10 true"); S.wait_ticks(4)
            S.cmd(f"damage {S.player} 8 minecraft:mob_attack by @e[tag=slf.red_hat_goblin,limit=1]"); S.wait_ticks(6)
            return self.health()
        bare = hit()
        S.cmd(f"clear {S.player}")
        ench = 'minecraft:enchantments={"slf:splitblade":1}'
        for slot, base in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots")):
            S.cmd(f"item replace entity {S.player} armor.{slot} with minecraft:leather_{base}[{ench}]")
        full = hit()
        S.cmd(f"clear {S.player}")
        for slot, base in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots")):
            S.cmd(f"item replace entity {S.player} armor.{slot} with minecraft:leather_{base}")
        plain = hit()
        self.assertGreaterEqual(full - plain, 2, (bare, full, plain))                               # the full set takes about half off a blade's hit


class AreaBanners(Base):
    """slf:area/*: towns marked in the world, regions by biome, a banner once per entry."""

    def tearDown(self):
        S.cmd("kill @e[type=minecraft:marker,tag=slf.area]")
        S.as_player("fillbiome ~-12 190 ~-12 ~12 210 ~12 minecraft:plains")

    def area(self): S.wait_ticks(14); return S.score("slf.area")

    def test_a_towns_centre_stays_loaded(self):
        S.as_player("function slf:area/set/secondil"); S.wait_ticks(15); self.assertIn("is marked for force loading", S.cmd(f"execute at {S.player} run forceload query ~ ~"))
        S.as_player("function slf:area/remove/secondil"); S.wait_ticks(15); self.assertNotIn("is marked", S.cmd(f"execute at {S.player} run forceload query ~ ~"))

    def test_town_banner_shows_once_and_releases(self):
        S.platform(); S.as_player("fillbiome ~-12 190 ~-12 ~12 210 ~12 minecraft:plains")
        x, _, z = [int(float(v)) for v in re.findall(r"(-?[\d.]+)d", S.cmd(f"data get entity {S.player} Pos"))]
        at = lambda dx: S.cmd(f"tp {S.player} {x + dx}.5 200 {z}.5")   # noqa: E731  (same height as the marker)
        self.assertEqual(self.area(), 0)
        S.as_player("forceload add ~ ~"); self.addCleanup(S.cmd, "forceload remove all")                    # the town is wider than this server's 3 chunks of view
        S.as_player("function slf:area/set/firstia")
        self.assertEqual(self.area(), 1)
        self.assertEqual(S.score("slf.area_last"), 1, "entering Firstia showed no banner")
        shown = S.score("slf.area_time")
        at(96)                                                # past the radius (80) and the hold (8)
        self.assertEqual(self.area(), 0)
        at(0)                                                 # back within the cooldown: no second banner
        self.assertEqual(self.area(), 1)
        self.assertEqual(S.score("slf.area_time"), shown, "the banner showed again within the cooldown")
        at(84)                                                # inside radius + hold: still in town
        self.assertEqual(self.area(), 1)
        at(0)

    def test_region_banner_from_biome(self):
        S.platform(); S.as_player("fillbiome ~-12 190 ~-12 ~12 210 ~12 slf:diremarsh")
        self.assertEqual(self.area(), 5)                      # the Diremarsh
        self.assertEqual(S.score("slf.area_last"), 5)
        S.as_player("fillbiome ~-12 190 ~-12 ~12 210 ~12 minecraft:birch_forest")
        self.assertEqual(self.area(), 4)                      # the Rampant Forest (any forest)

    def test_town_wins_over_region(self):
        S.platform(); S.as_player("fillbiome ~-12 190 ~-12 ~12 210 ~12 minecraft:swamp")
        S.as_player("function slf:area/set/secondil")
        self.assertEqual(self.area(), 2)

    def test_banners_and_admin_functions_run(self):
        for fn in ("area/banner/firstia", "area/banner/secondil", "area/banner/thirdrema", "area/banner/rampant_forest", "area/banner/diremarsh",
                   "area/set/firstia", "area/remove/firstia"):
            out = S.as_player(f"function slf:{fn}")
            self.assertNotIn("Unknown", out, fn)
            self.assertNotIn("rror", out, fn)
class HoloUI(Base):
    """slf:player/hud, slf:ui/*: the player HUD, its redraws and notices (what the screen shows is checked offline by
    tests/test_ui.py; here: that the commands, macros and storage work on a real server)."""

    def setUp(self):
        super().setUp()
        S.cmd(f"effect give {S.player} minecraft:instant_health 1 20 true"); S.wait_ticks(2)   # full health: earlier tests can leave the player hurt

    def tearDown(self):
        S.cmd(f"gamemode creative {S.player}"); S.cmd(f"effect clear {S.player}")

    def bars(self): return S.cmd("data get storage slf:hud bars")

    @staticmethod
    def has(out, ch): return ch in out or ch.encode("unicode_escape").decode() in out   # raw or escaped in SNBT

    def test_bars_build_for_a_survival_player(self):
        self.grant("swordsman"); S.cmd(f"gamemode survival {S.player}")
        S.wait_cycle()                          # the mana pool is set by the once-a-second stats update
        S.as_player("function slf:player/hud")
        out = self.bars()
        for font in ("over", "health", "stamina", "mana", "level", "exp"): self.assertIn(f"slf:player_hud/{font}", out)
        self.assertNotIn("slf:player_hud/shield", out, "a shield without armour")
        fills = S.cmd("data get storage slf:hud f")
        for key in ("hp", "gold", "stm", "mp", "exp"): self.assertIn(f"{key}: ", fills)
        S.cmd(f"item replace entity {S.player} armor.chest with minecraft:iron_chestplate"); S.wait_cycle(); self.assertIn("slf:player_hud/shield", self.bars()); S.cmd(f"item replace entity {S.player} armor.chest with minecraft:air")
        S.as_player("tag @s remove slf.class_chosen"); S.as_player("function slf:ui/bars"); out = self.bars(); S.as_player("tag @s add slf.class_chosen")
        self.assertIn("slf:player_hud/stamina", out); self.assertNotIn("slf:player_hud/mana", out, "MP without a class"); self.assertNotIn("slf:player_hud/level", out)
        self.assertEqual(S.score("slf.ui.hp_drawn"), 20)
        self.assertNotIn("rror", S.cmd("data get storage slf:hud a"))

    def test_no_bars_in_creative(self):
        S.cmd(f"gamemode creative {S.player}"); S.as_player("function slf:player/hud")
        self.assertNotIn("slf:player_hud", self.bars())

    def test_bars_redraw_when_hurt_and_tint_when_poisoned(self):
        self.grant("swordsman"); S.cmd(f"gamemode survival {S.player}"); S.wait_cycle()
        S.cmd(f"damage {S.player} 4 minecraft:generic"); S.wait_ticks(3)
        self.assertEqual(S.score("slf.ui.hp_drawn"), 16, "the bars did not redraw right after the hit")
        S.cmd(f"effect give {S.player} minecraft:poison 5 0"); S.wait_cycle()
        self.assertIn('hpt: "poisoned"', S.cmd("data get storage slf:hud a"))
        S.cmd(f"effect clear {S.player}")

    def test_the_pills_are_under_the_compass_and_can_be_turned_off(self):
        self.grant("swordsman"); self.set("slf.level", 7); self.set("slf.exp", 3); self.set("slf.mahni", 4321); S.wait_cycle(); S.wait_ticks(5)
        n = S.score("slf.pid"); bar = lambda b: S.cmd(f"bossbar get slf:{b}_{n} players")
        self.assertIn("4321", S.cmd("bossbar list")); self.assertIn(S.player, bar("pills")); self.assertIn(S.player, bar("guide")); self.assertEqual(S.score("slf.g_bars"), 3)
        S.as_player("tag @s add slf.hud_off"); S.wait_cycle(); S.wait_ticks(5)
        self.assertNotIn(S.player, bar("pills")); self.assertIn(S.player, bar("guide"))
        S.as_player("tag @s remove slf.hud_off"); S.wait_cycle(); S.wait_ticks(5); self.assertIn(S.player, bar("pills"))

    def test_notice_shows_for_a_few_seconds(self):
        self.grant("swordsman")
        S.as_player("function slf:ui/notice/orcs")
        self.assertEqual((S.score("slf.notice"), S.score("slf.notice_t")), (2, 3))
        S.wait_ticks(90)
        self.assertEqual(S.score("slf.notice_t"), 0, "the notice never went away")

    def test_hud_functions_report_no_errors(self):
        for fn in ("player/hud", "ui/bars", "ui/second", "ui/notice/mahni", "ui/notice/watch_away"):
            out = S.as_player(f"function slf:{fn}")
            self.assertNotIn("rror", out, fn); self.assertNotIn("Unknown", out, fn)


class MobPanels(Base):
    """slf:ui/panel/*: a hit mob gets a Holo plate (a text_display riding it) with its name and HP, for a few seconds."""

    def setUp(self):
        super().setUp(); S.cmd("time set 18000"); self.addCleanup(S.cmd, "time set 1000")   # by day a zombie may burn: less HP, and hits ignored

    def tearDown(self):
        S.cmd("kill @e[tag=slf.test]"); S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[type=minecraft:text_display,tag=slf.ui.panel]")

    def panel_text(self, mob):
        return S.cmd(f"execute as {mob} on passengers if entity @s[tag=slf.ui.panel] run data get entity @s text")

    def test_hit_zombie_gets_a_panel_that_follows_hp_and_goes_away(self):
        S.platform()
        S.as_player('summon minecraft:zombie ~3 ~ ~ {NoAI:1b,PersistenceRequired:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
        z = "@n[type=minecraft:zombie,tag=slf.test]"
        self.assertIn("Applied", S.as_player(f"damage {z} 5 minecraft:player_attack by @s")); S.wait_ticks(3)
        self.assertIn("slf.ui.has_panel", S.cmd(f"tag {z} list"))
        text = self.panel_text(z)
        self.assertIn("entity.minecraft.zombie", text)
        self.assertIn("15/20", text)
        S.wait_ticks(12)                                                                   # past the hurt cooldown
        S.as_player(f"damage {z} 6 minecraft:player_attack by @s"); S.wait_ticks(3)        # (zombies have armor)
        health = float(re.search(r"([\d.]+)f", S.cmd(f"data get entity {z} Health")).group(1))
        self.assertIn(f"{math.ceil(health)}/20", self.panel_text(z))
        self.assertIn("panel_fill", S.cmd("data get storage slf:ui p") + "panel_fill")      # storage in use
        S.wait_ticks(20 * 6 + 10)                                                          # 5 s after the last hit
        self.assertNotIn("slf.ui.has_panel", S.cmd(f"tag {z} list"))
        self.assertIn("No entity", S.cmd("data get entity @n[type=minecraft:text_display,tag=slf.ui.panel] text"))

    def test_slf_mob_shows_its_level_name_and_hides_the_floating_name_meanwhile(self):
        S.platform(); S.as_player("function slf:test/mob/goblin"); S.wait_ticks(3)
        g = "@n[tag=slf.goblin]"
        self.assertIn("1b", S.cmd(f"data get entity {g} CustomNameVisible"))
        S.as_player(f"damage {g} 1 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertRegex(self.panel_text(g), r"Goblin Lv\.\d+")
        self.assertNotIn("1b", S.cmd(f"data get entity {g} CustomNameVisible"))           # hidden (the game omits 0b)
        S.as_player("function slf:ui/panel/remove"); S.cmd(f"execute as {g} run function slf:ui/panel/remove")
        self.assertIn("1b", S.cmd(f"data get entity {g} CustomNameVisible"))

    def test_panel_of_a_killed_mob_is_cleaned_up(self):
        S.platform()
        S.as_player('summon minecraft:skeleton ~3 ~ ~ {NoAI:1b,PersistenceRequired:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
        sk = "@n[type=minecraft:skeleton,tag=slf.test]"
        S.as_player(f"damage {sk} 2 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertNotIn("No entity", S.cmd("data get entity @n[type=minecraft:text_display,tag=slf.ui.panel] text"))
        S.as_player(f"damage {sk} 1000 minecraft:player_attack by @s"); S.wait_ticks(12)
        self.assertIn("No entity", S.cmd("data get entity @n[type=minecraft:text_display,tag=slf.ui.panel] text"))

    def test_card_shade_follows_hostility(self):
        """passive / neutral / hostile / elite cards: each gets its own frame glyph (slf:ui/panel/style/*)."""
        S.platform()
        frames = {"cow": "\ue530", "wolf": "\ue531", "zombie": "\ue532", "evoker": "\ue533"}
        for mob, frame in frames.items():
            with self.subTest(mob):
                S.cmd("kill @e[tag=shade]")
                S.as_player(f'summon minecraft:{mob} ~3 ~ ~ {{NoAI:1b,PersistenceRequired:1b,Silent:1b,Tags:["shade"]}}')
                S.wait_ticks(2)
                S.as_player("damage @n[tag=shade] 1 minecraft:player_attack by @s"); S.wait_ticks(3)
                text = self.panel_text("@n[tag=shade]")
                self.assertTrue(frame in text or frame.encode("unicode_escape").decode() in text, text[:200])
                S.cmd("kill @e[tag=shade]"); S.cmd("kill @e[type=minecraft:text_display,tag=slf.ui.panel]")

    def test_no_panel_on_bosses_or_villagers(self):
        S.platform()
        S.as_player('summon minecraft:villager ~3 ~ ~ {NoAI:1b,Tags:["slf.test"]}'); S.wait_ticks(3)
        S.as_player("damage @n[type=minecraft:villager,tag=slf.test] 1 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertNotIn("slf.ui.has_panel", S.cmd("tag @n[type=minecraft:villager,tag=slf.test] list"))
        S.as_player('summon minecraft:zombie ~-3 ~ ~ {NoAI:1b,Tags:["slf.test","slf.boss"]}'); S.wait_ticks(3)
        S.as_player("damage @n[type=minecraft:zombie,tag=slf.boss] 1 minecraft:player_attack by @s"); S.wait_ticks(3)
        self.assertNotIn("slf.ui.has_panel", S.cmd("tag @n[type=minecraft:zombie,tag=slf.boss] list"))


class QuestDialogs(Base):
    """The talk box (tools/gen_dialogs.py): what the quest givers say, at the bottom of the screen, with the jump and sneak keys."""

    def setUp(self):
        super().setUp(); S.platform(); self.grant("swordsman"); S.as_player("execute positioned ^ ^ ^2 run function slf:npc/place/guard_captain"); S.wait_ticks(4)

    def tearDown(self): S.bot.press(); S.cmd("kill @e[tag=slf.npc]"); S.cmd(f"gamemode creative {S.player}")
    def click(self): S.as_player("function slf:npc/talk_nearest"); S.wait_ticks(3)
    def press(self, **keys): S.bot.press(**keys); S.wait_ticks(4); S.bot.press(); S.wait_ticks(4)
    def page(self): return S.bot.talk_page() if S.score("slf.talk") else None

    def test_everything_can_be_said(self):
        import gen_dialogs
        cfg = gen_dialogs.load(); S.as_player("function slf:player/init_scores")
        for kind, name in (("say", "says"), ("offer", "offers"), ("done", "done")):
            for i, x in cfg[name].items():
                S.as_player(f"function slf:dialog/{kind}/{i}"); S.wait_ticks(1); page = S.bot.talk_page()
                self.assertIsNotNone(page, i); title = x.get("quest") if kind == "done" or not x.get("speech", True) else cfg["npcs"][x["npc"]]["name"]
                self.assertEqual(page[0], title, i); S.as_player("function slf:talk/hush")

    def test_jump_goes_on_and_accepts(self):
        self.click(); self.assertEqual(self.page()[0], "Guard Captain"); self.assertIn("western walls", self.page()[1])
        self.press(sneak=True); self.assertEqual(self.page()[0], "Clearing the Outskirts"); self.assertIn("20 Mahni", self.page()[1])
        self.assertEqual(S.score("slf.q.outskirts"), 0); mark = S.bot.mark()
        self.press(sneak=True); self.assertEqual(S.score("slf.q.outskirts"), 1); self.assertIn("Five goblins", self.page()[1])
        self.press(sneak=True); self.assertIsNone(self.page()); self.assertFalse(any("Clearing the Outskirts" in c for c in S.bot.chat_since(mark)))
        S.wait_ticks(20); self.assertIsNone(S.bot.talk_page())                       # the status line is back

    def test_holding_a_key_is_one_press(self):
        S.bot.press(sneak=True); S.wait_ticks(3); self.click(); S.wait_ticks(8); self.assertEqual(self.page()[0], "Guard Captain")     # already down when they started talking
        S.bot.press(); S.wait_ticks(3); S.bot.press(sneak=True); S.wait_ticks(12); self.assertEqual(self.page()[0], "Clearing the Outskirts")

    def test_sneak_declines_and_leaves_a_way_back_in_chat(self):
        self.click(); self.press(sneak=True); mark = S.bot.mark(); self.press(jump=True)
        self.assertIsNone(self.page()); self.assertEqual(S.score("slf.q.outskirts"), 0)
        self.assertTrue(any("Clearing the Outskirts" in c for c in S.bot.chat_since(mark))); self.assertIn(("[Accept]", "/trigger slf.quest set 2"), S.bot.clicks_since(mark))
        S.as_player("trigger slf.quest set 2"); S.wait_ticks(3); self.assertEqual(S.score("slf.q.outskirts"), 1)

    def test_clicking_again_goes_on_but_does_not_accept(self):
        for _ in range(3): S.as_player("function slf:npc/talk_nearest")                                      # a held button is one click
        S.wait_ticks(10); self.assertEqual(self.page()[0], "Guard Captain")
        self.click(); self.assertEqual(self.page()[0], "Clearing the Outskirts"); S.wait_ticks(8)
        self.click(); self.assertEqual((self.page()[0], S.score("slf.q.outskirts")), ("Clearing the Outskirts", 0))

    def test_things_said_in_a_row_are_one_talk_and_chat_waits(self):
        self.set("slf.level", 40); S.wait_ticks(25); mark = S.bot.mark(); self.set("slf.q.serpent", 1); self.click(); titles = []
        self.assertEqual(S.score("slf.q.serpent"), 2); self.assertEqual(S.bot.chat_since(mark), [])
        while "Jump Not now" not in self.page()[1]: titles.append(self.page()[0]); self.press(sneak=True)
        self.assertEqual(titles, ["Guard Captain", "Guard Captain", "The Serpent's Shadow"]); self.assertEqual(self.page()[0], "The Rampant Forest Guardian")
        self.press(jump=True); chat = S.bot.chat_since(mark); self.assertEqual(len(chat), 1, chat); self.assertIn("The Rampant Forest Guardian [Accept]", chat[0])      # the rewards were on the third page
        mark = S.bot.mark(); self.set("slf.q.serpent", 1); S.wait_ticks(8); self.click(); self.press(jump=True)                                           # left at once: everything is in chat
        chat = S.bot.chat_since(mark); self.assertTrue(any("Quest complete: The Serpent's Shadow" in c for c in chat), chat); self.assertTrue(any("The Rampant Forest Guardian [Accept]" in c for c in chat), chat)

    def test_a_shop_opens_when_the_talk_is_over(self):
        shown = lambda since: [dialog_parts(n)[0] for _, n in S.bot.dialogs_since(since) if n]
        S.cmd("kill @e[tag=slf.npc]"); S.as_player("execute positioned ^ ^ ^2 run function slf:npc/place/lysa"); S.wait_ticks(4)
        mark, dmark = S.bot.mark(), S.bot.dialog_mark(); self.click(); self.press(sneak=True); self.press(sneak=True)
        self.assertEqual(S.score("slf.q.antidote"), 1); self.assertIn("Three bundles", self.page()[1]); self.assertEqual(shown(dmark), [])      # not before the reply
        self.press(sneak=True); self.assertIsNone(self.page()); self.assertEqual(["Flower Shop" in "".join(w) for w in shown(dmark)], [True]); self.assertEqual(S.bot.chat_since(mark), [])
        S.wait_ticks(8); mark, dmark = S.bot.mark(), S.bot.dialog_mark(); self.click(); self.press(jump=True)                                      # walked off: no window, a line in chat
        self.assertEqual(shown(dmark), []); self.assertEqual(["[See the shop]" in c for c in S.bot.chat_since(mark)], [True])

    def test_two_answers(self):
        self.set("slf.q.bar", 4); S.as_player("function slf:dialog/offer/bar_truth"); S.wait_ticks(4); self.assertIn("It's nonsense", self.page()[1])
        self.press(jump=True); self.assertIn("Think again", self.page()[1]); self.assertEqual(S.score("slf.q.bar"), 4); self.press(sneak=True)
        S.as_player("function slf:dialog/offer/bar_truth"); S.wait_ticks(4); self.press(sneak=True); self.assertEqual(S.score("slf.q.bar"), 5)

    def test_walking_away_being_hurt_or_the_menu_end_it(self):
        self.click(); S.cmd(f"execute as {S.player} at @s run tp @s ~7 ~ ~"); S.wait_ticks(14); self.assertIsNone(self.page())
        S.cmd(f"execute as {S.player} at @s run tp @s ~-7 ~ ~"); S.wait_ticks(4); S.cmd(f"gamemode survival {S.player}"); self.click(); self.assertIsNotNone(self.page())
        S.cmd(f"damage {S.player} 2 minecraft:generic"); S.wait_ticks(4); self.assertIsNone(self.page())
        S.wait_ticks(8); self.click(); self.assertIsNotNone(self.page()); S.as_player("function slf:menu/window"); S.wait_ticks(3); self.assertIsNone(self.page())


class MobFlash(Base):
    """Mobs drawn with their own 3D model flash red when hurt, like vanilla mobs: the model's custom_model_data flag 0
    picks its red copy while the mob's HurtTime is above 0 (mob/flash, tools/gen_mob_models.py)."""
    FLAG = re.compile(r'"minecraft:custom_model_data": \{flags: \[(\d)b\]\}')

    def tearDown(self):
        S.cmd("kill @e[tag=slf.mob]"); S.cmd("kill @e[tag=slf.mob_body]"); S.cmd("kill @e[type=minecraft:item]")

    def spawn(self, fn, tag):
        S.platform(); S.cmd("kill @e[tag=slf.mob]")
        S.as_player(f"execute positioned ~ ~ ~-3 run function slf:mob/{fn}/spawn")
        S.cmd(f"execute as @e[tag={tag}] run data merge entity @s {{NoAI:1b}}")
        S.wait_cycle()                                   # mob/tick tags it slf.flash_mob
        sel = f"@e[tag={tag},limit=1,sort=nearest]"
        self.assertIn("slf.flash_mob", S.cmd(f"tag {sel} list"))
        return sel

    def flags(self, sel, path): return self.FLAG.findall(S.cmd(f"execute as {sel} run data get entity @s {path}"))

    def hit(self, sel): S.cmd(f"execute as {sel} run damage @s 1 minecraft:player_attack by {S.player}")

    def test_goblin_body(self):
        goblin = self.spawn("goblin", "slf.goblin"); body = "@e[tag=slf.body_goblin,limit=1,sort=nearest]"
        self.hit(goblin); S.wait_ticks(2)
        parts = lambda: self.FLAG.findall(S.cmd(f"execute as {goblin} on passengers run data get entity @s item.components"))
        self.assertEqual(self.flags(body, "item.components"), ["1"]); self.assertEqual(parts(), ["1"] * 6, "not every part turned red")
        S.wait_ticks(14)
        self.assertEqual(parts(), ["0"] * 6, "still red after the hurt time")
        self.assertNotIn("slf.flashing", S.cmd(f"tag {goblin} list"))

    def test_the_body_carries_the_name(self):
        """The game hides an invisible mob's name; the body shows it, except while the health card is up."""
        for mob in ("goblin", "vorpal_bunny"):
            with self.subTest(mob):
                sel = self.spawn(mob, f"slf.{mob}"); shown = lambda: S.cmd(f"execute as {sel} on passengers if entity @s[tag=slf.mob_body] run data get entity @s")
                self.assertRegex(shown(), r"CustomName: \{[^}]*Lv\.\d+"); self.assertIn("CustomNameVisible: 1b", shown())
                S.as_player(f"damage {sel} 1 minecraft:player_attack by @s"); S.wait_ticks(3); self.assertNotIn("CustomNameVisible: 1b", shown())
                S.cmd(f"execute as {sel} run function slf:ui/panel/remove"); self.assertIn("CustomNameVisible: 1b", shown())

    def state(self, sel="@e[tag=slf.rig,limit=1,sort=nearest]"):
        """What a body in moving parts is doing (mob/rig): 0 standing, 1 walking, 2 fighting, 3 dying."""
        m = re.search(r"has (\d+)", S.cmd(f"scoreboard players get {sel} slf.pose")); return int(m.group(1)) if m else None

    def turned(self, bone): return S.cmd(f"data get entity @e[tag=slf.bone_{bone},limit=1,sort=nearest] transformation.left_rotation").split("data:")[-1]

    def test_goblins_walk_fight_and_fall(self): self.moves("goblin")

    def test_redcaps_walk_fight_and_fall(self): self.moves("red_hat_goblin")

    def test_orcs_walk_fight_and_fall(self): self.moves("orc")

    def moves(self, mob):
        """Mobs in moving parts (mob/rig): standing, walking up to the player, swinging, and falling over when killed."""
        goblin = self.spawn(mob, f"slf.{mob}"); S.cmd(f"kill @e[tag=slf.mob,tag=!slf.{mob}]"); S.wait_ticks(30)   # an orc's goblins fall over first
        self.assertEqual(self.state(), 0)
        seen, legs, arms = set(), set(), set()
        S.cmd(f"gamemode survival {S.player}"); S.cmd(f"effect give {S.player} minecraft:resistance 30 4 true")
        S.cmd(f"execute as {goblin} at {S.player} run tp @s ~ ~ ~-7"); S.cmd(f"data merge entity {goblin} {{NoAI:0b}}")
        for _ in range(80):
            s = self.state(); seen.add(s); (legs if s == 1 else arms).add(self.turned("leg" if s == 1 else "arm_m")); S.wait_ticks(1)
            if {1, 2} <= seen and len(legs) > 1 and len(arms) > 3: break
        self.assertLessEqual({1, 2}, seen, "did not walk up and fight"); self.assertGreater(len(legs), 1, "the legs don't move"); self.assertGreater(len(arms), 3, "the weapon arm doesn't swing")
        S.cmd(f"damage {goblin} 1000 minecraft:player_attack by {S.player}"); S.wait_ticks(4); self.assertEqual(self.state(), 3, "it does not fall over")
        S.wait_ticks(24)
        for t in ("slf.mob_body", "slf.mob_bone"): self.assertIn("failed", S.cmd(f"execute if entity @e[tag={t}]"), "parts left behind")

    def test_an_old_goblin_gets_moving_parts(self):
        goblin = self.spawn("goblin", "slf.goblin"); S.cmd("kill @e[tag=slf.mob_bone]"); S.cmd("kill @e[tag=slf.mob_body]")
        S.cmd(f'execute at {goblin} summon minecraft:item_display run ride @s mount {goblin}')      # mounted before it is tagged: a body without a mob is removed
        S.cmd(f"execute as {goblin} on passengers run tag @s[type=minecraft:item_display] add slf.walker")
        for t in ("body_goblin", "mob_body"): S.cmd(f"tag @e[tag=slf.walker] add slf.{t}")
        S.wait_cycle(); S.wait_ticks(4)
        self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.body_goblin]")); self.assertIn("Count: 5", S.cmd("execute if entity @e[tag=slf.mob_bone]")); self.assertIn("Count: 1", S.cmd("execute if entity @e[tag=slf.rig]"))

    def test_vorpal_bunny_body(self):
        bunny = self.spawn("vorpal_bunny", "slf.vorpal_bunny")
        body = "@e[tag=slf.mob_body,limit=1,sort=nearest]"
        self.hit(bunny); S.wait_ticks(2)
        self.assertEqual(self.flags(body, "item.components"), ["1"])
        S.wait_ticks(14)
        self.assertEqual(self.flags(body, "item.components"), ["0"])

    def test_every_part_of_the_snake(self):
        snake = self.spawn("boss/ravenous_snake", "slf.snake")
        self.hit(snake); S.wait_ticks(2)
        self.assertEqual(self.flags("@e[tag=slf.snake_part]", "item.components"), ["1"] * 21)


class Weapons(Base):
    """tools/weapons.json: every weapon can be had, with its own model, rarity and numbers."""
    def held(self, name):
        S.cmd(f"clear {S.player}"); S.wait_ticks(2); S.as_player(f"function slf:give/{name}"); S.wait_ticks(3)      # empty inventory: lands in the selected slot

    def test_every_weapon_has_its_numbers(self):
        S.as_player("function slf:admin/reset_player"); S.cmd(f"clear {S.player}"); S.wait_cycle(); bare = S.attribute("attack_damage")
        for name, w in gen_weapons.WEAPONS.items():
            self.held(name)
            look = f'minecraft:custom_model_data={{strings:["slf.{name}"]}}' if w.get("cmd") else f'minecraft:item_model="slf:{w.get("model", name)}"'
            self.assertIn("passed", S.cmd(f'execute if items entity {S.player} weapon.mainhand minecraft:{w["base"]}[{look},minecraft:tooltip_style="slf:{w["rarity"]}"]'), name)
            self.assertIn(f"Count: {w.get('count', 1)}", S.cmd(f'execute if items entity {S.player} container.* *[minecraft:custom_data~{{slf:{{weapon:"{name}"}}}}]'), name)
            if "damage" in w: self.assertAlmostEqual(S.attribute("attack_damage"), bare + w["damage"] - 1, places=3, msg=name)
            if "damage" in w: self.assertIn(f'"+{w["damage"]:g}"', S.cmd(f'data get entity {S.player} SelectedItem.components."minecraft:lore"'), name)      # what the tooltip says
        S.cmd(f"clear {S.player}")

    def test_every_piece_of_armour_has_its_numbers(self):
        """tools/armor.json, worn: the points the tooltip promises."""
        S.as_player("function slf:admin/reset_player"); S.cmd(f"clear {S.player}"); S.wait_cycle(); bare = S.attribute("armor")
        for name, a in gen_armor_items.ARMOR.items():
            self.held(name); slot = "weapon.offhand" if "slot" in a else "armor." + gen_armor_items.SLOTS[a["base"].split("_")[-1]]
            S.cmd(f"item replace entity {S.player} {slot} from entity {S.player} weapon.mainhand"); S.cmd(f"item replace entity {S.player} weapon.mainhand with minecraft:air"); S.wait_ticks(3)
            self.assertIn("passed", S.cmd(f'execute if items entity {S.player} {slot} minecraft:{a["base"]}[minecraft:tooltip_style="slf:{a["rarity"]}",minecraft:custom_data~{{slf:{{armor:"{name}"}}}}]'), name)
            self.assertAlmostEqual(S.attribute("armor"), bare + a["armor"], places=3, msg=name)
        S.cmd(f"clear {S.player}")

    def test_every_other_item_is_ours_too(self):
        """tools/items.json: each can be had with its frame and text, and what a class starts with has it as well."""
        S.as_player("function slf:admin/reset_player"); S.wait_cycle()
        for name, i in gen_items.ITEMS.items():
            if "function" in i or name == "mahni_purse": continue                                        # the compass needs an altar, the purse is emptied at once
            self.held(name)
            self.assertIn(f"Count: {i.get('count', 1)}", S.cmd(f'execute if items entity {S.player} container.* minecraft:{i["base"]}[minecraft:tooltip_style="slf:{i["rarity"]}",minecraft:custom_data~{{slf:{{item:"{name}"}}}}]'), name)
        S.as_player("function slf:admin/reset_player")
        for job in [j[0] for j in gen_classes.JOBS[:8]]:
            S.cmd(f"clear {S.player}"); S.as_player("function slf:admin/reset_player"); S.wait_ticks(2); S.as_player(f"function slf:class/grant/{job}"); S.wait_cycle()
            everything = S.cmd(f"execute if items entity {S.player} container.* *"); framed = S.cmd(f"execute if items entity {S.player} container.* *[minecraft:tooltip_style]")
            self.assertIn("Count:", everything, job); self.assertEqual(everything, framed, f"{job} starts with a plain item")
        S.as_player("function slf:admin/reset_player"); S.cmd(f"clear {S.player}")

    def test_armour_can_give_health(self):
        S.as_player("function slf:admin/reset_player"); S.cmd(f"clear {S.player}"); S.wait_cycle(); bare = S.attribute("max_health")
        self.held("belt_lacedaemon"); S.cmd(f"item replace entity {S.player} armor.legs from entity {S.player} weapon.mainhand"); S.cmd(f"clear {S.player} minecraft:air"); S.wait_ticks(3)
        self.assertAlmostEqual(S.attribute("max_health"), bare + gen_armor_items.ARMOR["belt_lacedaemon"]["health"], places=3); S.cmd(f"clear {S.player}")

    def test_mud_slows(self):
        """The three mud weapons (enchantment slf:mire): Slowness for 3 seconds, but not for a boss."""
        for name in ("mire_straight_sword", "bog_spear", "mudclod_hammer"):
            self.held(name); self.assertIn('"slf:mire": 1', S.cmd(f"data get entity {S.player} SelectedItem.components"), name)
        S.platform(); S.cmd(f"gamemode survival {S.player}"); self.held("mire_straight_sword")
        for tags, slowed in (('"slf.test"', True), ('"slf.test","slf.boss"', False)):
            S.cmd("kill @e[tag=slf.test]"); S.wait_ticks(2)
            S.as_player(f'summon minecraft:pig ~1.5 ~ ~ {{NoAI:1b,Tags:[{tags}],PersistenceRequired:1b,attributes:[{{id:"minecraft:max_health",base:200}}],Health:200f}}'); S.wait_ticks(14)
            S.bot.attack(S.entity_uuid("@e[type=minecraft:pig,tag=slf.test,limit=1]")); S.wait_ticks(4)
            self.assertLess(float(re.search(r"([\d.]+)f", S.cmd("data get entity @e[tag=slf.test,limit=1] Health"))[1]), 200, "the hit didn't land")
            self.assertEqual("minecraft:slowness" in S.cmd("data get entity @e[tag=slf.test,limit=1] active_effects"), slowed, tags)
        S.cmd("kill @e[tag=slf.test]"); S.cmd(f"gamemode creative {S.player}"); S.cmd(f"clear {S.player}")

    def test_drops_are_the_same_weapons(self):
        """A Vorpal Bunny leaves a pair, with the numbers and the rarity of the list."""
        table = json.load(open(os.path.join(REPO, "data_pack/data/slf/loot_table/vorpal_bunny_drops.json"), encoding="utf-8"))
        entry = next(e for p in table["pools"] for e in p["entries"] if "vorpal_chopper" in json.dumps(e))
        for f in entry["functions"]: f.get("components", {}).pop("minecraft:lore", None)                 # the console takes 1446 bytes at most; tests/test_datapack.py reads the text
        inline = json.dumps({"type": "minecraft:generic", "pools": [{"rolls": 1, "entries": [entry]}]}, ensure_ascii=False)
        S.cmd(f"clear {S.player}"); S.wait_ticks(2); S.cmd(f"loot give {S.player} loot {inline}"); S.wait_ticks(3)
        self.assertIn("Count: 2", S.cmd(f'execute if items entity {S.player} container.* minecraft:iron_sword[minecraft:item_model="slf:vorpal_chopper",minecraft:tooltip_style="slf:rare",minecraft:custom_data~{{slf:{{weapon:"vorpal_chopper"}}}}]'))
        S.cmd(f"clear {S.player}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
