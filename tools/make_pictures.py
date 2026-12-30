"""Writes the four small pictures in gamedata/textures/ui/head_look, which head_look_head.script draws the head with:
white, a disc, and two right-angled triangles. All are white; the script gives them their color.

    python tools/make_pictures.py            write them
    python tools/make_pictures.py --check    only see whether the files are what this would write

They are plain 32-bit DDS files, 64 by 64. The script takes only what is between 4 and 60, so each picture
goes on into its margin.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(os.path.dirname(HERE), "gamedata", "textures", "ui", "head_look")
SIZE = 64
SHAPES = {                                          # how much of a pixel with its middle at x, y is painted
    "white": lambda x, y: 1,
    "disc": lambda x, y: 28 - ((x - 32) ** 2 + (y - 32) ** 2) ** 0.5,
    "left": lambda x, y: x + y - 64 + 0.5,          # the right angle at the bottom right
    "right": lambda x, y: y - x + 0.5,              # ... at the bottom left
}


def path(name):
    return os.path.join(FOLDER, name + ".dds")


def picture(name):
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, SIZE, SIZE, SIZE * 4, 0, 0)
    head += struct.pack("<2I4x5I", 32, 0x41, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack("<I16x", 0x1000)
    alpha = (max(0, min(255, round(255 * SHAPES[name](x + 0.5, y + 0.5)))) for y in range(SIZE) for x in range(SIZE))
    return head + b"".join(b"\xff\xff\xff" + bytes([a]) for a in alpha)


if __name__ == "__main__":
    for name in SHAPES:
        if "--check" in sys.argv:
            if open(path(name), "rb").read() != picture(name):
                sys.exit(name + " differs")
        else:
            os.makedirs(FOLDER, exist_ok=True)
            open(path(name), "wb").write(picture(name))
