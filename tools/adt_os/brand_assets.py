#!/usr/bin/env python3
"""Draw every brand picture of the dashboard from the ADT logo below (needs Pillow).

    python tools/adt_os/brand_assets.py

Run it after rebrand.py. Pictures: logo, tab icon, favicon, home-screen icons and logo.svg.
"""
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "dashboard"
RED, RED_HEX = (204, 0, 0, 255), "#CC0000"
SAFE = 0.78   # Android crops a maskable icon to a circle: the letters must stay inside its middle 80%
CENTRE, RADIUS = 256, 252
# The white letters on the red disc, traced from the logo file, in a 512 box (even-odd).
LETTERS = (
    "M283.8 326.5C323.0 321.6 346.3 297.6 352.6 255.8C353.6 248.7 353.5 224.2 352.3 217.5C344.7 171.9 317.0 151.4 265.6 153.2C257.9 153.5 241.4 154.3 236.0 154.7L234.2 154.9L234.1 239.8C234.1 286.5 234.2 324.9 234.4 325.1C234.8 325.5 249.6 326.9 256.8 327.2C263.1 327.4 279.4 327.0 283.8 326.5Z"
    "M81.6 323.4C89.7 317.3 99.7 310.9 112.2 303.6C115.7 301.6 134.7 292.0 135.2 292.0C135.3 292.0 137.1 291.2 139.1 290.3C150.9 284.8 171.8 277.3 188.8 272.5C202.8 268.6 204.2 268.2 212.8 266.3C217.2 265.3 221.1 264.3 221.6 264.2C222.5 263.9 222.5 262.0 222.4 229.6L222.2 195.2L174.8 195.1L127.2 195.0L126.0 196.4C125.3 197.2 120.3 203.2 114.8 209.8C109.3 216.4 104.7 221.9 104.5 222.0C104.4 222.1 103.2 223.5 102.0 225.0C100.8 226.5 99.6 227.9 99.5 228.0C99.4 228.1 95.3 233.0 90.5 238.7C85.7 244.5 79.4 252.0 76.5 255.5C70.4 262.7 56.3 279.6 53.3 283.2C52.2 284.6 50.6 286.5 49.7 287.5C48.9 288.5 44.6 293.5 40.2 298.8C35.9 304.0 30.0 310.9 27.3 314.2C18.6 324.6 17.9 325.5 18.2 325.9C18.3 326.1 31.8 326.2 48.1 326.2L77.9 326.2L81.6 323.4Z"
    "M221.9 326.0C222.4 326.0 222.5 320.8 222.4 301.1C222.3 279.4 222.2 276.3 221.5 276.3C217.3 276.7 192.0 283.7 177.8 288.4L171.8 290.4L171.6 308.0C171.5 318.4 171.7 325.8 171.9 326.0C172.3 326.2 218.5 326.2 221.9 326.0Z"
    "M427.9 326.0C428.4 326.0 428.5 312.0 428.6 258.4L428.8 190.8L448.9 190.6L469.0 190.5L468.9 172.9L468.8 155.2L407.0 155.2L345.2 155.2L345.2 172.8L345.2 190.2L364.8 190.5L384.2 190.8L384.4 258.2C384.5 309.7 384.6 325.8 385.1 326.1C385.4 326.3 395.0 326.3 406.5 326.2C417.9 326.1 427.5 326.0 427.9 326.0Z"
    "M272.0 238.2L272.0 190.3L278.1 190.7C301.9 191.9 316.2 209.7 316.0 237.8C315.7 267.2 301.9 285.0 278.6 285.9L272.0 286.1L272.0 238.2Z"
    "M135.0 255.0C135.0 254.7 137.1 252.1 139.6 249.1C142.1 246.2 144.5 243.3 144.9 242.8C145.4 242.2 149.8 236.9 154.8 231.0C159.7 225.1 165.3 218.4 167.2 216.1C169.1 213.9 170.9 212.0 171.1 212.0C171.3 212.0 171.5 221.7 171.4 233.6L171.2 255.2L153.1 255.4C140.7 255.5 135.0 255.3 135.0 255.0Z"
    "M222.2 188.2L222.2 185.8L178.9 185.6L135.5 185.5L133.5 187.6C132.4 188.8 131.5 190.0 131.5 190.4C131.5 190.9 140.6 191.0 176.9 190.9L222.2 190.8L222.2 188.2Z"
    "M222.2 178.0L222.2 175.2L183.2 175.1L144.1 175.0L141.8 177.6C140.5 179.1 139.5 180.4 139.5 180.6C139.5 180.8 158.1 180.9 180.9 180.9L222.2 180.8L222.2 178.0Z"
    "M222.2 168.0L222.2 165.2L187.2 165.1L152.2 165.0L150.2 167.5C149.1 168.9 148.2 170.2 148.1 170.5C148.0 170.8 160.8 171.0 185.1 170.9L222.2 170.8L222.2 168.0Z"
    "M222.4 157.6C222.5 155.7 222.4 155.0 221.9 155.0C221.5 155.0 207.6 155.0 191.0 155.0L160.8 155.0L159.1 156.9C155.5 160.9 152.4 160.5 189.4 160.4L222.2 160.2L222.4 157.6Z"
)


def outlines(scale: float) -> list:
    """The letters as polygons; a curve becomes 16 short lines."""
    shapes = []
    for sub in LETTERS.split("Z"):
        points = []
        for op, args in re.findall(r"([MLC])([^MLC]*)", sub):
            n = [float(x) for x in args.split()]
            if op == "C":
                p0, p1, p2, p3 = points[-1], n[0:2], n[2:4], n[4:6]
                for i in range(1, 17):
                    t = i / 16
                    points.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * e
                                        for a, b, c, e in zip(p0, p1, p2, p3)))
            else:
                points.append(tuple(n))
        if points:
            shapes.append([(x * scale, y * scale) for x, y in points])
    return shapes


def logo(px: int, full: bool = False) -> Image.Image:
    """The disc on nothing, or (full) the letters inside the safe zone of a red square."""
    big = 4 * px
    letters = Image.new("1", (big, big))
    for shape in outlines(big / 512):
        one = Image.new("1", (big, big))
        ImageDraw.Draw(one).polygon(shape, fill=1)
        letters = ImageChops.logical_xor(letters, one)
    letters = letters.convert("L").resize((px, px), Image.LANCZOS)
    picture = Image.new("RGBA", (px, px), RED)
    picture.paste((255, 255, 255, 255), (0, 0), letters)
    if not full:
        disc = Image.new("L", (big, big))
        box = [(CENTRE - RADIUS) * big / 512, (CENTRE + RADIUS) * big / 512]
        ImageDraw.Draw(disc).ellipse((box[0], box[0], box[1], box[1]), fill=255)
        picture.putalpha(disc.resize((px, px), Image.LANCZOS))
    return picture


def main() -> None:
    for name, px in (("logo.png", 512), ("icon-512.png", 512), ("icon-192.png", 192), ("tab-icon.png", 128),
                     ("favicon.png", 64)):
        logo(px).save(OUT / name, optimize=True)
    for px in (192, 512):
        square = Image.new("RGBA", (px, px), RED)
        inner = logo(round(px * SAFE), full=True)
        off = (px - inner.width) // 2
        square.paste(inner, (off, off))
        square.save(OUT / f"icon-maskable-{px}.png", optimize=True)
    (OUT / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">\n'
        "  <!-- ADT logo, written by tools/adt_os/brand_assets.py -->\n"
        f'  <circle cx="{CENTRE}" cy="{CENTRE}" r="{RADIUS}" fill="{RED_HEX}"/>\n'
        f'  <path fill="#fff" fill-rule="evenodd" d="{LETTERS}"/>\n</svg>\n', encoding="utf-8")


if __name__ == "__main__":
    main()
