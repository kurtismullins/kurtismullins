"""Turn a photo into the two dithered banners.

Usage: uv run --with pillow --with numpy python dither.py photo.jpg
The crop below fits a 2000x1334 photo.
"""
import sys

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

CROP = (0, 295, 2000, 1045)
SIZE = (400, 150)
SCALE = 3
SCANLINE = 0.86
PALETTES = {  # dark to light
    "banner-light.png": "2a1c16 5a3a28 8a4726 c07a45 e2b27a f7ead0",
    "banner-dark.png": "0f1626 1e2740 35456b 6c7fa3 c9c3b0 f5dfa8",
}


def bayer(n):
    if n == 1:
        return np.array([[0]])
    b = bayer(n // 2)
    return np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])


photo = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
photo = photo.crop(CROP).resize(SIZE, Image.LANCZOS)
photo = ImageEnhance.Contrast(ImageOps.autocontrast(photo, cutoff=1)).enhance(1.25)
photo = ImageEnhance.Color(photo).enhance(1.3)
grey = np.asarray(photo.convert("L"), float) / 255
height, width = grey.shape
threshold = np.tile(bayer(8) / 64 - 0.5, (height // 8 + 1, width // 8 + 1))[:height, :width]

for name, colours in PALETTES.items():
    palette = np.array([[int(c[i : i + 2], 16) for i in (0, 2, 4)] for c in colours.split()], float)
    steps = np.round(grey * (len(palette) - 1) + threshold * 0.95)
    pixels = palette[np.clip(steps, 0, len(palette) - 1).astype(int)]
    pixels = pixels.repeat(SCALE, 0).repeat(SCALE, 1)
    pixels[SCALE - 1 :: SCALE] *= SCANLINE
    Image.fromarray(pixels.astype("uint8")).quantize(64, dither=Image.NONE).save(name, optimize=True)
    print("wrote", name)
