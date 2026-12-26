"""Makes the quest givers' portraits into tools/portraits/, where tools/gen_dialogs.py picks them up for the dialog windows.

Each one is a picture of the person's own 3D look (tools/npc_looks.py), 96 x 96, so it always matches who you talk to. After
changing a look, run this and then gen_dialogs.py.

    python tools/gen_portraits.py                  # make every portrait (overwrites tools/portraits/<npc>.png)
    python tools/gen_portraits.py --sheet out.png  # also save all of them side by side, enlarged, for review

A portrait finished by hand in an image editor: remove its entry from BUSTS so this doesn't overwrite it.
"""
from __future__ import annotations

import json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import npc_looks, skinpaint  # noqa: E402  (npc_looks finds the minecraft-model scripts)
from png_out import save_png  # noqa: E402
from sheet import render  # noqa: E402

OUT = TOOLS / "portraits"


def bust(look: str, color: str, size: float = 5.4, lift: float = 26.6) -> Image.Image:
    """Head and shoulders of the person's own 3D look (tools/npc_looks.py), 96 x 96: soft light behind, a dark outline, a frame in their colour."""
    els, tex = skinpaint.figure(npc_looks.look(look)); n, k = 96, 4; key = (255, 0, 255)
    img = render(els, tex, yaw=-24, pitch=5, scale=size * k, size=(n * k, n * k), center=(8, lift, 8), bg=key); a = np.asarray(img).astype(float); on = (a != key).any(2)
    a = np.clip((a - 120) * 1.08 + 122, 0, 255); a[~on] = 0
    small = lambda q: np.asarray(Image.fromarray(q.astype(np.uint8)).resize((n, n), Image.BOX)).astype(float)
    cov = small(on * 255.0) / 255; rgb = small(a) / np.maximum(cov, 1e-3)[..., None]
    grow = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
    y, x = np.mgrid[0:n, 0:n]; c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float); glow = np.clip(1 - np.hypot(x - 48, y - 40) / 62, 0, 1)[..., None]
    out = np.array([16, 26, 48.0]) * (1 - glow * 0.62) + c * glow * 0.62; out *= 1 - 0.10 * ((x + y) // 6 % 2)[..., None] * glow          # faint stripes
    out = out * (1 - grow[..., None]) + np.array([18, 16, 30.0]) * grow[..., None]; out = out * (1 - cov[..., None]) + np.clip(rgb, 0, 255) * cov[..., None]
    card = Image.fromarray(out.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(card); rim = tuple(int(v * 0.55 + 110) for v in c)
    d.rectangle((0, 0, n - 1, n - 1), outline=(14, 20, 38, 255)); d.rectangle((1, 1, n - 2, n - 2), outline=rim + (255,), width=1); d.rectangle((2, 2, n - 3, n - 3), outline=(14, 20, 38, 255))
    for px in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)): card.putpixel(px, (0, 0, 0, 0))
    for cx, cy in ((1, 1), (n - 7, 1), (1, n - 7), (n - 7, n - 7)): d.rectangle((cx + 1, cy + 1, cx + 4, cy + 4), fill=rim + (255,)); d.rectangle((cx + 2, cy + 2, cx + 3, cy + 3), fill=(255, 255, 255, 255))
    return card


# who, and for tall hats: how large (pixels per texel) and how high the middle of the picture is
BUSTS = {"elder": (), "guard_captain": (4.7, 28.6), "farmer": (4.9, 27.6), "garren": (), "marrow": (5.2, 27.2), "lysa": (5.2, 27.2), "halvor": (5.3, 26.8), "borric": (5.0, 27.4), "bartender": (5.3, 26.8)}


def draw_all() -> dict[str, Image.Image]:
    npcs = json.loads((TOOLS / "dialogs.json").read_text(encoding="utf-8"))["npcs"]
    return {k: bust(k, npcs[k]["color"], *v) for k, v in BUSTS.items()}


def overview(images: dict[str, Image.Image], scale: int = 6) -> Image.Image:
    from ui import fonts
    cols = 3
    cell_w, cell_h = 48 * scale + 24, 48 * scale + 40
    out = Image.new("RGBA", (cols * cell_w, -(-len(images) // cols) * cell_h), (24, 28, 40, 255))
    npcs = json.loads((TOOLS / "dialogs.json").read_text(encoding="utf-8"))["npcs"]
    for i, (k, img) in enumerate(images.items()):
        x, y = (i % cols) * cell_w + 12, (i // cols) * cell_h + 8
        out.alpha_composite(img.resize((48 * scale, 48 * scale), Image.NEAREST), (x, y))
        label = Image.new("RGBA", (fonts.text_width(npcs[k]["name"], "chunky") + 2, 10), (0, 0, 0, 0))
        lx = 0
        for ch in npcs[k]["name"]:
            if ch != " ":
                label.alpha_composite(fonts.glyph(ch, "chunky"), (lx, 0))
            lx += fonts.char_advance(ch, "chunky")
        label = label.resize((label.width * 2, label.height * 2), Image.NEAREST)
        out.alpha_composite(label, (x, y + 48 * scale + 6))
    return out


def main(argv: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    images = draw_all()
    for k, img in images.items():
        save_png(img, OUT / f"{k}.png")
    print(f"gen_portraits: wrote {len(images)} portraits to {OUT}")
    if "--sheet" in argv:
        path = argv[argv.index("--sheet") + 1]
        overview(images).save(path)
        print(f"gen_portraits: sheet saved to {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
