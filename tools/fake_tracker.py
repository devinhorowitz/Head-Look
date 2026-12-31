"""A pretend OpenTrack: fills the same shared memory with a head that moves, so the mod can be tried in the
game without a tracker, and its reader against real Windows memory.

    python tools/fake_tracker.py                    looks left and right, up and down, over and over
    python tools/fake_tracker.py --move still       holds still, straight ahead
    python tools/fake_tracker.py --move jitter      holds still with a tracker's noise (0.3 degrees)
    python tools/fake_tracker.py --move drop        the same as the first, and stops for 1 and for 3 seconds
    python tools/fake_tracker.py --yaw 20           holds the head 20 degrees to the right
    python tools/fake_tracker.py --rate 33          new values 33 times a second, as the Eye Tracker 5 gives

Close OpenTrack first: there is one such memory, and both would write to it. Ctrl+C ends it. In the game,
turn on "Show the values" to see it arrive. It works only on Windows; the tests use its layout anywhere.
"""
import argparse
import math
import random
import struct
import sys
import time

# FTHeap in OpenTrack's freetrackclient/fttypes.h: 108 bytes
LAYOUT = "<Iii6f6f8fi8si"
SIZE = struct.calcsize(LAYOUT)
NAME = "FT_SharedMem"


def heap(count, yaw=0.0, pitch=0.0, roll=0.0, x=0.0, y=0.0, z=0.0, blind=False):
    """The memory for a pose in degrees (right, up and a tilt to the right positive) and centimeters (right, up and
    toward the screen positive). The signs are those of freetrack::pose in proto-ft/ftnoir_protocol_ft.cpp, and for
    the place those an Eye Tracker 5 gives, measured on 2026-12-31: left and away from the screen are positive.
    blind: no face is seen. An Eye Tracker 5 then says zero for everything, and OpenTrack's own numbers go on."""
    r = [math.radians(-yaw), math.radians(-pitch), math.radians(-roll), -x * 10, y * 10, -z * 10]
    return struct.pack(LAYOUT, count & 0xFFFFFFFF, 100, 250, *r, *([0.0] * 6 if blind else r), *[0.0] * 8, 0, b"\0" * 8, 0)


def pose(move, t):
    """yaw, pitch, roll at a time in seconds, or None while the tracker says nothing."""
    if move == "still":
        return 0.0, 0.0, 0.0
    if move == "jitter":
        return tuple(random.gauss(0, 0.3) for _ in range(3))
    if move == "drop" and (6 <= t % 20 < 7 or 12 <= t % 20 < 15):
        return None
    part = t % 10
    if part < 6:
        return 25 * math.sin(part / 6 * 2 * math.pi), 0.0, 0.0
    return 0.0, 15 * math.sin((part - 6) / 4 * 2 * math.pi), 0.0


def open_memory():
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileMappingA.restype = wintypes.HANDLE
    k.CreateFileMappingA.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_char_p]
    k.MapViewOfFile.restype = ctypes.c_void_p
    k.MapViewOfFile.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t]
    handle = k.CreateFileMappingA(wintypes.HANDLE(-1), None, 4, 0, SIZE, NAME.encode())     # PAGE_READWRITE
    view = handle and k.MapViewOfFile(handle, 2, 0, 0, SIZE)                                # FILE_MAP_WRITE
    if not view:
        sys.exit("Windows gave no shared memory: error %d" % ctypes.get_last_error())
    return lambda data: ctypes.memmove(view, data, len(data))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--move", choices=("look", "still", "jitter", "drop"), default="look")
    a.add_argument("--yaw", type=float)
    a.add_argument("--pitch", type=float)
    a.add_argument("--rate", type=float, default=100, help="new values a second")
    a.add_argument("--seconds", type=float, default=0, help="stop after so long")
    a = a.parse_args()
    if sys.platform != "win32":
        sys.exit("this needs Windows; the tests run without it")
    write = open_memory()
    print("sending; Ctrl+C ends it")
    count, start, now, said = 0, time.perf_counter(), (0.0, 0.0, 0.0), -1.0
    try:
        while True:
            t = time.perf_counter() - start
            if a.seconds and t > a.seconds:
                break
            if t - said >= 1 / a.rate:
                said = t
                now = (a.yaw or 0.0, a.pitch or 0.0, 0.0) if a.yaw is not None or a.pitch is not None else pose(a.move, t)
            if now:                                         # like OpenTrack, it counts on between new values
                count += 1
                write(heap(count, *now))
            time.sleep(0.004)
    except KeyboardInterrupt:
        pass
    write(heap(count + 1))


if __name__ == "__main__":
    main()
