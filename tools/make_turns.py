"""Writes the camera turns in gamedata/anims/head_look: one of 0.1 radians to the right, one up and one that
tilts to the right; and two that move it by 0.1 meters, up and ahead. Each holds still from its first moment and never ends.

    python tools/make_turns.py            write them
    python tools/make_turns.py --check    only see whether the files are what this would write

The format is the engine's COMotion, version 5 (xrEngine/motion.cpp, Envelope.cpp and envelope.h): one
chunk with a name, the first and last frame, the frame rate, and six curves (position x, y, z; heading,
pitch, bank). A curve with one key has that value at all times. The signs come from setXYZi in
xrCore/_matrix.h; tools/test_engine.py checks them against numbers from the engine's own code.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(os.path.dirname(HERE), "gamedata", "anims", "head_look")
ANGLE, METERS = 0.1, 0.1
X, Y, Z, HEADING, PITCH, BANK = range(6)
TURNS = {"yaw": (HEADING, ANGLE), "pitch": (PITCH, -ANGLE), "roll": (BANK, -ANGLE), "rise": (Y, METERS), "ahead": (Z, METERS)}
CHUNK, VERSION, CONSTANT, STEPPED = 0x1100, 5, 1, 4


def curve(value):
    # behavior before and after, the number of keys, then for each: value, time, shape
    return struct.pack("<BBH", CONSTANT, CONSTANT, 1) + struct.pack("<ffB", value, 0.0, STEPPED)


def turn(name):
    channel, value = TURNS[name]
    body = ("head_look_" + name).encode() + b"\0" + struct.pack("<iifH", 0, 30, 30.0, VERSION)
    body += b"".join(curve(value if i == channel else 0.0) for i in range(6))
    return struct.pack("<II", CHUNK, len(body)) + body


def read(data):
    """The other way, as the engine reads it: the six values, or an error."""
    chunk, size = struct.unpack_from("<II", data)
    assert chunk == CHUNK and size == len(data) - 8, "chunk"
    at = data.index(b"\0", 8) + 1
    first, last, fps, version = struct.unpack_from("<iifH", data, at)
    assert last > first and fps > 0 and version == VERSION, "header"        # a length of 0 would divide by it
    at += 14
    values = []
    for _ in range(6):
        _, _, keys = struct.unpack_from("<BBH", data, at)
        assert keys == 1, "keys"
        value, _, shape = struct.unpack_from("<ffB", data, at + 4)
        assert shape == STEPPED, "shape"                                    # any other shape has 14 more bytes
        values.append(value)
        at += 13
    assert at == len(data), "bytes left over"
    return values


def path(name):
    return os.path.join(FOLDER, name + ".anm")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        wrong = [n for n in TURNS if not os.path.isfile(path(n)) or open(path(n), "rb").read() != turn(n)]
        sys.exit("not as written here: " + ", ".join(wrong) if wrong else 0)
    os.makedirs(FOLDER, exist_ok=True)
    for n in TURNS:
        with open(path(n), "wb") as f:
            f.write(turn(n))
        print(path(n), len(turn(n)), "bytes")
