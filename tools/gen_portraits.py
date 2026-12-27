"""Makes the quest givers' portraits into tools/portraits/, where tools/gen_dialogs.py picks them up for the talk box.

Each one is a picture of the person's own 3D look (tools/npc_looks.py, or a rabbit's in tools/ref_models), 40 x 52, so it always matches who you talk to. After
changing a look, run this and then gen_dialogs.py.

    python tools/gen_portraits.py                  # make every portrait (overwrites tools/portraits/<npc>.png)
    python tools/gen_portraits.py --sheet out.png  # also save all of them side by side, enlarged, for review

A portrait finished by hand in an image editor: remove its entry from BUSTS so this doesn't overwrite it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import npc_looks, skinpaint  # noqa: E402  (npc_looks finds the minecraft-model scripts)
import mobmodel, refmodel, rig  # noqa: E402
from png_out import save_png  # noqa: E402
from sheet import render  # noqa: E402

OUT = TOOLS / "portraits"


SIZE = (40, 52)                                                # the talk box's portrait (tools/ui/talk.py)


def model(who: str):
    """(elements, texture) of someone's 3D look: a person from tools/npc_looks.py, or a rabbit from tools/ref_models."""
    if who in npc_looks.LOOKS: return skinpaint.figure(npc_looks.look(who))
    spec = refmodel.load(TOOLS / "ref_models" / f"{who}.json"); parts, tex = mobmodel.build(spec)
    return rig.assembled(parts, spec["rig"], next(iter(spec["rig"]["anims"])), 0), tex


def bust(who: str, color: str, size: float = 3.0, lift: float = 27.0, side: float = 8.0, yaw: float = -24) -> Image.Image:
    """Head and shoulders, SIZE pixels: soft light in their colour behind, and a dark outline. The talk box puts the frame around it."""
    els, tex = model(who); (w, h), k = SIZE, 8; key = (255, 0, 255)
    img = render(els, tex, yaw=yaw, pitch=5, scale=size * k, size=(w * k, h * k), center=(side, lift, 8), bg=key); a = np.asarray(img).astype(float); on = (a != key).any(2)
    a = np.clip((a - 120) * 1.08 + 122, 0, 255); a[~on] = 0
    small = lambda q: np.asarray(Image.fromarray(q.astype(np.uint8)).resize((w, h), Image.BOX)).astype(float)
    cov = small(on * 255.0) / 255; rgb = small(a) / np.maximum(cov, 1e-3)[..., None]
    grow = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
    y, x = np.mgrid[0:h, 0:w]; c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float); glow = np.clip(1 - np.hypot(x - w / 2, y - h * 0.42) / 36, 0, 1)[..., None]
    out = np.array([16, 26, 48.0]) * (1 - glow * 0.62) + c * glow * 0.62
    out = out * (1 - grow[..., None]) + np.array([18, 16, 30.0]) * grow[..., None]; out = out * (1 - cov[..., None]) + np.clip(rgb, 0, 255) * cov[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


# who, and where the standard cut doesn't fit (tall hats, rabbits): pixels per texel, how high the middle of the picture is, its x, the turn
BUSTS = {"elder": (), "guard_captain": (2.7, 28.4), "farmer": (2.7, 27.8), "garren": (), "forgemaster": (2.9, 27.4), "marrow": (2.9, 27.4), "lysa": (2.9, 27.4), "halvor": (2.9, 27.2), "borric": (2.8, 27.6), "bartender": (2.9, 27.2),
         "alchemist": (2.9, 27.4), "daughter": (), "emul": (2.3, 17, 8, 0), "vysache": (2.6, 20.5), "bilac": (2.2, 18.5)}


def draw_all() -> dict[str, Image.Image]:
    import gen_dialogs
    npcs = gen_dialogs.load()["npcs"]
    return {k: bust(k, npcs[k]["color"], *v) for k, v in BUSTS.items()}


def overview(images: dict[str, Image.Image], scale: int = 6) -> Image.Image:
    w, h = SIZE[0] * scale + 12, SIZE[1] * scale + 12; cols = 7
    out = Image.new("RGBA", (cols * w + 12, -(-len(images) // cols) * h + 12), (24, 28, 40, 255))
    for i, img in enumerate(images.values()): out.alpha_composite(img.resize((w - 12, h - 12), Image.NEAREST), (i % cols * w + 12, i // cols * h + 12))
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
