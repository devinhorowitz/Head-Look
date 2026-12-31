"""Records what OpenTrack sends, to see afterwards where a tracker loses the face or misreads it. It only reads, and the
file stays on this computer.

    python tools/record_head.py build/limits.csv 60             for 60 seconds
    python tools/record_head.py build/limits.csv Anomaly        until no program of that name runs any more; it waits for one first

A line: seconds, OpenTrack's count, its yaw, pitch, roll (radians), x, y, z (mm), and the tracker's own six.
"""
import ctypes
import struct
import subprocess
import sys
import threading
import time
from ctypes import wintypes

LAYOUT = "<Iii6f6f"
EVERY = 0.01                    # a tracker sends 33 to 60 poses a second
WAIT = 180                      # seconds for the program to appear


def memory():
    k = ctypes.WinDLL("kernel32")
    k.OpenFileMappingA.restype = wintypes.HANDLE
    k.MapViewOfFile.restype = ctypes.c_void_p
    k.MapViewOfFile.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t]
    file = k.OpenFileMappingA(4, False, b"FT_SharedMem")
    view = file and k.MapViewOfFile(file, 4, 0, 0, 108)
    return view or sys.exit("OpenTrack isn't running, or its output isn't freetrack")


def runs(name):
    return name.lower() in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower()


def main(path, until):
    view, start = memory(), time.perf_counter()
    seconds = float(until) if until.replace(".", "", 1).isdigit() else None
    lines, over = 0, threading.Event()

    def watch():                # beside the recording: asking Windows takes up to a second
        seen = False
        while not over.is_set():
            there = runs(until)
            if not there and (seen or time.perf_counter() - start > WAIT):
                over.set()
            seen = seen or there
            over.wait(5)

    if seconds is None:
        threading.Thread(target=watch, daemon=True).start()
    with open(path, "w", encoding="ascii") as f:
        while True:
            now = time.perf_counter() - start
            if over.is_set() or (seconds is not None and now >= seconds):
                break
            v = struct.unpack(LAYOUT, ctypes.string_at(view, struct.calcsize(LAYOUT)))
            f.write("%.3f,%d,%s\n" % (now, v[0], ",".join("%.5g" % x for x in v[3:])))
            lines += 1
            time.sleep(EVERY)
    print("%d lines in %.0f seconds: %s" % (lines, now, path))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
