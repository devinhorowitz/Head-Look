"""Draws what head_look_head.script puts on screen into a PNG, to look at without the game: needs Pillow.

    python tools/show_head.py out.png yaw,pitch,roll[,side,near] [...]        side and near in cm
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_pictures  # noqa: E402
from pretend_game import Game  # noqa: E402

GROUND = (70, 78, 72)


def paint(image, item):
    if item["text"]:
        ImageDraw.Draw(image).text((item["x"], item["y"]), item["text"], fill=tuple(item["color"].values())[1:], anchor="mm", font_size=30)
        return
    (x0, y0), (x1, y1), _, (x3, y3) = [tuple(c.values()) for c in item["corners"].values()]
    shape, (a, *color) = make_pictures.SHAPES[item["texture"]], item["color"].values()
    ax, ay, bx, by = x1 - x0, y1 - y0, x3 - x0, y3 - y0
    det = ax * by - ay * bx
    xs, ys = (x0, x1, x3, x1 + bx), (y0, y1, y3, y1 + by)
    pixels = image.load()
    for y in range(max(0, int(min(ys))), min(image.height, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(image.width, int(max(xs)) + 1)):
            u, v = x + 0.5 - x0, y + 0.5 - y0
            s, t = (u * by - v * bx) / det, (v * ax - u * ay) / det
            if 0 <= s < 1 and 0 <= t < 1:
                k = max(0, min(1, shape(4 + 56 * s, 4 + 56 * t))) * a / 255
                pixels[x, y] = tuple(round(p + (c - p) * k) for p, c in zip(pixels[x, y], color))


def main(out, *poses):
    shots = []
    for pose in poses:
        g = Game(options={"lean": False}).head(*map(float, pose.split(","))).run(2500)
        image = Image.new("RGB", (2560, 1440), GROUND)
        for item in g.w.drawn().values():
            paint(image, item)
        shots.append(image.crop((1515, 1010, 1515 + 410, 1440)))
    sheet = Image.new("RGB", (410 * len(shots), 430))
    for i, shot in enumerate(shots):
        sheet.paste(shot, (410 * i, 0))
    sheet.save(out)


main(*sys.argv[1:])
