"""Writing generated PNGs without noisy diffs.

PNG encoding is not byte-stable across Pillow versions (and some generators save from scratch every run), so a
generator that always writes rewrites files whose pixels did not change, and every PR picks them up. save_png only
writes when the image differs from what is on disk, pixel for pixel. tests/test_generators_stable.py checks the
generators that use it.
"""
from __future__ import annotations

import os
from PIL import Image


def save_png(img: Image.Image, path) -> bool:
    """Save img to path unless the file there already has the same size, mode and pixels. True if it wrote."""
    path = os.fspath(path)
    if os.path.exists(path):
        try:
            with Image.open(path) as old:
                old.load()
                if old.size == img.size and old.convert("RGBA").tobytes() == img.convert("RGBA").tobytes():
                    return False
        except OSError:
            pass                      # unreadable: write it fresh
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    img.save(path)
    return True
