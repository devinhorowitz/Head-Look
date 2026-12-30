"""Draws the mod's icon, docs/media/icon.png: the head as head_look_head.script puts it on screen. Needs Pillow.

    python tools/make_icon.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import ROOT, Game  # noqa: E402

POSE = dict(yaw=-32, pitch=-9, roll=0)
SIZE, FINE = 1024, 3                                # drawn three times as large, for smooth edges
GROUND, LETTER = (30, 31, 34), 76
SHAPES = {"white": (0, 1, 2, 3), "left": (1, 2, 3), "right": (0, 3, 2)}      # which corners of its rectangle are painted


def main(out):
    big = SIZE * FINE
    g = Game(options={"lean": False, "head_size": 250}, setup="W.width, W.height = %d, %d" % (big * 2, big * 2)).head(**POSE).run(2500)
    items = list(g.w.drawn().values())
    disc = [tuple(c.values()) for c in next(i for i in items if i["texture"] == "disc")["corners"].values()]
    x0, y0, side = disc[0][0], disc[0][1], disc[2][0] - disc[0][0]
    cut, k = 0.02, 1 / (1 - 2 * 0.02) * big / side      # a little less than its place on screen

    def at(x, y):
        return ((x - x0 - cut * side) * k, (y - y0 - cut * side) * k + 0.03 * big)            # room for the Z
    image = Image.new("RGB", (big, big), GROUND)
    draw = ImageDraw.Draw(image)
    for i in items:
        if i["texture"] in SHAPES:
            corners = [at(*c.values()) for c in i["corners"].values()]
            alpha, *color = i["color"].values()
            if alpha > 100:
                draw.polygon([corners[n] for n in SHAPES[i["texture"]]], fill=tuple(color))
    font = ImageFont.truetype("arialbd.ttf", LETTER * FINE)
    for i in items:
        if i["text"] and list(i["color"].values())[1] == 255:
            x, y = at(i["x"], i["y"])
            draw.text((x, y), i["text"], fill="white", anchor="mm", font=font)
    image.resize((SIZE, SIZE), Image.LANCZOS).save(out, optimize=True)


main(os.path.join(ROOT, "docs", "media", "icon.png"))
