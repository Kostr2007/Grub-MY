#!/usr/bin/env python3
"""Render the GRUB backdrop, native nine-slice components, and menu icons."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


SURFACE = "#101520"
SKY = "#a8cdff"
MINT = "#b9e8dd"
LAVENDER = "#d7c7ff"
AMBER = "#f6d79c"
SIZE = (2560, 1440)
HEADING_SIZE = (300, 56)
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
    gradient = Image.new("RGB", (640, 360))
    base = ImageColor.getrgb(SURFACE)
    tint = ImageColor.getrgb(SKY)
    colors = []
    for y in range(gradient.height):
        for x in range(gradient.width):
            dx = (x / gradient.width - 0.82) / 0.20
            dy = (y / gradient.height - 0.49) / 0.46
            glow = 0.075 * math.exp(-(dx * dx + dy * dy))
            colors.append(tuple(round(start + (end - start) * glow) for start, end in zip(base, tint)))
    gradient.putdata(colors)
    image = gradient.resize(SIZE, Image.Resampling.BICUBIC).convert("RGBA")
    art = Image.new("RGBA", tuple(dimension * SCALE for dimension in SIZE))
    draw = ImageDraw.Draw(art)

    # The right alignment keeps the composition visible when GRUB crops to
    # 4:3. Its quiet left side leaves the interactive rows in the foreground.
    orbit = tuple(value * SCALE for value in (1843, 423, 2423, 1011))
    draw.ellipse(orbit, outline=mix(SURFACE, SKY, 0.22), width=SCALE)

    rounded_shape(
        art, (2010, 626), (256, 246), 70, 15,
        mix(SURFACE, SKY, 0.39), mix(SURFACE, SKY, 0.52),
    )
    rounded_shape(
        art, (2252, 541), (224, 110), 55, -27,
        mix(SURFACE, MINT, 0.41), mix(SURFACE, MINT, 0.55),
    )

    outline = [(round(x * SCALE), round(y * SCALE)) for x, y in petal(2228, 792, 145, 6, 0.31)]
    draw.polygon(outline, fill=mix(SURFACE, LAVENDER, 0.38))
    draw.line([*outline, outline[0]], fill=mix(SURFACE, LAVENDER, 0.52), width=2 * SCALE)

    circle = tuple(value * SCALE for value in (1908, 782, 2046, 920))
    draw.ellipse(
        circle, fill=mix(SURFACE, AMBER, 0.47),
        outline=mix(SURFACE, AMBER, 0.59), width=2 * SCALE,
    )

    image.alpha_composite(art.resize(SIZE, Image.Resampling.LANCZOS))
    return image.convert("RGB")


def heading(font_path):
    image = Image.new("RGBA", tuple(value * SCALE for value in HEADING_SIZE))
    font = ImageFont.truetype(font_path, 46 * SCALE)
    axes = font.get_variation_axes()
    font.set_variation_by_axes([620 if axis["name"] == b"Weight" else axis["default"] for axis in axes])
    ImageDraw.Draw(image).text((0, 0), "Start system", font=font, anchor="lt", fill="#e5edff")
    return image.resize(HEADING_SIZE, Image.Resampling.LANCZOS)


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
    return image.resize((32, 32), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="installed GRUB theme directory")
    parser.add_argument("font", type=Path, help="Inter variable font")
    args = parser.parse_args()
    target = args.target
    icons = target / "icons"
    icons.mkdir(parents=True, exist_ok=True)

    backdrop().save(target / "background.png", optimize=True)
    heading(args.font).save(target / "heading.png", optimize=True)
    # GRUB uses the slices as padding. Equal item pads keep icons and labels
    # aligned when the selection changes.
    nine_slice(target, "unselected", 12, "#1b2433", "#2d394b")
    nine_slice(target, "selected", 12, SKY)
    nine_slice(target, "scrollbar", 2, "#253041")
    nine_slice(target, "thumb", 2, "#697d9b")

    icon("system", MINT).save(icons / "nixos.png", optimize=True)
    icon("history", LAVENDER).save(icons / "submenu.png", optimize=True)
    icon("firmware", AMBER).save(icons / "uefi-firmware.png", optimize=True)


if __name__ == "__main__":
    main()
