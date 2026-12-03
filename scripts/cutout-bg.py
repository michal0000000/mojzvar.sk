#!/usr/bin/env python3
"""Cut the SolidWorks studio backdrop out of the CAD screenshots.

The renders arrive with a light blue-grey studio gradient behind the model. The
script flood-fills that backdrop from the image border (only pixels that are
light and near-neutral, and only where they connect to the edge, so highlights
inside the model are untouched) and turns them transparent, with a 0.6px alpha
blur to avoid hard jaggies.

Usage:
    python3 scripts/cutout-bg.py assets/img/*.png
"""

from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

MIN_LUMA = 208.0
MAX_SAT = 24.0


def is_background(pixel: tuple[int, int, int, int]) -> bool:
    r, g, b = pixel[0], pixel[1], pixel[2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return luma >= MIN_LUMA and (max(r, g, b) - min(r, g, b)) <= MAX_SAT


def cut(path: Path) -> None:
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    pixels = image.load()

    filled = bytearray(width * height)
    queue: deque[tuple[int, int]] = deque()

    def seed(x: int, y: int) -> None:
        idx = y * width + x
        if not filled[idx] and is_background(pixels[x, y]):
            filled[idx] = 1
            queue.append((x, y))

    for x in range(width):
        seed(x, 0)
        seed(x, height - 1)
    for y in range(height):
        seed(0, y)
        seed(width - 1, y)

    while queue:
        x, y = queue.popleft()
        if x > 0:
            seed(x - 1, y)
        if x + 1 < width:
            seed(x + 1, y)
        if y > 0:
            seed(x, y - 1)
        if y + 1 < height:
            seed(x, y + 1)

    removed = sum(filled)
    alpha = Image.frombytes(
        "L", (width, height), bytes(0 if v else 255 for v in filled)
    ).filter(ImageFilter.GaussianBlur(0.6))
    image.putalpha(alpha)
    image.save(path, optimize=True)
    print(
        f"{path.name}: {removed * 100 / (width * height):.1f}% background removed"
    )


if __name__ == "__main__":
    targets = [Path(p) for p in sys.argv[1:]]
    if not targets:
        sys.exit(__doc__)
    for target in targets:
        cut(target)
