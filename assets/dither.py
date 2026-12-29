"""Turn photos into the small-palette, dithered pictures on this page.

Usage: uv run --with pillow --with numpy python dither.py FOLDER_OF_PHOTOS
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

SCALE = 3
SCANLINE = 0.86
BANNER = (400, 150)
TILE = (144, 108)
GUTTER = {"home": "right", "tinkering": "left", "camera": "left"}  # clear space beside the text
PICTURES = [  # output, photo, crop, size, palette from dark to light
    ("banner-light", "DSC01330", (0, 295, 2000, 1045), BANNER, "2a1c16 5a3a28 8a4726 c07a45 e2b27a f7ead0"),
    ("banner-dark", "DSC01330", (0, 295, 2000, 1045), BANNER, "0f1626 1e2740 35456b 6c7fa3 c9c3b0 f5dfa8"),
    ("home", "DSC01326", (90, 330, 1290, 1230), TILE, "2b0f12 5e1d20 96322f c4574a dd9a80 f6e6d0"),
    ("tinkering", "DSC01331", (134, 900, 1334, 1800), TILE, "0f1626 1e2740 35456b 6c7fa3 b9c0c4 f3ead2"),
    ("camera", "DSC01317", (700, 80, 1900, 980), TILE, "141f1c 24403a 3f665a 7f9c80 c9c79c f7efd2"),
]


def bayer(n):
    if n == 1:
        return np.array([[0]])
    b = bayer(n // 2)
    return np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])


for name, source, crop, size, colours in PICTURES:
    photo = ImageOps.exif_transpose(Image.open(Path(sys.argv[1]) / f"{source}.jpg")).convert("RGB")
    photo = photo.crop(crop).resize(size, Image.LANCZOS)
    photo = ImageEnhance.Contrast(ImageOps.autocontrast(photo, cutoff=1)).enhance(1.25)
    photo = ImageEnhance.Color(photo).enhance(1.3)
    grey = np.asarray(photo.convert("L"), float) / 255
    height, width = grey.shape
    threshold = np.tile(bayer(8) / 64 - 0.5, (height // 8 + 1, width // 8 + 1))[:height, :width]
    palette = np.array([[int(c[i : i + 2], 16) for i in (0, 2, 4)] for c in colours.split()], float)
    steps = np.round(grey * (len(palette) - 1) + threshold * 0.95)
    pixels = palette[np.clip(steps, 0, len(palette) - 1).astype(int)]
    pixels = pixels.repeat(SCALE, 0).repeat(SCALE, 1)
    pixels[SCALE - 1 :: SCALE] *= SCANLINE
    picture = Image.fromarray(pixels.astype("uint8"))
    if name in GUTTER:
        gap = 48
        page = Image.new("RGBA", (picture.width + gap, picture.height))
        page.paste(picture, (gap if GUTTER[name] == "left" else 0, 0))
        picture = page.quantize(64, method=Image.FASTOCTREE, dither=Image.NONE)
    else:
        picture = picture.quantize(64, dither=Image.NONE)
    picture.save(f"{name}.png", optimize=True)
    print("wrote", name)
