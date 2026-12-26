"""Step 1 of the model skill: look closely. Crops a reference and draws a coordinate grid labelled in the ORIGINAL
image's pixels, so an outline can be read off it for a spec.

    python .claude/skills/minecraft-model/scripts/grid.py ref.png out.png x0 y0 x1 y1 [step] [zoom]
    python .claude/skills/minecraft-model/scripts/grid.py ref.png out.png --spec tools/ref_models/togetsu.json     # the traced outlines over the art
"""
import json, sys
from PIL import Image, ImageDraw


def grid(ref, out, box, step=50, zoom=2.0):
    im = Image.open(ref).convert("RGB").crop(box); im = im.resize((int(im.width * zoom), int(im.height * zoom)), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA"); x0, y0, x1, y1 = box
    for x in range((x0 // step + 1) * step, x1, step):
        X = (x - x0) * zoom; d.line([(X, 0), (X, im.height)], fill=(255, 255, 0, 90)); d.text((X + 2, 1), str(x), fill=(255, 255, 0, 255))
    for y in range((y0 // step + 1) * step, y1, step):
        Y = (y - y0) * zoom; d.line([(0, Y), (im.width, Y)], fill=(0, 255, 255, 90)); d.text((1, Y + 1), str(y), fill=(0, 255, 255, 255))
    im.save(out)


def overlay(ref, out, spec):
    im = Image.open(ref).convert("RGB"); d = ImageDraw.Draw(im); cols = ["#f0f", "#0ff", "#ff0", "#0f0", "#f80", "#08f", "#f44", "#fff"]
    for i, p in enumerate(spec["parts"]): d.line([tuple(q) for q in p["poly"] + p["poly"][:1]], fill=cols[i % len(cols)], width=3)
    for s in spec.get("strokes", []): d.line([tuple(q) for q in s["pts"]], fill="#0f0", width=2)
    xs = [q[0] for p in spec["parts"] for q in p["poly"]]; ys = [q[1] for p in spec["parts"] for q in p["poly"]]
    im.crop((max(0, min(xs) - 30), max(0, min(ys) - 30), max(xs) + 30, max(ys) + 30)).save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[2] == "--spec": overlay(a[0], a[1], json.load(open(a[3], encoding="utf-8")))
    else: grid(a[0], a[1], tuple(int(v) for v in a[2:6]), int(a[6]) if len(a) > 6 else 50, float(a[7]) if len(a) > 7 else 2.0)
