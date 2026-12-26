"""Paints people: a player skin at 2x the vanilla pixels (1/32 block), the loose clothes worn over it, and 3D pieces on the head.

A person in the game is a mannequin (the player's own body shape) with a skin from the pack. A look is a dict (tools/npc_looks.py):
  "model": "wide" | "slim"        slim has 3 pixel arms
  "palettes": {name: [dark .. light]}
  "skin": {box: {"shapes": [...], "light": [...], "top": [...], "bottom": [...]}}      boxes: head hat body jacket arm sleeve leg pants
                                  arm, sleeve, leg and pants are the wearer's RIGHT one and are mirrored; arm_l, leg_l .. override the left
  "face": [16 rows of 16 letters], "colours": {letter: "#hex"}                         drawn over the front of the head; "." = nothing
  "outfit": {box: ...}            boxes body, arm, leg: an armour layer standing 1 pixel off the body: loose sleeves, a skirt, plates
  "head": {"parts", "groups", "decals", "density"}                                     a mobmodel.py model: hats, beards, hair. The head is
                                  the cube 4..12 in all three directions, the face looks to +z
Shapes are armorpaint.py's: x = 0 is the middle of the front, positive toward the wearer's left; y = 0 is the top edge.
"""
from __future__ import annotations
import numpy as np
from PIL import Image
from refmodel import rgb
import armorpaint, mobmodel

RES = 2


def boxes(slim=False):
    a = 3 if slim else 4
    return {"head": (0, 0, 8, 8, 8), "hat": (32, 0, 8, 8, 8), "body": (16, 16, 8, 12, 4), "jacket": (16, 32, 8, 12, 4), "arm": (40, 16, a, 12, 4), "sleeve": (40, 32, a, 12, 4),
            "arm_l": (32, 48, a, 12, 4), "sleeve_l": (48, 48, a, 12, 4), "leg": (0, 16, 4, 12, 4), "pants": (0, 32, 4, 12, 4), "leg_l": (16, 48, 4, 12, 4), "pants_l": (0, 48, 4, 12, 4)}


def paint_box(s, pals, w, h, d, res=RES):
    """One box unfolded: a strip of its four sides (right, front, left, back) with top and bottom above."""
    img = np.zeros(((d + h) * res, 2 * (w + d) * res, 4), np.uint8)
    img[d * res:] = armorpaint.region(s.get("shapes", []), s.get("light", []), pals, 2 * (w + d) * res, h * res, w / 2 + d, res, w, d)
    for key, x0, row in (("top", d, 0), ("bottom", d + w, -1)):
        if key in s: part = armorpaint.region(s[key], s.get(key + "_light", []), pals, w * res, d * res, w / 2, res, w, d, sides=False)
        else: part = np.repeat(img[d * res:][row, d * res:(d + w) * res][None], d * res, 0)                 # goes on from the edge
        img[:d * res, x0 * res:(x0 + w) * res] = part
    return img


def mirrored(img, w, d, res=RES):
    """The same limb for the other side."""
    out = np.zeros_like(img); n = img.shape[1]; c = int((w / 2 + d) * res * 2); out[d * res:] = img[d * res:][:, [(c - 1 - x) % n for x in range(n)]]
    for x0 in (d, d + w): out[:d * res, x0 * res:(x0 + w) * res] = img[:d * res, x0 * res:(x0 + w) * res][:, ::-1]
    return out


def palettes(look): return {k: [rgb(c) for c in v] for k, v in look["palettes"].items()}


def skin(look, res=RES):
    pals, out, B = palettes(look), np.zeros((64 * res, 64 * res, 4), np.uint8), boxes(look.get("model") == "slim"); S = look["skin"]
    for name, (u, v, w, h, d) in B.items():
        if name in S: img = paint_box(S[name], pals, w, h, d, res)
        elif name.endswith("_l") and name[:-2] in S: img = mirrored(paint_box(S[name[:-2]], pals, w, h, d, res), w, d, res)
        else: continue
        out[v * res:v * res + img.shape[0], u * res:u * res + img.shape[1]] = img
    for y, row in enumerate(look.get("face", [])):
        for x, c in enumerate(row):
            if c != ".": out[8 * res + y, 8 * res + x] = (*rgb(look["colours"][c]), 255)
    return Image.fromarray(out, "RGBA")


def outfit(look, res=RES):
    return armorpaint.paint_layer(look["outfit"], palettes(look), res) if "outfit" in look else None


def head(look):
    """(elements, texture) of the 3D pieces on the head, or None."""
    if "head" not in look: return None
    spec = {"name": "head", "density": 2, "sides": 0.12, **look["head"], "palettes": look["palettes"]}; models, tex = mobmodel.build(spec); return next(iter(models.values())), tex


# ---------------------------------------------------------------------------- to look at
AT = {"head": (4, 24, 4), "body": (4, 12, 6), "arm": (0, 12, 6), "arm_l": (12, 12, 6), "leg": (4, 0, 6), "leg_l": (8, 0, 6)}
OVER = {"hat": "head", "jacket": "body", "sleeve": "arm", "sleeve_l": "arm_l", "pants": "leg", "pants_l": "leg_l"}


def figure(look):
    """(elements, one texture): the person standing on y = 0, facing +z."""
    B = boxes(look.get("model") == "slim"); sk, o, h = skin(look), outfit(look), head(look); n = 128 * RES if not h else max(128 * RES, h[1].width * 2); at = Image.new("RGBA", (n, n)); k = 16 / n
    at.paste(sk, (0, 0)); els = []
    if o: at.paste(o, (0, 64 * RES))
    def add(name, box, g, v0, flip=False):
        u, v, w, hh, d = box; x, y, z = AT[name]; x += (4 - w) if name == "arm" else 0; v += v0
        A = {"west": (u, v + d, d, hh), "south": (u + d, v + d, w, hh), "east": (u + d + w, v + d, d, hh), "north": (u + 2 * d + w, v + d, w, hh), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}
        if flip: A["west"], A["east"] = A["east"], A["west"]
        els.append({"from": [x - g, y - g, z - g], "to": [x + w + g, y + hh + g, z + d + g], "faces": {f: {"uv": [q * RES * k for q in ((a + c, b, a, b + e) if flip else (a, b, a + c, b + e))]} for f, (a, b, c, e) in A.items()}})
    for name in AT: add(name, B[name], 0, 0)
    for name, base in OVER.items():
        if name.replace("_l", "") in look["skin"] or name in look["skin"]: add(base, B[name], 0.5 if name == "hat" else 0.25, 0)
    for name in look.get("outfit", {}):
        for side in ((name,) if name == "body" else (name, name + "_l")): add(side, armorpaint.BOX[name], 1.0 - (0.02 if name == "arm" else 0), 64, side.endswith("_l"))
    if h:
        at.paste(h[1], (n - h[1].width, n - h[1].height)); q = h[1].width / n; e0 = 16 * (1 - q)
        for e in h[0]:
            e = {**e, "from": [e["from"][0], e["from"][1] + 20, e["from"][2]], "to": [e["to"][0], e["to"][1] + 20, e["to"][2]], "faces": {f: {**c, "uv": [e0 + t * q for t in c["uv"]]} for f, c in e["faces"].items()}}
            if "rotation" in e: r = e["rotation"]; e["rotation"] = {**r, "origin": [r["origin"][0], r["origin"][1] + 20, r["origin"][2]]}
            els.append(e)
    return els, at


def sheet(look, scale=11, views=((0, 3), (35, 10), (90, 3), (180, 3))):
    from sheet import render
    els, at = figure(look); ims = [render(els, at, yaw=-a, pitch=b, scale=scale, size=(26 * scale, 40 * scale), center=(8, 17, 8)) for a, b in views]
    close = render(els, at, yaw=-18, pitch=5, scale=scale * 2.2, size=(30 * scale, 40 * scale), center=(8, 26, 8)); ims.append(close)
    out = Image.new("RGB", (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width
    return out
