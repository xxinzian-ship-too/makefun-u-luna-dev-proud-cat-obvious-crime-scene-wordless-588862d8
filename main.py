"""Proud Cat, Obvious Crime Scene: Wordless Picture Contest.

A proud black cat sits beside the evidence: an overturned mug, a wide
coffee spill and a trail of paw prints leading straight to its paws.
Its eyes are closed in smug satisfaction and its chest is puffed out.
There is no lettering anywhere in the picture; the crime scene speaks
for itself.  Drawn with PIL shapes on a 1024x1024 canvas and saved as
``preview.png`` beside this file.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

CANVAS = 1024
MAX_BYTES = 1024 * 1024

WALL = (232, 238, 240)
FLOOR = (196, 164, 128)
FLOOR_LINE = (172, 140, 106)
CAT = (44, 42, 50)
CAT_LIGHT = (70, 66, 80)
CAT_EAR = (214, 140, 150)
NOSE_PINK = (226, 140, 152)
WHISKER = (210, 212, 218)
EYE_LINE = (196, 220, 170)
MUG = (206, 84, 74)
MUG_DARK = (168, 62, 54)
MUG_INSIDE = (120, 44, 38)
COFFEE = (96, 58, 36)
COFFEE_LIGHT = (128, 84, 52)
RUG = (150, 176, 190)
RUG_EDGE = (122, 152, 168)


def draw_room(draw: ImageDraw.ImageDraw) -> None:
    """Pale wall, skirting board, floorboards and a round rug."""
    draw.rectangle([0, 0, CANVAS, 620], fill=WALL)
    draw.rectangle([0, 598, CANVAS, 622], fill=(204, 214, 218))
    draw.rectangle([0, 622, CANVAS, CANVAS], fill=FLOOR)
    for y in range(672, CANVAS, 58):
        draw.line([0, y, CANVAS, y], fill=FLOOR_LINE, width=3)
    for x in range(120, CANVAS, 220):
        draw.line([x, 622, x - 50, CANVAS], fill=FLOOR_LINE, width=2)
    draw.ellipse([120, 700, 904, 1000], fill=RUG_EDGE)
    draw.ellipse([156, 722, 868, 978], fill=RUG)


def draw_window(draw: ImageDraw.ImageDraw) -> None:
    """A window with daylight, so the scene reads as a kitchen."""
    draw.rounded_rectangle([96, 96, 372, 420], 12, fill=(250, 250, 248))
    draw.rectangle([120, 120, 348, 396], fill=(186, 220, 236))
    draw.ellipse([262, 148, 330, 216], fill=(252, 226, 140))
    draw.polygon([(120, 396), (210, 300), (300, 380), (348, 330),
                  (348, 396)], fill=(150, 196, 150))
    draw.line([234, 120, 234, 396], fill=(250, 250, 248), width=12)
    draw.line([120, 258, 348, 258], fill=(250, 250, 248), width=12)
    # A plant on the sill, miraculously still upright.
    draw.polygon([(640, 420), (724, 420), (706, 500), (658, 500)],
                 fill=(196, 110, 76))
    for angle in (-50, -25, 0, 25, 50):
        rad = math.radians(angle - 90)
        tip_x = 682 + 92 * math.cos(rad)
        tip_y = 424 + 92 * math.sin(rad)
        draw.line([682, 424, tip_x, tip_y], fill=(96, 158, 104), width=10)
        draw.ellipse([tip_x - 20, tip_y - 14, tip_x + 20, tip_y + 14],
                     fill=(116, 180, 122))


def coffee_puddle(draw: ImageDraw.ImageDraw, cx: float, cy: float,
                  rx: float, ry: float, rng: random.Random) -> None:
    """An irregular splat built from overlapping ellipses."""
    for _ in range(16):
        angle = rng.uniform(0, math.tau)
        dist = rng.uniform(0, 0.72)
        x = cx + math.cos(angle) * rx * dist
        y = cy + math.sin(angle) * ry * dist
        r = rng.uniform(0.24, 0.5)
        shade = COFFEE if rng.random() < 0.7 else COFFEE_LIGHT
        draw.ellipse([x - rx * r, y - ry * r, x + rx * r, y + ry * r],
                     fill=shade)
    # Satellite droplets flung clear of the main spill.
    for _ in range(12):
        angle = rng.uniform(0, math.tau)
        dist = rng.uniform(1.0, 1.45)
        x = cx + math.cos(angle) * rx * dist
        y = cy + math.sin(angle) * ry * dist
        r = rng.uniform(4, 11)
        draw.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                     fill=COFFEE)


def draw_spill(draw: ImageDraw.ImageDraw) -> None:
    """The main spill plus a thinner stream running toward the cat."""
    rng = random.Random(4242)
    coffee_puddle(draw, 356, 852, 210, 74, rng)
    coffee_puddle(draw, 540, 896, 130, 44, rng)
    draw.polygon([(470, 862), (620, 880), (620, 906), (470, 892)],
                 fill=COFFEE)


def paw_print(draw: ImageDraw.ImageDraw, cx: float, cy: float,
              scale: float, flip: bool) -> None:
    """One coffee paw print: a pad and four toe beans."""
    pad_w, pad_h = 34 * scale, 28 * scale
    draw.ellipse([cx - pad_w / 2, cy - pad_h / 2,
                  cx + pad_w / 2, cy + pad_h / 2], fill=COFFEE)
    offsets = [(-30, -22), (-11, -32), (11, -32), (30, -22)]
    for dx, dy in offsets:
        if flip:
            dx = -dx
        tx, ty = cx + dx * scale, cy + dy * scale
        r = 9 * scale
        draw.ellipse([tx - r, ty - r * 1.25, tx + r, ty + r * 1.25],
                     fill=COFFEE)


def draw_paw_trail(draw: ImageDraw.ImageDraw) -> None:
    """Prints marching from the spill directly to the cat's paws."""
    steps = [
        (452, 806, 1.0, False),
        (528, 842, 1.0, True),
        (596, 806, 0.95, False),
        (656, 844, 0.95, True),
        (700, 800, 0.9, False),
    ]
    for cx, cy, scale, flip in steps:
        paw_print(draw, cx, cy, scale, flip)


def draw_overturned_mug(draw: ImageDraw.ImageDraw) -> None:
    """The mug on its side, mouth toward the spill, handle up."""
    # Body lying horizontally.
    draw.rounded_rectangle([196, 742, 392, 846], 26, fill=MUG)
    draw.rounded_rectangle([196, 742, 392, 782], 20, fill=MUG_DARK)
    # Open mouth as a dark ellipse at the right end.
    draw.ellipse([352, 742, 412, 846], fill=MUG_INSIDE)
    draw.ellipse([366, 758, 404, 830], fill=COFFEE)
    # Base ring at the left end.
    draw.ellipse([182, 752, 224, 836], fill=MUG_DARK)
    # Handle arcing above the body.
    draw.arc([238, 676, 348, 782], start=180, end=360,
             fill=MUG, width=22)
    # A white stripe and a coffee drip down the side.
    draw.rectangle([252, 742, 282, 846], fill=(250, 244, 232))
    draw.polygon([(318, 782), (338, 782), (332, 846), (324, 846)],
                 fill=COFFEE)


def draw_cat_body(draw: ImageDraw.ImageDraw) -> None:
    """Sitting tall with chest puffed out, tail curled round."""
    # Tail sweeping around the front, tip flicked up.
    draw.arc([560, 700, 900, 960], start=330, end=150,
             fill=CAT, width=44)
    draw.ellipse([838, 742, 900, 820], fill=CAT)
    # Haunches and torso.
    draw.ellipse([612, 640, 768, 900], fill=CAT)
    draw.ellipse([700, 640, 856, 900], fill=CAT)
    draw.ellipse([640, 500, 828, 904], fill=CAT)
    # Chest highlight where the fur catches the light.
    draw.ellipse([688, 560, 780, 800], fill=CAT_LIGHT)
    # Straight front legs, planted like a statue.
    draw.rounded_rectangle([684, 700, 728, 912], 20, fill=CAT)
    draw.rounded_rectangle([740, 700, 784, 912], 20, fill=CAT)
    # Front paws, one of them faintly coffee-stained.
    draw.ellipse([670, 888, 742, 932], fill=CAT)
    draw.ellipse([726, 888, 798, 932], fill=CAT)
    draw.ellipse([742, 902, 786, 928], fill=COFFEE)
    for x in (694, 716, 750, 772):
        draw.line([x, 904, x, 924], fill=CAT_LIGHT, width=3)


def draw_cat_head(draw: ImageDraw.ImageDraw) -> None:
    """Chin up, eyes closed in smug triumph, whiskers spread."""
    # Triangular ears with pink inners.
    draw.polygon([(646, 470), (636, 330), (742, 412)], fill=CAT)
    draw.polygon([(822, 470), (832, 330), (726, 412)], fill=CAT)
    draw.polygon([(662, 438), (656, 362), (716, 408)], fill=CAT_EAR)
    draw.polygon([(806, 438), (812, 362), (752, 408)], fill=CAT_EAR)
    # Round head held high.
    draw.ellipse([626, 386, 842, 614], fill=CAT)
    draw.ellipse([664, 470, 804, 612], fill=CAT_LIGHT)
    # Closed, satisfied eyes: two serene downward arcs.
    draw.arc([668, 470, 722, 516], start=15, end=165,
             fill=EYE_LINE, width=7)
    draw.arc([746, 470, 800, 516], start=15, end=165,
             fill=EYE_LINE, width=7)
    # Small pink nose and a self-satisfied mouth.
    draw.polygon([(720, 534), (748, 534), (734, 552)], fill=NOSE_PINK)
    draw.arc([700, 540, 734, 578], start=20, end=120,
             fill=WHISKER, width=5)
    draw.arc([734, 540, 768, 578], start=60, end=160,
             fill=WHISKER, width=5)
    # Whiskers fanning out on both sides.
    for side in (-1, 1):
        base_x = 734 + side * 52
        for dy, tilt in [(-16, -26), (0, 0), (16, 26)]:
            tip_x = base_x + side * 118
            tip_y = 540 + dy + tilt
            draw.line([base_x, 540 + dy, tip_x, tip_y],
                      fill=WHISKER, width=4)


def render() -> Image.Image:
    """Compose the crime scene back to front."""
    image = Image.new("RGB", (CANVAS, CANVAS), WALL)
    draw = ImageDraw.Draw(image)
    draw_room(draw)
    draw_window(draw)
    draw_spill(draw)
    draw_paw_trail(draw)
    draw_overturned_mug(draw)
    draw_cat_body(draw)
    draw_cat_head(draw)
    return image


def main() -> None:
    image = render()
    target = Path(__file__).resolve().parent / "preview.png"
    image.save(target, format="PNG", optimize=True)
    size = target.stat().st_size
    if image.size != (CANVAS, CANVAS):
        raise ValueError(f"unexpected size {image.size}")
    if size > MAX_BYTES:
        raise ValueError(f"preview is {size} bytes, over 1 MiB")
    print(f"wrote {target} {image.size[0]}x{image.size[1]} PNG, {size} bytes")


if __name__ == "__main__":
    main()
