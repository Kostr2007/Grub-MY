"""Rasterize the Plymouth shapes at 3× for the boot framebuffer."""

from math import cos, pi, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter


SCALE = 3
SHAPE_SIZE = 116


def polygon_mask(radius, waves, amplitude):
    side = SHAPE_SIZE * SCALE
    center = side / 2
    points = []
    for index in range(360):
        angle = index * tau / 360 - pi / 2
        reach = (radius + amplitude * cos(waves * angle)) * SCALE
        points.append((center + reach * cos(angle), center + reach * sin(angle)))
    mask = Image.new("L", (side, side))
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask


def capsule_mask(width, height, radius, angle=0):
    side = SHAPE_SIZE * SCALE
    left, top = (side - width * SCALE) / 2, (side - height * SCALE) / 2
    mask = Image.new("L", (side, side))
    ImageDraw.Draw(mask).rounded_rectangle(
        (left, top, side - left - 1, side - top - 1), radius * SCALE, fill=255
    )
    return mask.rotate(angle, resample=Image.Resampling.BICUBIC)


def shape(mask, colour):
    pigment = ImageColor.getrgb(colour)
    shadow_mask = ImageChops.offset(mask, 0, 4 * SCALE).filter(ImageFilter.GaussianBlur(5 * SCALE))
    shadow = Image.new("RGBA", mask.size)
    shadow.putalpha(shadow_mask.point(lambda value: value * 91 // 255))

    face = Image.new("RGBA", mask.size)
    draw = ImageDraw.Draw(face)
    for y in range(mask.height):
        highlight = 0.12 - 0.18 * y / (mask.height - 1)
        colour = tuple(round(channel + (255 - channel) * highlight) for channel in pigment)
        draw.line((0, y, mask.width, y), fill=colour)
    face.putalpha(mask)
    return Image.alpha_composite(shadow, face)


def pill(width, height, colour, *, radius=None, outline=None):
    image = Image.new("RGBA", (width * SCALE, height * SCALE))
    ImageDraw.Draw(image).rounded_rectangle(
        (0, 0, image.width - 1, image.height - 1),
        (radius or height / 2) * SCALE,
        fill=colour,
        outline=outline,
        width=SCALE,
    )
    return image


def main(destination):
    destination.mkdir(parents=True, exist_ok=True)
    shapes = {
        "sky": (capsule_mask(76, 72, 24, 12), "#a8cdff"),
        "mint": (capsule_mask(84, 48, 24, -19), "#b9e8dd"),
        "lavender": (polygon_mask(32, 7, 5), "#d7c7ff"),
        "amber": (polygon_mask(31, 0, 0), "#f6d79c"),
    }
    assets = {name: shape(mask, colour) for name, (mask, colour) in shapes.items()}
    assets.update({
        "track": pill(134, 6, "#344154"),
        "runner": pill(32, 6, "#a8cdff"),
        "dialog": pill(540, 202, "#1b2433", radius=29, outline="#344154"),
        "entry": pill(452, 52, "#303f55"),
        "bullet": pill(9, 9, "#a8cdff"),
    })
    for name, image in assets.items():
        image.save(destination / f"{name}.png", optimize=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: make-assets.py OUTPUT_DIRECTORY")
    main(Path(sys.argv[1]))
