"""The models made from reference art (tools/ref_models): what is baked is what the specs give, and the pack uses it."""
import json, sys, unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPECS, BAKED = ROOT / "tools" / "ref_models", ROOT / "tools" / "ref_models" / "baked"
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "minecraft-model" / "scripts"))
try:
    import numpy  # noqa: F401
except ImportError:
    numpy = None


MOBS = ("vorpal_bunny", "mud_frog", "goblin", "goblin_chief", "red_hat_goblin", "orc", "almiraj", "ground_sheep", "quad_beetle", "general_dullahan", "wyvern_zombie", "crystal_scorpion", "golden_scorpion", "empire_bee", "empire_bee_worker", "empire_bee_queen", "ravenous_snake_head", "ravenous_snake_body", "ravenous_snake_tail", "mud_digger", "humming_lich", "humming_lich_shade", "lycagon", "wethermon", "ctarnidd", "siegwurm")
ARMOUR, LAYERS = ("splitblade", "secondil_guard", "thirdrema_guard", "guardian", "leather", "battlehorn", "guard_cloak", "chainmail", "beginner_leather", "basic_armor", "basic_iron", "red_hood", "lacedaemon"), ("humanoid", "humanoid_leggings", "wings")
WEAPONS = sorted(p.stem.removesuffix("_icon") for p in BAKED.glob("*_icon.png"))   # only weapons have an icon there
BOSSES = ("ravenous_snake", "mud_digger", "humming_lich_", "lycagon", "wethermon", "ctarnidd", "siegwurm")                  # only one of each exists at a time, so it may cost more


def same(a, b): return a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes()


@unittest.skipUnless(numpy, "needs numpy")
class RefModels(unittest.TestCase):
    """Specs coloured from the art itself (paint "ref", like Togetsu) can't be rebuilt here: the art is not in the repo."""

    def test_mobs_match_their_specs(self):
        import mobmodel, refmodel
        for n in MOBS:
            models, tex = mobmodel.build(refmodel.load(SPECS / f"{n}.json"))
            self.assertTrue(same(tex, Image.open(BAKED / f"{n}.png")), f"{n}: bake again")
            for pose, els in models.items():
                self.assertEqual(json.loads(json.dumps(els)), json.loads((BAKED / f"{n}{pose}.json").read_text())["elements"], n + pose)

    def test_weapons_match_their_specs(self):
        import refmodel
        for n in WEAPONS:
            spec = refmodel.load(SPECS / f"{n}.json")
            if any(p.get("paint") != "shade" for p in spec["parts"]): continue            # coloured from the art
            b = refmodel.build(spec)
            self.assertTrue(same(b["texture"], Image.open(BAKED / f"{n}.png")), f"{n}: bake again")
            self.assertEqual(json.loads(json.dumps(refmodel.item_model(spec, b, spec.get("texture", f"slf:item/{n}")))), json.loads((BAKED / f"{n}.json").read_text()), n)

    def test_held_weapons_share_one_pixel_size(self):
        """STYLE.md: 1/32 block in another player's hand, whatever the weapon's length."""
        import refmodel
        for n in WEAPONS:
            spec = refmodel.load(SPECS / f"{n}.json")
            if spec.get("pose") == "shield": continue                                   # gen_weapon_models.py gives it the vanilla shield's size
            scale = json.loads((BAKED / f"{n}.json").read_text())["display"]["thirdperson_righthand"]["scale"][0]
            self.assertAlmostEqual(16 / (spec["unit"] * scale * 0.9375), 32, delta=7 if n == "ravenous_serpent_spear" else 0.2, msg=n)

    def test_armour_matches_its_spec(self):
        import armorpaint
        for name in ARMOUR:
            spec = json.loads((SPECS / f"{name}.json").read_text())
            for piece, im in armorpaint.icons(spec).items(): self.assertTrue(same(im, Image.open(BAKED / f"{piece}_{name}.png")), f"{name} {piece}: bake again")
            for im, layer in zip(armorpaint.build(spec), LAYERS):
                if (BAKED / f"{name}_{layer}.png").exists(): self.assertTrue(same(im, Image.open(BAKED / f"{name}_{layer}.png")), f"{name} {layer}: bake again")


    def test_movement_matches_its_spec(self):
        sys.path.insert(0, str(ROOT / "tools")); import gen_mob_anim as g
        for mob, cfg in g.MOBS.items():
            want = g.files(mob, cfg); have = {str(f.relative_to(g.OUT / mob).with_suffix("")).replace("\\", "/"): f.read_text(encoding="utf-8") for f in (g.OUT / mob).rglob("*.mcfunction")}
            self.assertEqual(want, have, f"{mob}: run tools/gen_mob_anim.py")


class InThePack(unittest.TestCase):
    def test_models_stay_inside_the_games_limits(self):
        for f in BAKED.glob("*.json"):
            for e in json.loads(f.read_text())["elements"]:
                self.assertTrue(all(-16 <= v <= 32 for v in e["from"] + e["to"]), (f.name, e["from"], e["to"]))
                self.assertTrue(all(0 <= v <= 16 for q in e["faces"].values() for v in q["uv"]), f.name)

    def test_what_a_hand_holds_has_no_holes(self):
        """A face is only left out where something of the same bone covers it as the model stands. The thin end of the orc's club
        used to be dropped, as it would be inside the arm if the club were not turned in the hand."""
        club = [e for e in json.loads((BAKED / "orc_arm_m.json").read_text())["elements"] if e.get("rotation", {}).get("angle") == 66]
        thin = {n for e in club if abs(e["from"][1]) < 0.01 and e["to"][1] == 2.75 for n in e["faces"]}
        self.assertLessEqual({"north", "south", "east", "west"}, thin)

    def test_models_stay_light(self):
        """Every face is drawn for every copy on screen; plain sprites have about 100, the first version of the bunny had 815."""
        mobs = tuple(MOBS)
        for f in BAKED.glob("*.json"):
            faces = sum(len(e["faces"]) for e in json.loads(f.read_text())["elements"])
            self.assertLessEqual(faces, 800 if f.stem.startswith(BOSSES) else 550 if f.stem.startswith(mobs) else 520, f.name)

    def test_bosses_stay_light_as_a_whole(self):
        for mob in ("humming_lich", "mud_digger", "ravenous_snake_head", "ravenous_snake_tail", "lycagon", "wethermon", "ctarnidd", "siegwurm"):
            faces = lambda *names: sum(len(e["faces"]) for f in BAKED.glob(f"{mob}_*.json") if f.stem not in WEAPONS and "_shade_" not in f.stem and (not names or f.stem in names) for e in json.loads(f.read_text())["elements"])
            # Ctarnidd draws its one tentacle eight times; Siegwurm is by far the biggest thing in the pack
            self.assertLessEqual(faces() + 7 * faces("ctarnidd_ten", "ctarnidd_end"), {"ctarnidd": 1250, "siegwurm": 1100}.get(mob, 850), mob)

    def test_the_lichs_other_bodies_stay_light(self):
        """Six at once, each with one of the six weapons."""
        n = {f.stem.rsplit("shade_", 1)[1]: sum(len(e["faces"]) for e in json.loads(f.read_text())["elements"]) for f in BAKED.glob("humming_lich_shade_*.json")}; body = [n.pop(k) for k in ("body", "head", "arm", "arm_m")]
        self.assertEqual(len(n), 6); self.assertLessEqual(sum(body) + max(n.values()), 480)

    def test_the_pack_has_the_baked_textures(self):
        import sys; sys.path.insert(0, str(ROOT / "tools")); import gen_weapon_models as W; rp = ROOT / "resource_pack/assets/slf/textures"; made = {art: n for n, art in {**W.CMD, **W.ITEMS}.items()}
        for baked, used in (*((n, rp / f"item/{n}.png") for n in MOBS), ("nimbus_fist", rp / "item/fx/nimbus_fist.png"), ("goblin_axe", rp / "item/goblin_axe_in_hand.png"),
                            ("ravenous_serpent_spear", rp / "item/ravenous_serpent_spear_in_hand.png"),
                            *((f"{s}_{layer}", rp / f"entity/equipment/{layer}/{s}.png") for s in ARMOUR for layer in LAYERS if (BAKED / f"{s}_{layer}.png").exists()),
                            *((n, rp / "item" / f"{made.get(n, n)}.png") for n in WEAPONS if n not in ("goblin_axe", "ravenous_serpent_spear"))):
            self.assertTrue(same(Image.open(BAKED / f"{baked}.png"), Image.open(used)), f"{baked}: run its generator")


if __name__ == "__main__":
    unittest.main()
