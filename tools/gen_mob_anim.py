"""
Movement of the mobs that are split into bones ("rig" in their tools/ref_models spec): writes data_pack/.../mob/rig/<mob>.

Each bone is an item display riding the invisible mob. Every step tells the bones where to be a few ticks later and the
player's game glides them there, so the server sends little and the movement is smooth at any frame rate.
  body             summons the bones
  tick             every 2 ticks as the main bone: picks the animation (standing, walking, fighting, dying)
  <animation>      counts its ticks (slf.frame) and starts the step that is due
  <animation>/<n>  one step, as each bone

The shapes and the animations are edited in the spec; .claude/skills/minecraft-model/scripts/rig.py draws film strips of them.
Bosses (BOSSES) are too big to ride: mob/boss/<boss>/tick keeps their bones on them and picks the animation. Here they get
  body             summons the bones
  <animation>      as the main bone, every 2 ticks: like the above
and the Ravenous Snake's coils a slither and a death (mob/rig/ravenous_snake_coils).
Run: python tools/gen_mob_anim.py (needs numpy)
"""
import math, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "minecraft-model" / "scripts"))
import refmodel, rig as R

OUT = ROOT / "data_pack" / "data" / "slf" / "function" / "mob" / "rig"
MOBS = {"goblin": {"scale": 0.8, "y": -0.81}, "red_hat_goblin": {"scale": 0.84, "y": -0.79}, "orc": {"scale": 1.4, "y": -1.82},
        # reach: how near its prey is when it swings; moves: more animations, each played while the mob has that tag; cry: what is heard when it dies
        "almiraj": {"scale": 1.0, "y": -0.396, "reach": 2.6, "moves": {"aim": "slf.al_aim", "dash": "slf.al_dash", "stuck": "slf.al_stuck"}, "cry": "minecraft:entity.rabbit.death"},
        "goblin_chief": {"scale": 1.15, "y": -1.136, "reach": 3.2, "moves": {"roar": "slf.gc_roar"}, "cry": "minecraft:entity.ravager.death"},
        "ground_sheep": {"scale": 1.4, "y": -1.242, "reach": 3.6, "moves": {"paw": "slf.gs_paw", "charge": "slf.gs_charge", "skid": "slf.gs_skid"}, "cry": "minecraft:entity.goat.screaming.death"},
        "quad_beetle": {"scale": 1.7, "y": -1.764, "z": -0.95, "reach": 4.2, "moves": {"lift": "slf.qb_lift", "drill": "slf.qb_drill", "stun": "slf.qb_stun"}, "cry": "minecraft:entity.silverfish.death"},
        "golden_scorpion": {"scale": 2.8, "y": -2.036, "z": -1.1, "reach": 5.5, "moves": {"brace": "slf.cs_brace", "charge": "slf.cs_charge", "stab": "slf.cs_stab", "spray": "slf.gs_spray", "bask": "slf.gs_bask"}, "cry": "minecraft:block.amethyst_cluster.break"},
        "humming_lich_shade": {"scale": 1.0, "y": -2.0, "z": -0.2, "reach": 3.6, "moves": {"sing": "slf.ls_sing", "draw": "slf.ls_draw"}, "cry": "minecraft:entity.vex.death"},
        "crystal_scorpion": {"scale": 2.3, "y": -1.688, "z": -0.9, "reach": 4.5, "moves": {"sleep": "slf.cs_sleep", "wake": "slf.cs_wake", "brace": "slf.cs_brace", "charge": "slf.cs_charge", "stab": "slf.cs_stab"}, "cry": "minecraft:block.amethyst_cluster.break"},
        "wyvern_zombie": {"scale": 1.25, "y": -1.689, "z": -0.1, "reach": 3.2, "moves": {"heap": "slf.wz_heap", "wake": "slf.wz_wake", "crouch": "slf.wz_crouch", "leap": "slf.wz_leap"}, "cry": "minecraft:entity.skeleton_horse.death"},
        "general_dullahan": {"scale": 1.15, "y": -2.846, "z": -0.5, "reach": 4, "moves": {"rear": "slf.gd_rear", "charge": "slf.gd_charge", "skid": "slf.gd_skid"}, "cry": "minecraft:entity.skeleton_horse.death"},
        "empire_bee": {"scale": 0.55, "y": -0.47}, "empire_bee_worker": {"scale": 0.55, "y": -0.47},
        "empire_bee_queen": {"scale": 0.85, "y": -1.32, "reach": 4, "moves": {"call": "slf.eb_call"}, "cry": "minecraft:entity.allay.death"}}
# y: from where a rider sits down to the middle of the model (feet on the ground)
# part: the tag of all of a boss's parts (mob/flash); tags: more tags; run: what else happens at a tick of an animation
BOSSES = {"humming_lich": {"scale": 1.3, "y": 0.8, "z": -0.3, "part": "slf.lich_part", "light": 7, "run": {("attack", 12): "slf:mob/boss/humming_lich/snap", ("cast", 8): "slf:mob/boss/humming_lich/volley", ("sing", 4): "slf:mob/boss/humming_lich/sing",
                           ("sing", 44): "slf:mob/boss/humming_lich/sung", ("split", 28): "slf:mob/boss/humming_lich/seven"}},
          "mud_digger": {"scale": 2.1, "y": 1.05, "z": -1.3, "part": "slf.digger_part", "run": {("dive", 12): "slf:mob/boss/mud_digger/slam", ("attack", 12): "slf:mob/boss/mud_digger/snap"}},
          "ravenous_snake_head": {"scale": 1.5, "y": 2.25, "part": "slf.snake_part", "tags": ["slf.seg0"], "run": {("attack", 12): "slf:mob/boss/ravenous_snake/snap"}},
          "ravenous_snake_tail": {"scale": 1.5, "y": 2.25, "part": "slf.snake_part", "tags": ["slf.seg8"], "run": {("poison", 18): "slf:mob/boss/ravenous_snake/burst"}},
          # bright: bones that glow in the dark; light: how light the rest is at least (0-15), so that a black wolf can be seen at night
          "lycagon": {"scale": 2.0, "y": 1.0, "z": -1.2, "part": "slf.lycagon_part", "light": 11, "bright": ("eyes", "aura", "pool"),
                      "run": {("attack", 12): "slf:mob/boss/lycagon/snap", ("howl", 30): "slf:mob/boss/lycagon/howl_hit"}},
          "wethermon": {"scale": 1.5, "y": 0.75, "z": -0.2, "part": "slf.wethermon_part", "bright": ("eyes",),
                        "run": {("attack", 12): "slf:mob/boss/wethermon/cut", ("slash", 18): "slf:mob/boss/wethermon/slash_hit", ("fist", 26): "slf:mob/boss/wethermon/fist_hit",
                                **{("thunder", k): "slf:mob/boss/wethermon/volley" for k in (14, 26, 38, 50)}, ("awaken", 34): "slf:mob/boss/wethermon/awaken_hit"}},
          # the two largest: far: how much further off they are still drawn than other things
          "ctarnidd": {"scale": 2.0, "y": 1.35, "part": "slf.ctarnidd_part", "light": 11, "far": 2, "bright": ("eyes",)},
          "siegwurm": {"scale": 2.4, "y": 1.5, "z": -0.3, "part": "slf.siegwurm_part", "far": 3, "bright": ("eyes",)}}
COILS = [1.575, 1.71, 1.8, 1.8, 1.68, 1.5, 1.32]           # how thick each of the snake's coils is (seg1-seg7), fullest in the middle
VERSION = "slf.part3"                                      # bosses from before this look get a new body: raise it with the shapes
STATES = ("idle", "walk", "attack", "death")               # slf.pose 0-3
HEAD = "# GENERATED by tools/gen_mob_anim.py from tools/ref_models/{}.json: edit that, not this file.\n"


def nums(v): return "[" + ",".join(f"{round(x, 4) + 0:g}f" for x in v) + "]"


def place(bone, cfg):
    """The part of a display's transformation that moves: where the bone's pivot goes and how it is turned."""
    M, p = bone; x, y, z, w = R.quat(M); s = cfg["scale"] / 16
    t = [(p[0] - 8) * s, (p[1] - 8) * s + cfg["y"], (p[2] - 8) * s + cfg.get("z", 0)]
    return f"translation:{nums(t)},left_rotation:{nums((-z, w, x, -y))}"            # (x y z w) times half a turn about y


def files(mob, cfg):
    spec = refmodel.load(ROOT / "tools" / "ref_models" / f"{mob}.json"); rig = spec["rig"]; bones = [b for b, v in rig["bones"].items() if v.get("parts") != []]
    main = next(b for b in bones if "parts" not in rig["bones"][b]); bones = [main] + [b for b in bones if b != main]; head = HEAD.format(mob); fn = f"slf:mob/rig/{mob}"; out = {}
    rest = R.pose(rig, "idle", 0); t = head + "# Runs as the mob, at it: its visible body, one item display per bone, all riding it. The first one is its main bone: it carries\n# the name and the state (mob/body/tick).\n"
    for b in bones:
        tags = f'"slf.mob_body","slf.body_{mob}","slf.rig"' if b == main else '"slf.mob_bone"'
        t += f'summon minecraft:item_display ~ ~ ~ {{Tags:[{tags},"slf.bone_{b}","slf.body_new"],item_display:"none",teleport_duration:3,item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"slf:{mob}_{b}"}}}},transformation:{{{place(rest[b], cfg)},right_rotation:[0f,0f,0f,1f],scale:{nums([cfg["scale"]] * 3)}}}}}\n'
        t += "ride @e[tag=slf.body_new,distance=..2,limit=1,sort=nearest] mount @s\ntag @e[tag=slf.body_new] remove slf.body_new\n"
    out["body"] = t
    n, hit = rig["anims"]["attack"]["len"], rig["anims"]["attack"]["hit"]
    out["tick"] = head + f'''# Every 2 ticks (mob/body/tick) as the main bone: picks the animation. slf.pose: 0 standing, 1 walking, 2 fighting, 3 dying;
# slf.frame: how many ticks into it. A swing that has begun is finished.
execute on vehicle rotated as @s on passengers run rotate @s ~ 0
scoreboard players set #do slf.pose 0
execute on vehicle if predicate slf:walking run scoreboard players set #do slf.pose 1
execute on vehicle at @s on target if entity @s[distance=..{cfg.get("reach", 3)}] run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 1..{n - 1} run scoreboard players set #do slf.pose 2
''' + "".join(f"execute on vehicle if entity @s[tag={t}] run scoreboard players set #do slf.pose {i}\n" for i, t in enumerate(cfg.get("moves", {}).values(), 4)) + f'''scoreboard players set #dead slf.pose 0
execute on vehicle store result score #dead slf.pose run data get entity @s DeathTime
execute if score #dead slf.pose matches 1.. run scoreboard players set #do slf.pose 3
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 unless score @s slf.frame matches {hit}..{hit + 2} on vehicle run function {fn}/hit
''' + "".join(f"execute if score @s slf.pose matches {i} run return run function {fn}/{a}\n" for i, a in enumerate((*STATES, *cfg.get("moves", ()))))
    out["hit"] = head + f'''# Runs as the mob in a fight, out of step with its swing: if its blow has just landed (it is the one that hurt its target, less than
# 3 ticks ago), the weapon comes down now. Its next blow is a second later, as long as a swing: from then on they match.
scoreboard players set #hurt slf.pose 0
execute on target store result score #hurt slf.pose run data get entity @s HurtTime
execute unless score #hurt slf.pose matches 8.. run return 0
tag @s add slf.hitter
scoreboard players set #mine slf.pose 0
execute on target on attacker if entity @s[tag=slf.hitter] run scoreboard players set #mine slf.pose 1
tag @s remove slf.hitter
execute if score #mine slf.pose matches 0 run return 0
execute on passengers if entity @s[tag=slf.rig] run scoreboard players set @s slf.frame {hit}
'''
    for a in (*STATES, *cfg.get("moves", ())):
        an = rig["anims"][a]; assert all(k % 2 == 0 for s in R.steps(an) for k in s), a
        out[a] = head + "".join(f"execute if score @s slf.frame matches {k} on vehicle on passengers run function {fn}/{a}/{k}\n" for k, _ in R.steps(an)) + "scoreboard players add @s slf.frame 2\n" \
            + ("" if a in ("death", "skid", "lift", "stun", "call", "rear", "wake", "brace", "stab", "spray", "sing", "draw", "heap", "crouch", "leap") else f"execute if score @s slf.frame matches {an['len']}.. run scoreboard players set @s slf.frame 0\n")
        if a == "death": out[a] = out[a].replace(head, head + "# Red while it dies, like any mob (mob/flash only sees living ones)\n" + "".join(f"execute if score @s slf.frame matches 0 on vehicle on passengers if entity @s[tag={t}] run item modify entity @s contents slf:mob/hurt_on\n" for t in ("slf.mob_body", "slf.mob_bone")))
        if a == "death" and "cry" in cfg: out[a] += f"execute if score @s slf.frame matches 2 at @s run playsound {cfg['cry']} hostile @a ~ ~ ~ 1 0.8\n"
        for k, to in R.steps(an):
            now = R.pose(rig, a, to)
            out[f"{a}/{k}"] = head + "".join(f"execute if entity @s[tag=slf.bone_{b}] run return run data merge entity @s {{start_interpolation:0,interpolation_duration:{to - k},transformation:{{{place(now[b], cfg)}}}}}\n" for b in bones)
    return out


def boss_files(mob, cfg):
    spec = refmodel.load(ROOT / "tools" / "ref_models" / f"{mob}.json"); rig = spec["rig"]; bones = [b for b, v in rig["bones"].items() if v.get("parts") != []]
    main = next(b for b in bones if "parts" not in rig["bones"][b]); bones = [main] + [b for b in bones if b != main]; head = HEAD.format(mob); fn = f"slf:mob/rig/{mob}"; out = {}
    rest = R.pose(rig, "idle", 0); t = head + "# At the boss: its visible body, one item display per bone. The main bone keeps the state (slf.pose, slf.frame).\n"
    for b in bones:
        tags = ",".join(f'"{x}"' for x in [cfg["part"], VERSION, *cfg.get("tags", ()), f"slf.rig_{mob}", f"slf.bone_{b}"] + [f"slf.main_{mob}"] * (b == main))
        lit = 15 if b in cfg.get("bright", ()) else cfg.get("light"); lit = (f"brightness:{{sky:15,block:{lit}}}," if lit else "") + (f"view_range:{cfg['far']}f," if "far" in cfg else "")
        like = rig["bones"][b].get("like", b)
        t += f'summon minecraft:item_display ~ ~ ~ {{Tags:[{tags}],item_display:"none",teleport_duration:2,{lit}item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"slf:{mob}_{like}"}}}},transformation:{{{place(rest[b], cfg)},right_rotation:[0f,0f,0f,1f],scale:{nums([cfg["scale"]] * 3)}}}}}\n'
    out["body"] = t + f"scoreboard players set @e[tag=slf.main_{mob}] slf.pose 0\nscoreboard players set @e[tag=slf.main_{mob}] slf.frame 0\n"
    for a, an in rig["anims"].items():
        assert all(k % 2 == 0 for s in R.steps(an) for k in s), a; run = {k: f for (n, k), f in cfg.get("run", {}).items() if n == a}
        out[a] = head + "".join(f"execute if score @s slf.frame matches {k} as @e[tag=slf.rig_{mob}] run function {fn}/{a}/{k}\n" for k, _ in R.steps(an)) \
            + "".join(f"execute if score @s slf.frame matches {k} at @s run function {f}\n" for k, f in run.items()) + "scoreboard players add @s slf.frame 2\n" \
            + (f"execute if score @s slf.frame matches {an['len']}.. run scoreboard players set @s slf.frame 0\n" if an.get("loop") else "")
        for k, to in R.steps(an):
            now = R.pose(rig, a, to)
            out[f"{a}/{k}"] = head + "".join(f"execute if entity @s[tag=slf.bone_{b}] run return run data merge entity @s {{start_interpolation:0,interpolation_duration:{to - k},transformation:{{{place(now[b], cfg)}}}}}\n" for b in bones)
    return out


def coil_files():
    """The snake's seven coils: each swings from side to side a little after the one before it, and turns with the swing."""
    head = "# GENERATED by tools/gen_mob_anim.py: edit that, not this file.\n"; fn = "slf:mob/rig/ravenous_snake_coils"; out = {}; n, every, reach = 24, 4, 0.42
    def pose(i, at, wide, roll=0.0):                         # one wave is six coils long, and the swing grows from the neck to the tail
        w = 2 * math.pi * (at / n - i / 6); a = wide * min(1, 0.35 + 0.13 * i); h = COILS[i - 1] * 0.4375
        M = R.turn(0, math.degrees(math.atan2(a * math.cos(w) * 2 * math.pi / 6, 1.5)), roll); x, y, z, q = R.quat(M)
        return f"translation:{nums((a * math.sin(w), h, 0))},left_rotation:{nums((-z, q, x, -y))}"
    out["body"] = head + "# At the snake: its seven coils (seg1-seg7). Lengthwise all have the scale 1.5, so that scales and belly bands run on from one to\n# the next (1.5 blocks apart = 4 bands); only the thickness changes.\n" + "".join(
        f'summon minecraft:item_display ~ ~ ~ {{Tags:["slf.snake_part","{VERSION}","slf.coil","slf.seg{i}"],item_display:"none",teleport_duration:2,item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"slf:ravenous_snake_body"}}}},transformation:{{{pose(i, 0, 0)},right_rotation:[0f,0f,0f,1f],scale:{nums((c, c, 1.5))}}}}}\n' for i, c in enumerate(COILS, 1))
    def anim(name, steps, length, loop):
        out[name] = head + "# As the head's main bone, every 2 ticks (its slf.hurt counts the ticks).\n" + "".join(f"execute if score @s slf.hurt matches {k} as @e[tag=slf.coil] run function {fn}/{name}/{k}\n" for k, _, _ in steps) + "scoreboard players add @s slf.hurt 2\n" + (f"execute if score @s slf.hurt matches {length}.. run scoreboard players set @s slf.hurt 0\n" if loop else "")
        for k, long, f in steps: out[f"{name}/{k}"] = head + "".join(f"execute if entity @s[tag=slf.seg{i}] run return run data merge entity @s {{start_interpolation:0,interpolation_duration:{long},transformation:{{{f(i)}}}}}\n" for i in range(1, 8))
    anim("slither", [(k, every, lambda i, k=k: pose(i, k + every, reach)) for k in range(0, n, every)], n, True)
    anim("rest", [(k, 8, lambda i, k=k: pose(i, (k + 8) / 2, 0.1)) for k in range(0, 48, 8)], 48, True)
    anim("death", [(k, 4, lambda i, k=k: pose(i, 0, 0.2, max(0, min(1, (k + 4 - 2 * i) / 10)) * (90 if i % 2 else 104))) for k in range(0, 24, 4)], 24, False)
    return out


def write(name, got):
    shutil.rmtree(OUT / name, ignore_errors=True)
    for f, text in got.items(): f = OUT / name / f"{f}.mcfunction"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", name, len(got), "functions")


def main():
    for mob, cfg in MOBS.items(): write(mob, files(mob, cfg))
    for mob, cfg in BOSSES.items(): write(mob, boss_files(mob, cfg))
    write("ravenous_snake_coils", coil_files())
    (OUT / "tick.mcfunction").write_text("# GENERATED by tools/gen_mob_anim.py: edit that, not this file.\n# Every 2 ticks (mob/body/tick) as the main bone of a mob near a player, at it.\n"
        + "".join(f"execute if entity @s[tag=slf.body_{mob}] run return run function slf:mob/rig/{mob}/tick\n" for mob in MOBS), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
