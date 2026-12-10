"""Draws the quest givers' portraits (anime-style pixel busts, 48 x 48, original art) into tools/portraits/, where
tools/gen_dialogs.py picks them up for the dialog windows.

    python tools/gen_portraits.py                  # draw every portrait (overwrites tools/portraits/<npc>.png)
    python tools/gen_portraits.py --sheet out.png  # also save all of them side by side, enlarged, for review

A portrait finished by hand in an image editor: remove its entry from PORTRAITS so this doesn't overwrite it.
The characters (designed from their roles and lines in tools/dialogs.json):

    elder          Town Elder of Firstia: white hair and long beard, kind eyes, green robe with gold trim
    farmer         the Distressed Farmer: Garren's brother, red-brown hair under a straw hat, worried
    garren         Secondil's armorer: burly, shaved head, thick red-brown beard, leather apron
    guard_captain  stern veteran in a steel helm with a cyan crest, scar across the cheek
    halvor         young guard, quiet: blond, chainmail hood, cyan cloak
    lysa           Firstia's herbalist: lilac hair in a braid, leaf pin, green apron
    marrow         Secondil's innkeeper: warm, orange hair in a bun, freckles, white apron
    bartender      slick black hair, thin moustache, white shirt, black waistcoat and bow tie
    borric         Old Borric the storyteller: wild grey hair, big moustache, red nose, patched coat
"""
from __future__ import annotations

import json, sys
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from ui import portrait_art as pa  # noqa: E402
from ui.portrait_art import CX, Canvas  # noqa: E402

OUT = TOOLS / "portraits"
SKIN, TAN, RUDDY, PALE = "#F2C9A6", "#D9A47C", "#E3AC8C", "#F7DCC6"


def elder() -> Canvas:
    cv = Canvas()
    cv.layer("#E8ECF0", lambda d: d.ellipse((11, 8, 36, 34)))                       # hair behind
    pa.shoulders(cv, "#2E6B4A")
    cv.layer("#D9A93A", lambda d: (d.polygon([(19, 36), (24, 47), (29, 36), (27, 36), (24, 42), (21, 36)])),
             outline=0.5)                                                           # gold trim
    pa.neck(cv, SKIN)
    pa.face(cv, SKIN, jaw=1)
    cv.layer("#F4F6F8", lambda d: d.polygon([(16, 24), (32, 24), (30, 36), (CX, 42), (18, 36)]))   # beard
    cv.layer("#F4F6F8", lambda d: (d.polygon([(19, 25), (24, 24), (24, 27), (18, 28)]),
                                   d.polygon([(29, 25), (24, 24), (24, 27), (30, 28)])), outline=0.35)  # moustache
    pa.eyes(cv, "#4A7A5A", "closed", y=18)
    pa.brows(cv, "#FFFFFF", "calm", y=16)
    pa.nose(cv, SKIN, big=True)
    cv.layer("#F4F6F8", lambda d: (d.ellipse((13, 12, 18, 22)), d.ellipse((29, 12, 34, 22))))       # side hair
    cv.layer(SKIN, lambda d: d.chord((17, 7, 30, 18), 180, 360), outline=0.5)        # bald crown
    return cv


def farmer() -> Canvas:
    cv = Canvas()
    hair = "#8A4A2A"
    cv.layer(hair, lambda d: d.ellipse((14, 10, 33, 30)))
    pa.shoulders(cv, "#B34A3A")                                                     # red plaid shirt
    cv.line([(10, 41), (37, 41)], (130, 40, 34))
    cv.line([(14, 38), (14, 47)], (130, 40, 34))
    cv.line([(33, 38), (33, 47)], (130, 40, 34))
    cv.layer("#4A6A9A", lambda d: (d.rectangle((17, 38, 30, 47)), d.rectangle((16, 36, 18, 47)),
                                   d.rectangle((29, 36, 31, 47))))                  # overalls
    pa.neck(cv, TAN)
    pa.face(cv, TAN, jaw=1)
    pa.eyes(cv, "#6A8A4A", "anime")
    pa.brows(cv, hair, "worried")
    pa.mouth(cv, "open")
    pa.nose(cv, TAN)
    cv.layer("#8CC8F0", lambda d: d.polygon([(33, 16), (34, 18), (33, 19), (32, 18)]), outline=0.4)   # sweat drop
    cv.layer(hair, lambda d: d.polygon([(15, 13), (32, 13), (30, 17), (26, 15), (22, 17), (18, 15), (16, 17)]))
    cv.layer("#E2C060", lambda d: (d.ellipse((7, 9, 40, 16)), d.chord((14, 1, 33, 22), 180, 360)))   # straw hat
    cv.line([(15, 10), (32, 10)], (170, 70, 50))                                    # hat band
    return cv


def garren() -> Canvas:
    cv = Canvas()
    beard = "#8A3E22"
    pa.shoulders(cv, "#3A3438", wide=3)
    cv.layer("#7A5134", lambda d: (d.polygon([(15, 38), (33, 38), (35, 47), (13, 47)]),
                                   d.rectangle((16, 34, 18, 39)), d.rectangle((29, 34, 31, 39))))   # leather apron
    pa.neck(cv, RUDDY)
    pa.face(cv, RUDDY, jaw=3)
    cv.layer(beard, lambda d: d.polygon([(14, 22), (17, 24), (31, 24), (33, 22), (32, 31), (CX, 37), (16, 31)]))
    cv.layer(beard, lambda d: (d.polygon([(19, 25), (24, 24), (24, 26), (18, 27)]),
                               d.polygon([(29, 25), (24, 24), (24, 26), (30, 27)])), outline=0.45)   # moustache
    cv.line([(22, 29), (26, 29)], (60, 24, 14))                                    # mouth in the beard
    pa.eyes(cv, "#4A5A6A", "narrow")
    pa.brows(cv, beard, "stern")
    pa.nose(cv, RUDDY, big=True)
    cv.layer(RUDDY, lambda d: d.chord((14, 7, 33, 20), 180, 360), outline=0.45)      # shaved head
    cv.line([(19, 10), (21, 9)], (240, 210, 190))
    cv.layer("#2A2A2A", lambda d: d.rectangle((28, 12, 30, 13)), outline=0)          # soot smudge
    return cv


def guard_captain() -> Canvas:
    cv = Canvas()
    pa.shoulders(cv, "#7A8794", wide=4)                                             # steel pauldrons
    cv.layer("#2E8AA0", lambda d: d.polygon([(14, 36), (34, 36), (30, 47), (18, 47)]))  # cyan tabard
    pa.neck(cv, TAN)
    pa.face(cv, TAN, jaw=2)
    pa.eyes(cv, "#3A5A7A", "narrow")
    pa.brows(cv, "#2A2420", "stern")
    pa.mouth(cv, "flat")
    pa.nose(cv, TAN)
    cv.line([(28, 20), (31, 25)], (170, 100, 90))                                   # scar
    cv.layer("#A9B4BF", lambda d: (d.chord((13, 4, 34, 26), 180, 360), d.rectangle((13, 14, 15, 26)),
                                   d.rectangle((32, 14, 34, 26))))                  # open helm
    cv.layer("#A9B4BF", lambda d: d.rectangle((23, 12, 24, 22)), outline=0.4)        # nose guard
    cv.layer("#55E0F0", lambda d: d.polygon([(21, 4), (27, 4), (25, 0), (23, 0)]), outline=0.5)  # crest
    return cv


def halvor() -> Canvas:
    cv = Canvas()
    cv.layer("#2E7A90", lambda d: d.ellipse((5, 34, 42, 62)))                       # cloak
    cv.layer("#8E98A2", lambda d: d.ellipse((8, 27, 39, 44)))                       # mail coif over shoulders
    for y in range(31, 42, 2):
        for x in range(11 + (y % 4 == 3), 37, 2):
            cv.px((x, y), (110, 118, 128))
    pa.face(cv, PALE)
    pa.eyes(cv, "#4A7AA0", "anime")
    pa.brows(cv, "#C8A050", "calm")
    pa.mouth(cv, "flat")
    pa.nose(cv, PALE)
    cv.layer("#E8C870", lambda d: d.polygon([(16, 12), (31, 12), (30, 17), (26, 14), (23, 17), (20, 14), (17, 17)]))
    cv.layer("#8E98A2", lambda d: (d.chord((12, 5, 35, 26), 180, 360), d.rectangle((12, 15, 15, 31)),
                                   d.rectangle((32, 15, 35, 31))))                  # mail hood
    return cv


def lysa() -> Canvas:
    cv = Canvas()
    hair = "#C49AE8"
    cv.layer(hair, lambda d: (d.ellipse((13, 7, 34, 31)), d.ellipse((31, 24, 38, 33)),
                              d.ellipse((33, 31, 39, 38)), d.ellipse((34, 37, 39, 43))))   # hair and braid
    pa.shoulders(cv, "#E8E0D0")
    cv.layer("#5A9A5A", lambda d: d.polygon([(16, 38), (32, 38), (33, 47), (15, 47)]))  # herbalist's apron
    pa.neck(cv, PALE)
    pa.face(cv, PALE)
    pa.eyes(cv, "#8A5AC8", "anime")
    pa.brows(cv, hair, "calm")
    pa.mouth(cv, "smile")
    pa.blush(cv, PALE)
    pa.nose(cv, PALE)
    cv.layer(hair, lambda d: d.polygon([(14, 12), (33, 12), (32, 20), (28, 15), (25, 18), (22, 14), (18, 18), (15, 21)]))
    cv.layer("#5AC85A", lambda d: d.polygon([(15, 11), (19, 8), (20, 11), (17, 13)]), outline=0.5)   # leaf pin
    return cv


def marrow() -> Canvas:
    cv = Canvas()
    hair = "#E07A30"
    cv.layer(hair, lambda d: (d.ellipse((13, 8, 34, 29)), d.ellipse((19, 1, 29, 10))))   # hair and bun
    pa.shoulders(cv, "#6A4A8A", wide=2)
    cv.layer("#F0ECE4", lambda d: (d.polygon([(16, 39), (32, 39), (33, 47), (15, 47)]),
                                   d.rectangle((17, 35, 19, 40)), d.rectangle((29, 35, 31, 40))))   # apron
    pa.neck(cv, SKIN)
    pa.face(cv, SKIN, jaw=1)
    pa.eyes(cv, "#5A8A3A", "anime")
    pa.brows(cv, hair, "raised")
    pa.mouth(cv, "grin")
    pa.nose(cv, SKIN)
    for x, y in ((18, 23), (20, 24), (28, 24), (30, 23)):                           # freckles
        cv.px((x, y), (200, 120, 80))
    cv.layer(hair, lambda d: d.polygon([(14, 13), (33, 13), (32, 18), (27, 14), (21, 16), (16, 14), (15, 19)]))
    return cv


def bartender() -> Canvas:
    cv = Canvas()
    pa.shoulders(cv, "#F2F2F0")
    cv.layer("#26262E", lambda d: (d.polygon([(8, 40), (20, 37), (20, 47), (8, 47)]),
                                   d.polygon([(39, 40), (27, 37), (27, 47), (39, 47)])))   # waistcoat
    pa.neck(cv, TAN)
    cv.layer("#A02030", lambda d: d.polygon([(20, 33), (23, 35), (20, 37), (27, 33), (24, 35), (27, 37)]),
             outline=0.5)                                                           # bow tie
    pa.face(cv, TAN)
    pa.eyes(cv, "#5A3A2A", "narrow")
    pa.brows(cv, "#1A1A22", "raised")
    cv.line([(20, 25), (23, 24)], (30, 26, 30))                                    # thin moustache
    cv.line([(25, 24), (28, 25)], (30, 26, 30))
    pa.mouth(cv, "smile", y=27)
    pa.nose(cv, TAN)
    cv.layer("#1E1E28", lambda d: (d.chord((14, 6, 33, 24), 180, 360),
                                   d.polygon([(14, 14), (33, 14), (34, 18), (29, 13), (16, 18)])))   # slick hair
    cv.line([(18, 9), (25, 8)], (90, 90, 120))                                     # shine
    return cv


def borric() -> Canvas:
    cv = Canvas()
    hair = "#B8B8B8"
    cv.layer(hair, lambda d: (d.ellipse((10, 6, 37, 30)), d.ellipse((8, 14, 16, 26)),
                              d.ellipse((31, 14, 39, 26))))                         # wild hair, puffed at the sides
    pa.shoulders(cv, "#6A6258")
    cv.layer("#8A5A3A", lambda d: d.rectangle((30, 40, 35, 45)), outline=0.5)        # patch
    cv.line([(30, 40), (35, 45)], (60, 40, 30))
    pa.neck(cv, RUDDY)
    pa.face(cv, RUDDY, jaw=2)
    pa.eyes(cv, "#6A6A8A", "closed")
    pa.brows(cv, "#E0E0E0", "raised", y=15)
    cv.layer("#D0D0D0", lambda d: (d.polygon([(CX, 25), (17, 25), (14, 29), (21, 28)]),
                                   d.polygon([(CX, 25), (31, 25), (34, 29), (27, 28)])))    # big moustache
    cv.layer("#D85050", lambda d: d.ellipse((22, 21, 26, 24)), outline=0.45)         # red nose
    pa.mouth(cv, "smile", y=29)
    cv.layer(hair, lambda d: d.polygon([(15, 11), (32, 11), (31, 15), (27, 12), (23, 15), (19, 12), (16, 15)]))
    return cv


PORTRAITS = {"elder": elder, "farmer": farmer, "garren": garren, "guard_captain": guard_captain,
             "halvor": halvor, "lysa": lysa, "marrow": marrow, "bartender": bartender, "borric": borric}


def draw_all() -> dict[str, Image.Image]:
    npcs = json.loads((TOOLS / "dialogs.json").read_text(encoding="utf-8"))["npcs"]
    return {k: pa.framed(fn(), npcs[k]["color"]) for k, fn in PORTRAITS.items()}


def sheet(images: dict[str, Image.Image], scale: int = 6) -> Image.Image:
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
        img.save(OUT / f"{k}.png")
    print(f"gen_portraits: wrote {len(images)} portraits to {OUT}")
    if "--sheet" in argv:
        path = argv[argv.index("--sheet") + 1]
        sheet(images).save(path)
        print(f"gen_portraits: sheet saved to {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
