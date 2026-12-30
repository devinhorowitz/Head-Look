"""head_look_math.script by itself: the curve from the head to the view, and the smoothing."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import MATH, L, check, near, run, source  # noqa: E402

MUTANTS = {
    "no soft center": (MATH, "return 1 - (1 - CENTER) * tanh(r) / r", "return 1"),
    "a dead center": (MATH, "local CENTER = 0.45", "local CENTER = 0"),
    "each axis by itself": (MATH, "sqrt(yaw * yaw + pitch * pitch)", "abs(yaw)"),
    "left is right": (MATH, "return turn < 0 and -a or a", "return a"),
    "past the largest turn": (MATH, "    if a > soft then a", "    if false then a"),
    "smoothing slows a fast turn": (MATH, " + 0.25 * abs(f.v)", ""),
    "no smoothing": (MATH, "    f.x = f.x + (x - f.x) * share(hz)\n", "    f.x = x\n"),
    "smoothing by the frame": (MATH, "1 - exp(-2 * math.pi * hz * dt)", "min(1, hz * 0.04)"),
}


def load():
    lua = L.LuaRuntime()
    lua.execute(source(MATH))
    return lua.globals()


def curve():
    m = load()
    turn = lambda x, y=0: x * m.easing(x, y, 6)  # noqa: E731
    slopes = [(turn(x / 10 + 0.05) - turn(x / 10 - 0.05)) / 0.1 for x in range(-300, 301)]
    near("straight ahead is straight ahead", m.shape(0, 2, 60) + abs(m.easing(0, 0, 6) - 0.45), 0, 1e-9)
    check("never loose: the center moves the view too", min(slopes) > 0.44, min(slopes))
    near("less of it straight ahead", slopes[300], 0.45, 0.01)
    near("the full strength further out", slopes[-1], 1, 0.01)
    check("never a pull: the strength changes by a tenth a degree at most, on average over one",
          max(abs(q - p) for p, q in zip(slopes, slopes[10:])) < 0.1, max(abs(q - p) for p, q in zip(slopes, slopes[10:])))
    check("and only grows on the way out", all(q >= p - 1e-9 for p, q in zip(slopes[300:], slopes[301:])))
    near("the same every way", m.easing(3, 4, 6), m.easing(5, 0, 6), 1e-9)
    near("and to the other side", m.easing(-4, -3, 6), m.easing(5, 0, 6), 1e-9)
    near("no soft center: the same strength everywhere", m.easing(1, 0, 0), 1, 0)
    last = 0
    for i in range(0, 1200):
        x = i / 10
        y = m.shape(x, 2, 60)
        check("it only grows", y >= last - 1e-9, x, y)
        check("without a step", y - last <= 0.2 + 1e-9, x, y - last)
        check("never past the most", y < 60 + 1e-9, y)
        near("the same to the left", m.shape(-x, 2, 60), -y, 1e-9)
        last = y
    near("twice the head's turn", m.shape(20, 2, 60), 40, 1e-6)
    check("nearly the most", last > 59, last)
    before = [m.shape(x / 100, 2, 60) for x in range(0, 3000)]
    bends = [abs(before[i + 1] - 2 * before[i] + before[i - 1]) for i in range(1, len(before) - 1)]
    check("no corner", max(bends) < 1e-3, max(bends))
    near("a largest turn of 0", m.shape(30, 2, 0), 0, 0)


def follow(m, lua, smooth, dt, path):
    f, out = lua.table(), []
    for x in path:
        out.append(m.smoothed(f, x, dt, smooth))
    return out


def smoothing():
    lua = L.LuaRuntime()
    lua.execute(source(MATH))
    m = lua.globals()
    random.seed(1)
    noise = [random.gauss(0, 0.3) for _ in range(2000)]
    spread = lambda v: (sum(x * x for x in v[200:]) / len(v[200:])) ** 0.5  # noqa: E731
    check("a still head is steadier", spread(follow(m, lua, 0.4, 0.016, noise)) < 0.6 * spread(noise), spread(follow(m, lua, 0.4, 0.016, noise)))
    check("more smoothing, more so", spread(follow(m, lua, 0.8, 0.016, noise)) < 0.6 * spread(follow(m, lua, 0.4, 0.016, noise)))
    near("none is none", spread(follow(m, lua, 0, 0.016, noise)), spread(noise), 1e-9)
    # a turn of 25 degrees in a third of a second: how far behind is the view?
    def lag(smooth, dt):
        path = [min(25, max(0, (i * dt - 0.2) * 75)) for i in range(int(1.2 / dt))]
        return max(a - b for a, b in zip(path, follow(m, lua, smooth, dt, path)))
    check("a quick turn isn't held up", lag(0.4, 0.016) < 3.5, lag(0.4, 0.016))
    check("even with a lot of it", lag(0.8, 0.016) < 7, lag(0.8, 0.016))
    # an unhurried look aside, 20 degrees in a second: how long until the view is halfway, after the head?
    def late(smooth, dt=0.004):
        path = [20 * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, i * dt - 0.2)))) for i in range(int(1.6 / dt))]
        half = lambda v: next(i for i, x in enumerate(v) if x >= 10) * dt * 1000  # noqa: E731
        return half(follow(m, lua, smooth, dt, path)) - half(path)
    check("an unhurried one is hardly late", late(0.5) < 18, late(0.5))
    near("the same at 30 and at 144 frames a second", lag(0.4, 1 / 30), lag(0.4, 1 / 144), 1.2)


def helpers():
    m = load()
    near("toward", m.toward(0, 1, 0.3), 0.3, 1e-9)
    near("and not past", m.toward(0.9, 1, 0.3), 1, 0)
    near("back", m.toward(1, 0, 0.3), 0.7, 1e-9)
    near("smoothstep", m.smoothstep(0.5), 0.5, 1e-9)
    near("its ends", m.smoothstep(-1) + m.smoothstep(2), 1, 0)
    near("the same field of view", m.gun_ratio(60, 60), 1, 1e-9)
    near("GAMMA's usual ones", m.gun_ratio(75, 37.35), 2.27, 0.01)


run([curve, smoothing, helpers], MUTANTS)
