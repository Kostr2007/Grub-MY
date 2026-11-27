#!/usr/bin/env python3
"""Render the GRUB backdrop, native nine-slice components, and menu icons."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw


SURFACE = "#101520"
CARD = "#1b2433"
SKY = "#a8cdff"
MINT = "#b9e8dd"
LAVENDER = "#d7c7ff"
AMBER = "#f6d79c"
SIZE = (1920, 1080)
SCALE = 2


def mix(base, accent, ratio):
    return tuple(
        round(start + (end - start) * ratio)
        for start, end in zip(ImageColor.getrgb(base), ImageColor.getrgb(accent))
    )


def polar(x, y, radius, angle):
    return x + radius * math.cos(angle), y + radius * math.sin(angle)


def petal(x, y, radius, petals, angle):
    for index in range(180):
        step = math.tau * index / 180
        yield polar(x, y, radius * (0.90 + 0.10 * math.cos(petals * step)), angle + step)


def rounded_shape(layer, center, size, radius, angle, color, outline):
    width, height = (int(value * SCALE) for value in size)
    shape = Image.new("RGBA", (width, height))
    ImageDraw.Draw(shape).rounded_rectangle(
        (0, 0, width - 1, height - 1), radius * SCALE, fill=color, outline=outline, width=2 * SCALE
    )
    shape = shape.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    position = tuple(round(value * SCALE - extent / 2) for value, extent in zip(center, shape.size))
    layer.alpha_composite(shape, position)


def backdrop():
    width, height = SIZE
    gradient = Image.new("RGB", (320, 180))
    colors = []
    for y in range(gradient.height):
        for x in range(gradient.width):
            distance = math.hypot(x / gradient.width - 0.88, y / gradient.height - 0.42)
            colors.append(mix(SURFACE, SKY, 0.065 * max(0.0, 1.0 - distance)))
    gradient.putdata(colors)
    image = gradient.resize(SIZE, Image.Resampling.BICUBIC).convert("RGBA")
    art = Image.new("RGBA", (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(art)

    for radius in (226, 263, 300):
        x, y = (1690, 295)
        box = tuple(round(value * SCALE) for value in (x - radius, y - radius, x + radius, y + radius))
        draw.arc(box, 190, 343, mix(SURFACE, MINT, 0.26), width=SCALE)

    rounded_shape(art, (1620, 366), (410, 180), 82, 35,
                  mix(SURFACE, SKY, 0.23), mix(SURFACE, SKY, 0.34))

    outline = [(round(x * SCALE), round(y * SCALE)) for x, y in petal(1645, 686, 164, 6, 0.34)]
    draw.polygon(outline, fill=mix(SURFACE, LAVENDER, 0.22))
    draw.line([*outline, outline[0]], fill=mix(SURFACE, LAVENDER, 0.36), width=2 * SCALE)

    rounded_shape(art, (1350, 711), (135, 132), 46, -18,
                  mix(SURFACE, MINT, 0.27), mix(SURFACE, MINT, 0.40))
    rounded_shape(art, (1770, 915), (205, 88), 44, -28,
                  mix(SURFACE, AMBER, 0.28), mix(SURFACE, AMBER, 0.39))

    for x, y, radius, accent in ((1417, 219, 13, AMBER), (1791, 496, 16, MINT), (1510, 853, 9, SKY)):
        box = tuple(round(value * SCALE) for value in (x - radius, y - radius, x + radius, y + radius))
        draw.ellipse(box, fill=mix(SURFACE, accent, 0.49))

    image.alpha_composite(art.resize(SIZE, Image.Resampling.LANCZOS))
    return image.convert("RGB")


def nine_slice(directory, prefix, radius, fill, outline=None):
    corner = radius + 1
    size = corner * 2 + 1
    oversample = 4
    image = Image.new("RGBA", (size * oversample,) * 2)
    ImageDraw.Draw(image).rounded_rectangle(
        (0, 0, size * oversample - 1, size * oversample - 1),
        radius * oversample,
        fill=fill,
        outline=outline,
        width=oversample,
    )
    image = image.resize((size, size), Image.Resampling.LANCZOS)
    edges = [0, corner, corner + 1, size]
    for row, parts in enumerate((("nw", "n", "ne"), ("w", "c", "e"), ("sw", "s", "se"))):
        for column, part in enumerate(parts):
            image.crop((edges[column], edges[row], edges[column + 1], edges[row + 1])).save(
                directory / f"{prefix}_{part}.png", optimize=True
            )


def icon(style, accent):
    scale = 3
    size = 36
    image = Image.new("RGBA", (size * scale,) * 2)
    draw = ImageDraw.Draw(image)

    def bounds(left, top, right, bottom):
        return tuple(value * scale for value in (left, top, right, bottom))

    def line(points, width=2):
        draw.line([(x * scale, y * scale) for x, y in points], fill=SURFACE, width=width * scale)

    draw.rounded_rectangle(bounds(1, 1, 35, 35), 12 * scale, fill=accent)
    if style == "system":
        for step in range(6):
            angle = math.tau * step / 6
            line([(18, 18), polar(18, 18, 10.5, angle)])
            start = polar(18, 18, 8, angle)
            line([start, polar(*start, 4.5, angle + 2.23)])
            line([start, polar(*start, 4.5, angle - 2.23)])
    elif style == "history":
        for y in (10, 15, 20):
            draw.rounded_rectangle(bounds(10, y, 26, y + 8), 2 * scale, fill=accent,
                                   outline=SURFACE, width=2 * scale)
    else:
        for y, knob in ((12, 15), (18, 22), (24, 18)):
            line([(9, y), (27, y)])
            draw.ellipse(bounds(knob - 2.5, y - 2.5, knob + 2.5, y + 2.5), fill=SURFACE)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="installed GRUB theme directory")
    target = parser.parse_args().target
    icons = target / "icons"
    icons.mkdir(parents=True, exist_ok=True)

    backdrop().save(target / "background.png", optimize=True)
    nine_slice(target, "card", 21, CARD, "#2d394b")
    # GRUB uses the slices as padding. Equal item pads keep icons and labels
    # aligned when the selection changes.
    nine_slice(target, "unselected", 11, "#222e40")
    nine_slice(target, "selected", 11, SKY)
    nine_slice(target, "scrollbar", 2, "#253041")
    nine_slice(target, "thumb", 2, "#697d9b")

    icon("system", MINT).save(icons / "nixos.png", optimize=True)
    icon("history", LAVENDER).save(icons / "submenu.png", optimize=True)
    icon("firmware", AMBER).save(icons / "uefi-firmware.png", optimize=True)


if __name__ == "__main__":
    main()
