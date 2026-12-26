"""Ready-made buildings for the towns, made of the blocks of tools/gen_blocks.py.

    python tools/gen_buildings.py

/function slf:build/<id> puts one in front of the player, its front towards them; slf:build/remove takes the nearest one away again.
Plans below: x to the player's left, y up from where they stand (the floor is y = -1), z away from them, the front wall at z = 0.
"{n}" in a block stands for the direction of the front (towards the player), "{s}" the back, "{e}" the +x side, "{w}" the -x side, "{ax}" and
"{az}" for a log's axis. Everything is written once and turned by the game: positions with ^ ^ ^, directions as macro arguments.
A roof is one item display (a 3D model with real slopes) lying on plain stairs, so it costs the game no more than one entity.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import gen_blocks  # noqa: E402

A = ROOT / "resource_pack" / "assets" / "slf"; FN = ROOT / "data_pack" / "data" / "slf" / "function" / "build"
OURS = gen_blocks.BLOCKS; U = 4                                # model units to a block: a roof model is drawn 4 times as large


class Plan:
    def __init__(self, name, box): self.name, self.box, self.b, self.late, self.els, self.top, self.tex = name, box, {}, [], [], None, {}
    def fill(self, x0, y0, z0, x1, y1, z1, block):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1): self.b[x, y, z] = block
    def set(self, x, y, z, block): self.b[x, y, z] = block
    def add(self, x, y, z, block): self.b.pop((x, y, z), None); self.late.append((x, y, z, block))     # what needs the walls first: doors, lanterns, panes
    def walls(self, x0, y0, z0, x1, y1, z1, block):
        for x, z in ((x0, None), (x1, None), (None, z0), (None, z1)): self.fill(x0 if x is None else x, y0, z0 if z is None else z, x1 if x is None else x, y1, z1 if z is None else z, block)
    def door(self, x, z, kind="oak", side="{s}"):
        for y, h in ((0, "lower"), (1, "upper")): self.add(x, y, z, f"minecraft:{kind}_door[facing={side},half={h}]")

    # ---- the roof model, in blocks; its middle is at (0, self.top, self.mid)
    def quad(self, c, w, h, tex, turn=None, face="up", thick=0.0, under=None):
        """One textured plate, `w` x `h` blocks around `c`, turned as one ("x" or "z" or "y" axis, degrees, pivot)."""
        t = self.tex.setdefault(tex, f"t{len(self.tex)}"); (x, y, z), a = c, {"up": (w, thick, h), "north": (w, h, thick), "east": (thick, h, w)}[face]
        lo, hi = [q - v / 2 for q, v in zip((x, y, z), a)], [q + v / 2 for q, v in zip((x, y, z), a)]
        both = {"up": ("up",) if not thick else ("up", "north", "south", "east", "west", "down"), "north": ("north", "south"), "east": ("east", "west")}[face]
        uv = lambda f: [0, 0, *[round(min(16, 16 * v), 2) for v in ((w, h) if f in ("up", "down") or face != "up" else (w if f in ("north", "south") else h, max(thick, 0.125)))]]
        self.els.append((lo, hi, {f: {"uv": uv(f), "texture": f"#{t}"} for f in both}, turn))
        if under: self.els[-1][2]["down"] = {"uv": uv("up"), "texture": "#" + self.tex.setdefault(under, f"t{len(self.tex)}")}
    def slope(self, x0, x1, z0, z1, y0, tex, trim, ridge=True):
        """A gable roof: eaves at x0 and x1 at height y0, the ridge along z in the middle, both sides at 45 degrees (nearly: at exactly 45 the
        game can't tell whether a face looks up or sideways, and shades some rows of tiles as if they were walls)."""
        mid = (x0 + x1) / 2; run = (x1 - x0) / 2 * math.sqrt(2); n = math.ceil(run - 0.01); cell = run / n; m = round(z1 - z0)
        for s in (-1, 1):
            edge = x0 if s < 0 else x1; piv = (edge, y0, (z0 + z1) / 2); ang = 44.9 if s < 0 else -44.9
            for i in range(n):
                for j in range(m): self.quad((edge - s * (i + 0.5) * cell, y0 + 0.06, z0 + j + 0.5), 1, cell, tex, ("z", ang, piv), thick=0.0); self.els[-1][2]["up"]["rotation"] = 90 if s > 0 else 270; self.spin(self.els[-1], cell)
            for z in (z0, z1): self.beam((edge - s * run / 2, y0 - 0.02, z), run + 0.1, 0.24, 0.2, trim, ("z", ang, piv))
            self.beam((edge, y0 - 0.02, (z0 + z1) / 2), 0.16, 0.2, z1 - z0, trim, ("z", ang, piv))
        for z in (z0, z1): self.beam((mid, y0 + (x1 - x0) / 2 - 0.4, z), 0.7, 0.62, 0.16, trim)     # closes the tip of the gable
        if ridge: self.beam((mid, y0 + (x1 - x0) / 2 + 0.06, (z0 + z1) / 2), 0.34, 0.3, z1 - z0 + 0.2, trim)
    def spin(self, e, cell):                                   # the plate is `cell` wide in x and 1 long in z, whatever `quad` made of it
        (a, b, _, _) = e; c = [(p + q) / 2 for p, q in zip(a, b)]; e[0][0], e[1][0], e[0][2], e[1][2] = c[0] - cell / 2, c[0] + cell / 2, c[2] - 0.5, c[2] + 0.5; e[2]["up"]["uv"] = [0, 0, 16, round(16 * cell, 2)]
    def beam(self, c, w, h, d, tex, turn=None):
        """A box of one texture, whose long sides are cut into pieces of a block."""
        t = self.tex.setdefault(tex, f"t{len(self.tex)}"); n = max(1, math.ceil(max(w, d) - 0.01)); ax = 0 if w >= d else 2; L = max(w, d) / n
        for i in range(n):
            q = list(c); q[ax] += (i + 0.5 - n / 2) * L; s = [w, h, d]; s[ax] = L; lo, hi = [a - b / 2 for a, b in zip(q, s)], [a + b / 2 for a, b in zip(q, s)]; f = {}
            for k, (u, v) in {"up": (0, 2), "down": (0, 2), "north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1)}.items():
                if (k in ("east", "west") and ax == 0 or k in ("north", "south") and ax == 2) and not (i == 0 and k in ("west", "north") or i == n - 1 and k in ("east", "south")): continue
                f[k] = {"uv": [0, 0, round(min(16, 16 * s[u]), 2), round(min(16, 16 * s[v]), 2)], "texture": f"#{t}"}
            self.els.append((lo, hi, f, turn))
    def disc(self, c, r, h, tex, cap=None, n=4):
        """A round slab: n boxes, each turned a bit further."""
        for i in range(n):
            w = 2 * r * math.tan(math.pi / (4 * n)) * 1.0; w = 2 * r * math.sin(math.pi / (2 * n)); q = r * math.cos(math.pi / (2 * n)); t = self.tex.setdefault(tex, f"t{len(self.tex)}"); u = self.tex.setdefault(cap or tex, f"t{len(self.tex)}"); turn = ("y", 180 / n * i - 0.1 * (180 / n * i == 45), (c[0], c[1], c[2])) if i else None
            for a, b, fs in (((w / 2), q, ("north", "south")), (q, w / 2, ("east", "west"))) if n % 2 == 0 and i < n / 2 else ():
                self.els.append(([c[0] - a, c[1] - h / 2, c[2] - b], [c[0] + a, c[1] + h / 2, c[2] + b], {**{f: {"uv": [0, 0, round(min(16, 16 * w), 2), round(min(16, 16 * h), 2)], "texture": f"#{t}"} for f in fs}, "up": {"uv": [0, 0, 16, 16], "texture": f"#{u}"}, "down": {"uv": [0, 0, 16, 16], "texture": f"#{u}"}}, turn))

    # ---- writing
    def model(self, bid):
        mid = (self.box[2] + self.box[5]) / 2; o = (0, self.top, mid); f = lambda p: [round((v - q) * U + 8, 3) for v, q in zip(p, o)]; out = []
        for lo, hi, faces, turn in self.els:
            e = {"from": f(lo), "to": f(hi), "faces": faces}; assert min(e["from"]) >= -16 and max(e["to"]) <= 32, (bid, e["from"], e["to"])
            if turn: e["rotation"] = {"axis": turn[0], "angle": round(turn[1], 2), "origin": f(turn[2])}
            out.append(e)
        gen_blocks.dump(A / "models" / "build" / f"{bid}.json", {"credit": "SLF.Mine", "textures": {**{v: f"slf:block/{k}" for k, v in self.tex.items()}, "particle": f"slf:block/{next(iter(self.tex))}"}, "elements": out})
        gen_blocks.dump(A / "items" / "build" / f"{bid}.json", {"model": {"type": "minecraft:model", "model": f"slf:build/{bid}"}}); return mid, sum(len(e["faces"]) for e in out)
    def commands(self, bid):
        x0, y0, z0, x1, y1, z1 = self.box; at = lambda x, y, z: f"^{x or ''} ^{y or ''} ^{z or ''}"; L, vanilla = [], {}
        def put(cmd): L.append(("$" if "$(" in cmd else "") + cmd)
        put(f"fill {at(x0, 0, z0)} {at(x1, y1, z1)} minecraft:air")
        name = lambda b: b.replace("{n}", "$(n)").replace("{s}", "$(s)").replace("{e}", "$(e)").replace("{w}", "$(w)").replace("{ax}", "$(ax)").replace("{az}", "$(az)")
        for p, b in self.b.items(): vanilla.setdefault(b, set()).add(p)
        for b, pts in vanilla.items():
            if b in OURS:
                for x, y, z in sorted(pts, key=lambda p: p[::-1]): put(f"setblock {at(x, y, z)} minecraft:$({'ab'[(x + y + z) % 2]})[{gen_blocks.block(b, 0).split('[')[1]}")
                continue
            while pts:                                         # the largest box from the lowest corner
                x, y, z = min(pts, key=lambda p: (p[1], p[2], p[0])); a, c, d = x, z, y
                while (a + 1, y, z) in pts: a += 1
                while all((i, y, c + 1) in pts for i in range(x, a + 1)): c += 1
                while all((i, d + 1, k) in pts for i in range(x, a + 1) for k in range(z, c + 1)): d += 1
                pts -= {(i, j, k) for i in range(x, a + 1) for j in range(y, d + 1) for k in range(z, c + 1)}; put(f"fill {at(x, y, z)} {at(a, d, c)} {name(b)}" if (a, d, c) != (x, y, z) else f"setblock {at(x, y, z)} {name(b)}")
        for x, y, z, b in self.late: put(f"setblock {at(x, y, z)} {name(b)}" if b not in OURS else f"setblock {at(x, y, z)} minecraft:$({'ab'[(x + y + z) % 2]})[{gen_blocks.block(b, 0).split('[')[1]}")
        L.append(f'summon minecraft:marker ~ ~ ~ {{Tags:["slf.building","slf.build.{bid}","slf.build_new"]}}'); faces = 0
        if self.els:
            mid, faces = self.model(bid); L.append(f'summon minecraft:item_display {at(0, round(self.top, 3), mid)} {{Tags:["slf.build_part","slf.build_new"],view_range:4f,item:{{id:"minecraft:stick",count:1,components:{{"minecraft:item_model":"slf:build/{bid}"}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,1f,0f,0f],scale:[{U}f,{U}f,{U}f],right_rotation:[0f,0f,0f,1f]}}}}')
        L += ["execute as @e[tag=slf.build_new] run rotate @s ~ 0", "tag @e[tag=slf.build_new] remove slf.build_new"]; GEN = "# GENERATED by tools/gen_buildings.py: edit that, not this file.\n"
        gen_blocks.write(FN / f"{bid}.mcfunction", GEN + f"# {self.name}, in front of this player, its front towards them.\nexecute rotated ~ 0 positioned ^ ^ ^3 align xyz positioned ~0.5 ~ ~0.5 run function slf:build/turn {{id:\"{bid}\"}}\n")
        gen_blocks.write(FN / "make" / f"{bid}.mcfunction", GEN + f"# {self.name}, its front wall here, looking back at whoever placed it (slf:build/turn gives the directions).\n" + "\n".join(L) + "\n")
        R = [f"execute positioned {at(0, y1 // 2, (z0 + z1) // 2)} run kill @e[tag=slf.build_part,distance=..{max(x1 - x0, y1, z1 - z0) // 2 + 2}]", f"fill {at(x0, 0, z0)} {at(x1, y1, z1)} minecraft:air", f"fill {at(x0, -1, z0)} {at(x1, -1, z1)} minecraft:grass_block"]
        gen_blocks.write(FN / "clear" / f"{bid}.mcfunction", GEN + "\n".join(R) + "\nkill @s\n"); return len(L), faces


def gable(p, w, y, z0, z1, stairs, fill, over=1):
    """Stairs up both sides from the wall tops at y (walls at x = -w and w), and the wall under the gable at z0 and z1."""
    for k in range(w + 1):
        x = w + 1 - k
        for s, d in ((1, "{w}"), (-1, "{e}")): p.fill(s * x, y + k, z0 - over, s * x, y + k, z1 + over, f"minecraft:{stairs}_stairs[facing={d}]")
        if k:
            for z in (z0, z1): p.fill(-(w - k + 0), y + k, z, w - k + 0, y + k, z, fill)
    p.fill(0, y + w + 1, z0 - over, 0, y + w + 1, z1 + over, f"minecraft:{stairs}_slab")
    for z in (z0, z1): p.set(0, y + w, z, fill)


def rabbit_house():
    p = Plan("A house of Rabituza", (-4, -1, -1, 4, 8, 7)); p.fill(-3, -1, 0, 3, -1, 6, "pale_paving"); p.walls(-3, 0, 0, 3, 0, 6, "white_town_bricks"); p.walls(-3, 1, 0, 3, 2, 6, "cream_plaster")
    for x in (-3, 3):
        for z in (0, 6): p.fill(x, 0, z, x, 2, z, "minecraft:stripped_oak_log")
    gable(p, 3, 2, 0, 6, "oak", "cream_plaster"); p.set(0, 3, 0, "rabbit_crest"); p.set(0, 3, 6, "rabbit_crest"); p.set(0, 2, 0, "timbered_cream_plaster")
    p.door(0, 0); p.fill(-1, 0, 0, -1, 1, 0, "minecraft:stripped_oak_log"); p.fill(1, 0, 0, 1, 1, 0, "minecraft:stripped_oak_log")
    for x in (-2, 2): p.add(x, 1, 0, "minecraft:glass_pane"); p.set(x, 0, -1, "minecraft:flowering_azalea_leaves[persistent=true]")
    for z in (2, 4):
        for x in (-3, 3): p.add(x, 1, z, "minecraft:glass_pane")
    p.fill(-1, -1, -1, 1, -1, -1, "pale_paving"); p.add(-2, 0, 5, "minecraft:red_bed[facing={s},part=head]"); p.add(-2, 0, 4, "minecraft:red_bed[facing={s},part=foot]"); p.set(2, 0, 5, "minecraft:barrel[facing=up]"); p.set(2, 1, 5, "minecraft:potted_dandelion"); p.set(2, 0, 4, "minecraft:hay_block[axis=y]"); p.set(2, 0, 2, "minecraft:crafting_table")
    p.fill(-1, 0, 2, 1, 0, 4, "minecraft:red_carpet"); p.add(0, 4, 3, "minecraft:lantern[hanging=true]"); p.set(0, 5, 3, "minecraft:oak_planks"); p.top = 6.8; p.slope(-4.55, 4.55, -1.1, 7.1, 2.49, "red_roof_tiles", "oak_ends"); return p


def rabbit_shop():
    p = Plan("A shop of Rabituza", (-3, -1, -2, 3, 6, 5)); p.fill(-2, -1, -1, 2, -1, 4, "pale_paving"); p.walls(-2, 0, 0, 2, 0, 4, "white_town_bricks"); p.walls(-2, 1, 0, 2, 2, 4, "cream_plaster"); p.fill(-2, 3, 0, 2, 3, 0, "cream_plaster"); p.fill(-2, 3, 4, 2, 3, 4, "cream_plaster"); p.fill(-1, 4, 0, 1, 4, 0, "cream_plaster"); p.fill(-1, 4, 4, 1, 4, 4, "cream_plaster")
    for x in (-2, 2):
        for z in (0, 4): p.fill(x, 0, z, x, 2, z, "minecraft:stripped_oak_log")
    p.fill(-1, 1, 0, 1, 2, 0, "minecraft:air"); p.fill(-1, 0, 0, 1, 0, 0, "minecraft:stripped_oak_log[axis={ax}]"); p.set(0, 3, 0, "rabbit_crest"); p.door(0, 4, side="{n}")
    for x, z in ((-1, 0), (1, 0)): p.add(x, 1, z, "minecraft:potted_orange_tulip" if x < 0 else "minecraft:potted_azure_bluet")
    p.set(-2, 0, -1, "minecraft:composter[level=7]"); p.set(2, 0, -1, "minecraft:barrel[facing=up]"); p.set(-1, 0, 3, "minecraft:barrel[facing={n}]"); p.set(1, 0, 3, "minecraft:hay_block[axis=y]"); p.set(-1, 1, 3, "minecraft:barrel[facing={n}]"); p.add(0, 3, 2, "minecraft:lantern[hanging=true]"); p.fill(-1, 4, 1, 1, 4, 3, "minecraft:oak_planks")
    for s, d in ((1, "{w}"), (-1, "{e}")): p.fill(s * 3, 3, -1, s * 3, 3, 5, f"minecraft:brick_stairs[facing={d}]") if False else p.fill(s * 2, 3, 1, s * 2, 3, 3, "minecraft:oak_planks")
    p.top = 5.2; r = 3.15; n = 8                                # a barrel roof: flat strips along a half circle
    for i in range(n):
        a = math.radians(180 / n * (i + 0.5)); w = 2 * r * math.tan(math.pi / n / 2) + 0.03; c = (0 + r * math.cos(a), 2.35 + r * math.sin(a))
        for j in range(6): p.quad((c[0], c[1], -0.5 + j), w, 1, "orange_roof_tiles", ("z", round(math.degrees(a) - 90, 2), (c[0], c[1], 2)), under="oak_ends"); p.els[-1][2]["up"].update(rotation=90 if i < n / 2 else 270, uv=[0, 0, 16, round(16 * w, 2) if w <= 1 else 16])
        for z in (-1.0, 5.0): p.beam((c[0], c[1] - 0.06, z), w + 0.05, 0.3, 0.24, "oak_ends", ("z", round(math.degrees(a) - 90, 2), (c[0], c[1], z)))
    for i in range(14):                                        # what the square blocks leave open under the arch
        y = 2.4 + 0.22 * i; out = math.sqrt(max(0, 3.08 ** 2 - (y + 0.11 - 2.35) ** 2)); inn = 2.5 if y < 3.99 else 1.5 if y < 4.99 else 0
        for z in (0, 4):
            for s in (-1, 1):
                if out - inn > 0.03: p.quad((s * (inn + out) / 2, y + 0.11, z), out - inn, 0.22, "cream_plaster", face="north", thick=0.9)
    for i in range(5): p.quad((-2 + i, 2.62, -1.05), 1, 1.5, "red_roof_tiles" if i % 2 == 0 else "cream_plaster", ("x", -28, (0, 2.9, -0.3)), thick=0.06)      # the awning
    return p


def round_tower():
    p = Plan("A round tower of Rabituza", (-4, -1, -1, 4, 13, 7)); c = 3; ring = [(x, z) for x in range(-3, 4) for z in range(7) if 6.0 < x * x + (z - c) ** 2 <= 11.5]; core = [(x, z) for x in range(-3, 4) for z in range(7) if x * x + (z - c) ** 2 <= 11.5]
    for x, z in core: p.set(x, -1, z, "pale_paving"); p.set(x, 4, z, "minecraft:oak_planks"); p.set(x, 8, z, "minecraft:oak_planks")
    for x, z in ring:
        for y in range(9): p.set(x, y, z, "white_town_bricks" if y < 2 else "timbered_cream_plaster" if y == 4 else "cream_plaster" if y < 8 else "white_town_bricks")
    p.door(0, 0); p.set(0, 2, 0, "rabbit_crest")
    for y in (2, 6):
        for x, z in ((-3, c), (3, c), (0, 6)) + (((0, 0),) if y == 6 else ()): p.add(x, y, z, "minecraft:glass_pane")
    for y in range(9): p.add(0, y, 5, "minecraft:ladder[facing={n}]"); p.b[0, y, 6] = p.b.get((0, y, 6), "cream_plaster")
    p.late = [q for q in p.late if q[:3] not in ((0, 2, 6), (0, 6, 6))]; p.add(0, 3, 3, "minecraft:lantern[hanging=true]"); p.add(0, 7, 3, "minecraft:lantern[hanging=true]"); p.set(-2, 5, 3, "minecraft:bookshelf"); p.set(2, 5, 3, "minecraft:lectern[facing={w}]")
    p.top = 11; y = 9.0                                        # a dome of round slabs, a gold ball on top
    for r, h in ((4.05, 0.3), (3.85, 0.6), (3.6, 0.6), (3.2, 0.6), (2.65, 0.55), (2.0, 0.5), (1.25, 0.4), (0.5, 0.35)): p.disc((0, y + h / 2, c), r, h, "red_roof_tiles" if r < 4 else "oak_ends", n=8); y += h
    p.disc((0, y + 0.3, c), 0.3, 0.6, "oak_ends", n=4); return p


def town_gate():
    p = Plan("The gate of Rabituza", (-5, -1, -1, 5, 9, 4)); p.fill(-5, -1, 0, 5, -1, 3, "pale_paving"); p.fill(-5, 0, 0, 5, 6, 3, "white_town_bricks")
    for y in range(6):
        w = 2 if y < 4 else 1 if y == 4 else 0
        if y < 5: p.fill(-w, y, 0, w, y, 3, "minecraft:air")
    for x in (-3, 3): p.fill(x, 0, -1, x, 5, -1, "white_town_bricks"); p.fill(x, 0, 4, x, 5, 4, "white_town_bricks")
    for x in (-4, 4): p.set(x, 4, 0, "rabbit_crest"); p.set(x, 4, 3, "rabbit_crest")
    p.set(0, 6, 0, "rabbit_crest"); p.set(0, 6, 3, "rabbit_crest")
    for x in (-3, 3):
        for z, d in ((-1, "{n}"), (4, "{s}")): p.set(x, 6, z, "minecraft:lantern")
    for s, d in ((0, "{s}"), (3, "{n}")): p.fill(-5, 7, s, 5, 7, s, f"minecraft:brick_stairs[facing={d}]"); p.fill(-5, 8, s + (1 if s == 0 else -1), 5, 8, s + (1 if s == 0 else -1), f"minecraft:brick_stairs[facing={d}]")
    p.fill(-5, 7, 1, 5, 7, 2, "minecraft:bricks"); p.top = 10; run = 2.55 * math.sqrt(2)
    for s in (-1, 1):
        z = 1.5 + s * 2.55; piv = (0, 6.95, z)
        for i in range(4):
            for j in range(11): p.quad((-5 + j, 7.01, z - s * (i + 0.5) * run / 4), 1, run / 4, "red_roof_tiles", ("x", 44.9 * s, piv), under="oak_ends"); p.els[-1][2]["up"].update(uv=[0, 0, 16, round(4 * run, 2)], rotation=0 if s > 0 else 180)
        p.beam((0, 6.95, z), 11, 0.2, 0.18, "oak_ends", ("x", 44.9 * s, piv))
    p.beam((0, 9.55, 1.5), 11.2, 0.3, 0.34, "oak_ends"); return p


def town_wall():
    p = Plan("A piece of Rabituza's wall", (-4, -1, 0, 4, 6, 3)); p.fill(-4, -1, 0, 4, -1, 3, "pale_paving"); p.fill(-4, 0, 1, 4, 3, 2, "white_town_bricks")
    for x in (-4, 0, 4): p.fill(x, 0, 0, x, 3, 3, "white_town_bricks")
    p.fill(-4, 4, 0, 4, 4, 3, "white_town_bricks"); p.set(0, 3, 0, "rabbit_crest"); p.fill(-4, 5, 0, 4, 5, 0, "minecraft:brick_slab"); p.fill(-4, 5, 3, 4, 5, 3, "minecraft:brick_slab"); return p


def rabbit_statue():
    p = Plan("The great white rabbit", (-6, -1, -3, 6, 24, 11)); q = "minecraft:smooth_quartz"
    def ball(cx, cy, cz, rx, ry, rz):
        for x in range(-6, 7):
            for y in range(25):
                for z in range(-2, 12):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1: p.set(x, y, z, q)
    def face(x, y, b): p.set(x, y, min(z for a, c, z in p.b if (a, c) == (x, y)), b)         # on the front, wherever that is
    ball(0, 4.5, 5, 5.3, 6, 4.6); ball(0, 12.5, 4, 5.2, 4.3, 4.6); ball(0, 2.5, 10, 1.6, 1.6, 1.6)
    for s in (-1, 1): ball(s * 2.5, 20, 5, 1.6, 5, 1.2); ball(s * 3, 0.4, 0.2, 1.9, 1.5, 2.3); ball(s * 3, 6.5, 0.8, 1.4, 1.9, 1.5)
    for s in (-1, 1):
        for y in (13, 14): face(s * 2, y, "minecraft:black_concrete")
        for y in range(18, 23): face(s * 2, y, "minecraft:pink_terracotta" if y < 22 else q)
    face(0, 12, "minecraft:pink_terracotta"); face(0, 4, "rabbit_crest"); p.fill(-5, -1, -2, 5, -1, 11, "pale_paving"); return p


def town_house():
    p = Plan("A half-timbered town house", (-5, -1, -1, 5, 13, 9)); p.fill(-3, -1, 0, 3, -1, 7, "minecraft:dark_oak_planks"); p.walls(-3, 0, 0, 3, 2, 7, "grey_town_stone"); p.fill(-4, 3, -1, 4, 3, 8, "minecraft:dark_oak_planks"); p.walls(-4, 4, -1, 4, 4, 8, "timbered_warm_plaster"); p.walls(-4, 5, -1, 4, 6, 8, "warm_plaster")
    for x in (-4, 4):
        for z in (-1, 8): p.fill(x, 4, z, x, 6, z, "minecraft:dark_oak_log")
    for x in (-3, 3): p.add(x, 2, -1, "minecraft:dark_oak_stairs[facing={s},half=top]")
    for k in range(5):                                         # the gable, one wider than the ground floor
        x = 5 - k
        for s, d in ((1, "{w}"), (-1, "{e}")): p.fill(s * x, 6 + k, -1, s * x, 6 + k, 8, f"minecraft:dark_oak_stairs[facing={d}]")
        if k:
            for z in (-1, 8): p.fill(-(4 - k), 6 + k, z, 4 - k, 6 + k, z, "timbered_warm_plaster" if k in (1, 3) else "warm_plaster")
    p.fill(0, 11, -1, 0, 11, 8, "minecraft:dark_oak_slab"); p.set(0, 10, -1, "warm_plaster"); p.set(0, 10, 8, "warm_plaster"); p.fill(-3, 7, 0, 3, 7, 7, "minecraft:dark_oak_planks")
    p.door(0, 0, "dark_oak")
    for x in (-2, 2): p.add(x, 1, 0, "minecraft:glass_pane"); p.add(x, 5, -1, "minecraft:glass_pane"); p.add(x, 5, 8, "minecraft:glass_pane"); p.add(x, 1, 7, "minecraft:glass_pane")
    for z in (1, 3, 5): p.add(-4, 5, z + 1, "minecraft:glass_pane"); p.add(4, 5, z + 1, "minecraft:glass_pane")
    p.add(0, 8, -1, "minecraft:glass_pane"); p.set(0, 3, 0, "minecraft:dark_oak_planks"); p.add(0, 2, -1, "minecraft:lantern[hanging=true]"); p.add(0, 2, 4, "minecraft:lantern[hanging=true]"); p.add(0, 6, 4, "minecraft:lantern[hanging=true]")
    for y in range(4): p.add(3 - 1, y, 6, "minecraft:ladder[facing={n}]")
    p.set(-2, 0, 6, "minecraft:furnace[facing={n}]"); p.set(-1, 0, 6, "minecraft:crafting_table"); p.set(-2, 0, 3, "minecraft:dark_oak_fence"); p.set(-2, 1, 3, "minecraft:dark_oak_pressure_plate"); p.add(-3, 4, 6, "minecraft:green_bed[facing={s},part=head]"); p.add(-3, 4, 5, "minecraft:green_bed[facing={s},part=foot]"); p.set(-3, 4, 1, "minecraft:bookshelf"); p.fill(-1, 4, 2, 1, 4, 4, "minecraft:green_carpet")
    p.top = 12.1; p.slope(-5.55, 5.55, -1.5, 8.5, 6.49, "orange_roof_tiles", "dark_ends"); return p


BUILDINGS = {f.__name__: f for f in (rabbit_house, rabbit_shop, round_tower, town_gate, town_wall, rabbit_statue, town_house)}


def main():
    for bid, f in BUILDINGS.items(): p = f(); n, faces = p.commands(bid); print(f"  {bid}: {n} commands, roof {faces} faces")
    GEN = "# GENERATED by tools/gen_buildings.py: edit that, not this file.\n"; T = ["$execute as @e[tag=slf.build.$(id),distance=..1.5] at @s run function slf:build/clear/$(id)", "function slf:block/parity"]
    for yaw, rng, (n, e, s, w) in ((0, "-45..44.999", ("north", "east", "south", "west")), (90, "45..134.999", ("east", "south", "west", "north")), (180, "135..-135.001", ("south", "west", "north", "east")), (-90, "-135..-45.001", ("west", "north", "east", "south"))):
        for odd in (0, 1):
            a, b = gen_blocks.TYPES[::-1] if odd else gen_blocks.TYPES; ax, az = ("x", "z") if yaw in (0, 180) else ("z", "x")
            T.append(f'$execute if entity @s[y_rotation={rng}] if score #odd slf.timer matches {odd} rotated {yaw} 0 run return run function slf:build/make/$(id) {{a:"{a}",b:"{b}",n:"{n}",e:"{e}",s:"{s}",w:"{w}",ax:"{ax}",az:"{az}"}}')
    gen_blocks.write(FN / "turn.mcfunction", GEN + "# As a player, where the building goes: a new one of the same kind on the same spot replaces the old one. It faces the player, in one of four directions.\n" + "\n".join(T) + "\n")
    gen_blocks.write(FN / "remove.mcfunction", GEN + "# Takes the nearest ready-made building within 16 blocks away (grass where its floor was).\n" + "tag @n[tag=slf.building,distance=..16] add slf.build_gone\n" + "".join(f"execute as @e[tag=slf.build_gone,tag=slf.build.{b}] at @s run return run function slf:build/clear/{b}\n" for b in BUILDINGS) + 'tellraw @s {text:"No ready-made building within 16 blocks.",color:"gray"}\n')


if __name__ == "__main__":
    main()
