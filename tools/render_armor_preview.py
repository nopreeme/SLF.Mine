"""Draws a mannequin wearing an SLF armour set, from four angles, plus the set's icons: a way to check armour without a
game client. Uses the same 64x32 layout and offsets as the game (outer layer 1 px out, leggings 0.5 px out) and draws
3D helmet models from their model JSON.

    python tools/render_armor_preview.py splitblade out.png
"""
import json, math, os, sys
from PIL import Image, ImageDraw

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(REPO, "resource_pack", "assets", "slf")

SKIN, HAIR, SHIRT, PANTS, SHOE = (196, 156, 124), (70, 48, 34), (96, 104, 128), (64, 66, 80), (50, 46, 46)


def rot(p, yaw, pitch):
    x, y, z = p
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    y, z = y * c - z * s, y * s + z * c
    return x, y, z


class Scene:
    def __init__(self): self.faces = []   # (origin, U, V, sampler(u,v)->colour|None, nu, nv)

    def face(self, o, U, V, nu, nv, sample): self.faces.append((o, U, V, nu, nv, sample))

    def box(self, lo, hi, tex, uvbox, mirror=False, colours=None):
        """A Minecraft-style cuboid. tex+uvbox (u, v, w, h, d) texture it; or colours: face -> flat colour."""
        x0, y0, z0 = lo; x1, y1, z1 = hi
        if tex is not None:
            u, v, w, h, d = (q * tex.width // 64 for q in uvbox)      # finer textures are a multiple of 64x32
            reg = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
                   "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
            if mirror: reg["right"], reg["left"] = reg["left"], reg["right"]
        X, Y, Z = x1 - x0, y1 - y0, z1 - z0
        geo = {  # origin, U, V for each face, seen from outside, u left->right, v top->bottom
            "front": ((x0, y1, z1), (X, 0, 0), (0, -Y, 0)), "back": ((x1, y1, z0), (-X, 0, 0), (0, -Y, 0)),
            "right": ((x0, y1, z0), (0, 0, Z), (0, -Y, 0)), "left": ((x1, y1, z1), (0, 0, -Z), (0, -Y, 0)),
            "top": ((x0, y1, z0), (X, 0, 0), (0, 0, Z)), "bottom": ((x0, y0, z1), (X, 0, 0), (0, 0, -Z))}
        for name, (o, U, V) in geo.items():
            if tex is not None:
                fu, fv, fw, fh = reg[name]
                def sample(a, b, fu=fu, fv=fv, fw=fw, fh=fh):
                    if mirror: a = fw - 1 - a
                    c = tex.getpixel((fu + a, fv + b)); return c if c[3] > 0 else None
                self.face(o, U, V, fw, fh, sample)
            else:
                col = colours(name)   # one quad per pixel, so depth sorting against armour 0.5-1 px away stays right
                nu = max(1, round(sum(abs(t) for t in U))); nv = max(1, round(sum(abs(t) for t in V)))
                self.face(o, U, V, nu, nv, lambda a, b, col=col: col + (255,))

    def render(self, yaw, pitch, scale, size):
        img = Image.new("RGBA", size, (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
        cx, cy = size[0] / 2, size[1] * 0.92
        quads = []
        for o, U, V, nu, nv, sample in self.faces:
            n = (U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0])
            if rot(n, yaw, pitch)[2] >= 0: continue   # facing away (U x V points into the box)
            for b in range(nv):
                for a in range(nu):
                    c = sample(a, b)
                    if c is None: continue
                    pts = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = tuple(o[i] + U[i] * (a + da) / nu + V[i] * (b + db) / nv for i in range(3))
                        pts.append(rot(p, yaw, pitch))
                    depth = sum(p[2] for p in pts) / 4
                    quads.append((depth, [(cx + p[0] * scale, cy - p[1] * scale) for p in pts], c))
        for _, pts, c in sorted(quads, key=lambda q: q[0]):
            dr.polygon(pts, fill=tuple(c[:3]) + (255,))
        return img


def mannequin(s):
    def skin_faces(part):
        def col(face):
            if part == "head": return HAIR if face in ("top", "back") else SKIN
            if part in ("body", "arm"): return SHIRT
            return PANTS
        return col
    s.box((-4, 24, -4), (4, 32, 4), None, None, colours=skin_faces("head"))
    s.face((-2.5, 29, 4.01), (1.5, 0, 0), (0, -1, 0), 1, 1, lambda a, b: (40, 40, 60, 255))   # eyes, so a mask's slits show
    s.face((1, 29, 4.01), (1.5, 0, 0), (0, -1, 0), 1, 1, lambda a, b: (40, 40, 60, 255))
    s.box((-4, 12, -2), (4, 24, 2), None, None, colours=skin_faces("body"))
    for x in (-8, 4):
        s.box((x, 12, -2), (x + 4, 24, 2), None, None, colours=lambda f: SKIN if f == "bottom" else SHIRT)
    for x in (-4, 0):
        s.box((x, 0, -2), (x + 4, 12, 2), None, None, colours=lambda f: SHOE if f == "bottom" else PANTS)


def armour(s, name, pieces=("head", "chest", "legs", "feet")):
    def layer(folder):
        p = os.path.join(RP, "textures", "entity", "equipment", folder, f"{name}.png"); return Image.open(p).convert("RGBA") if os.path.exists(p) else None
    out, inner, wings = layer("humanoid"), layer("humanoid_leggings"), layer("wings"); none = Image.new("RGBA", (64, 32)); out, inner = out or none, inner or none
    if wings and "chest" in pieces: cloak(s, wings)
    def grow(lo, hi, g): return tuple(v - g for v in lo), tuple(v + g for v in hi)
    if "legs" in pieces:
        s.box(*grow((-4, 12, -2), (4, 24, 2), 0.5), inner, (16, 16, 8, 12, 4))
        s.box(*grow((-4, 0, -2), (0, 12, 2), 0.5), inner, (0, 16, 4, 12, 4))
        s.box(*grow((0, 0, -2), (4, 12, 2), 0.5), inner, (0, 16, 4, 12, 4), mirror=True)
    if "chest" in pieces:
        s.box(*grow((-4, 12, -2), (4, 24, 2), 1), out, (16, 16, 8, 12, 4))
        s.box(*grow((-8, 12, -2), (-4, 24, 2), 1), out, (40, 16, 4, 12, 4))
        s.box(*grow((4, 12, -2), (8, 24, 2), 1), out, (40, 16, 4, 12, 4), mirror=True)
    if "feet" in pieces:
        s.box(*grow((-4, 0, -2), (0, 12, 2), 1), out, (0, 16, 4, 12, 4))
        s.box(*grow((0, 0, -2), (4, 12, 2), 1), out, (0, 16, 4, 12, 4), mirror=True)
    if "head" in pieces:
        model = os.path.join(RP, "models", "item", f"{name}_mask_3d.json")
        if os.path.exists(model): head_model(s, json.load(open(model)))
        else: s.box(*grow((-4, 24, -4), (4, 32, 4), 1), out, (0, 0, 8, 8, 8))


def cloak(s, tex):
    """The game's two elytra boxes, as they hang when nobody glides: 15 degrees out at the foot and 15 to the side."""
    t = math.radians(15); c, n = math.cos(t), math.sin(t)
    for m in (1, -1):                                          # the wearer's left half, then its mirror image
        def P(x, y, z):                                        # the wing's own pixels, y down, z out from the back
            y, z = y * c - z * n, y * n + z * c; x, y = x * c + y * n, -x * n + y * c
            return m * (5 + x), 24 - y, -(2 + z)
        k = tex.width // 64
        for (u, v, w, h), a, b, d in (((36, 2, 10, 20), (1, -1, 3), (-11, -1, 3), (1, 21, 3)), ((24, 2, 10, 20), (-11, -1, -1), (1, -1, -1), (-11, 21, -1)), ((34, 2, 2, 20), (1, -1, -1), (1, -1, 3), (1, 21, -1))):
            A, B, D = P(*a), P(*b), P(*d)
            if m < 0: A, B, D = B, A, tuple(B[i] + D[i] - A[i] for i in range(3))
            def sample(i, j, u=u, v=v, w=w, m=m):
                q = tex.getpixel((u * k + (i if m > 0 else w * k - 1 - i), v * k + j)); return q if q[3] else None
            s.face(A, tuple(B[i] - A[i] for i in range(3)), tuple(D[i] - A[i] for i in range(3)), w * k, h * k, sample)


def head_model(s, m):
    """An item model on the head: 16 model units = 10 px, centred on the head; north is the face (the model is turned
    half round, so its north side faces where the player looks). Its "head" display can make it bigger and turn it round."""
    tex = Image.open(os.path.join(RP, "textures", m["textures"]["0"].split(":")[1] + ".png")).convert("RGBA")
    k = tex.width / 16
    show = m.get("display", {}).get("head", {}); s1 = 0.625 * show.get("scale", [1])[0]; f1 = -s1 if show.get("rotation", [0, 0, 0])[1] % 360 == 180 else s1
    def P(x, y, z): return (-(x - 8) * f1, 28 + (y - 8) * s1, -(z - 8) * f1)   # turned to face the viewer
    for e in m["elements"]:
        (x0, y0, z0), (x1, y1, z1) = e["from"], e["to"]
        # Minecraft face orientation, seen from outside: (top-left corner, u direction end, v direction end)
        geo = {"north": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)), "south": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)),
               "east": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1)), "west": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)),
               "up": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)), "down": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0))}
        for f, spec in e["faces"].items():
            a, b, c = (P(*q) for q in geo[f])
            U = tuple(b[i] - a[i] for i in range(3)); V = tuple(c[i] - a[i] for i in range(3))
            u0, v0, u1, v1 = (round(t * k) for t in spec["uv"])
            nu, nv = max(1, abs(u1 - u0)), max(1, abs(v1 - v0))
            def sample(ia, ib, u0=u0, v0=v0, u1=u1, v1=v1):
                c = tex.getpixel((min(u0, u1) + ia, min(v0, v1) + ib)); return c if c[3] > 0 else None
            s.face(a, U, V, nu, nv, sample)


def sheet(name, out, icons=()):
    s = Scene(); mannequin(s); armour(s, name)
    views = [(0, 8, "front"), (40, 12, "three-quarter"), (90, 6, "side"), (180, 8, "back")]
    W, H, sc = 300, 520, 13
    img = Image.new("RGBA", (W * len(views), H + 120), (32, 34, 40, 255)); dr = ImageDraw.Draw(img)
    for i, (yaw, pitch, label) in enumerate(views):
        img.alpha_composite(s.render(yaw, pitch, sc, (W, H)), (i * W, 0))
        dr.text((i * W + 10, 8), label, fill=(200, 200, 200, 255))
    for i, ic in enumerate(icons):
        im = Image.open(os.path.join(RP, "textures", "item", f"{ic}.png")).convert("RGBA").resize((96, 96), Image.NEAREST)
        img.alpha_composite(im, (20 + i * 130, H + 10))
    img.save(out)


if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    sheet(name, out, [f"{p}_{name}" for p in ("mask", "chest", "pants", "boots")])
