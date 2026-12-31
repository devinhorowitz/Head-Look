"""At the edge of what the tracker sees, and with a strong tilt, the turn is misread: the view has to stay where it was."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CORE, EDGE, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "believes everything": (EDGE, "local much = trust(", "local much = 1 or trust("),
    "never on the left": (EDGE, "math.atan2(math.abs(side), away)", "math.atan2(side, away)"),
    "the edge is a wall": (EDGE, "local WIDE = 2 ", "local WIDE = 0.01 "),
    "a tilt doesn't matter": (EDGE, "local much = 1 - head_look_math.reach(math.abs(tilt), TILT, TILTED)", "local much = 1"),
    "only a tilt to the right": (EDGE, "head_look_math.reach(math.abs(tilt), TILT", "head_look_math.reach(tilt, TILT"),
    "a lean's tilt is too much": (EDGE, "local TILT, TILTED = 32, 42", "local TILT, TILTED = 15, 25"),
    "never makes up for it": (EDGE, "(1 - math.exp(-dt / BACK))", "0"),
    "makes up for it at once": (EDGE, "local BACK = 0.3 ", "local BACK = 0.001 "),
    "makes up for it out there": (EDGE, "local rest = 1 - much * (", "local rest = 1 - ("),
    "any tracker counts from itself": (EDGE, "if side and away and away > NEAREST and away < FARTHEST then", "if side and away then"),
    "can't be turned off": (EDGE, "    if edge <= 0 then return 1 end\n", ""),
    "the center key keeps the rest": (CORE, "    head_look_edge.settle(pose)\n", ""),
    "the rest outlives the center key": (EDGE, "    gap.yaw, gap.pitch = 0, 0\nend", "end"),
    "another tracker gets the rest": (CORE, "                head_look_edge.forget()\n", ""),
    "the tilt counts from level": (CORE, "pose.roll - center.roll, s.edge", "pose.roll, s.edge"),
}
PLAIN = {"lean": False, "zoom": False}
MIDDLE = 16


def at(degrees, yaw=0, away=60):
    """The body so far to the side that the face is seen this many degrees off the tracker's middle."""
    return away * math.tan(math.radians(degrees)) - 10 * math.sin(math.radians(yaw))


def shifts(g, start, end, yaws, ms=500):
    """Shifts evenly from one angle to another, while the tracker reads one turn and then another. Returns the views on the way."""
    seen = []
    for i in range(ms // 16 + 1):
        part = min(1, i * 16 / ms)
        yaw = yaws[0] + (yaws[1] - yaws[0]) * part
        g.head(yaw, side=at(start + (end - start) * part, yaw)).run(16)
        seen.append(g.look.view_yaw)
    return seen


def nobody_looks_away():
    """What an Eye Tracker 5 did on 2026-12-31: 15 degrees to the right at 17 degrees, 5 to the left at 21."""
    for way in (-1, 1):
        g = Game(options=PLAIN)
        shifts(g, 0, 15.9 * way, (0, -8 * way), 800)
        g.run(1500)
        before = g.look.view_yaw
        near("still believed", before, turned(-8 * way), 0.3)
        swing = shifts(g, 15.9 * way, 21 * way, (-8 * way, 14 * way)) + [g.run(2000).look.view_yaw]
        check("the view stays", max(abs(v - before) for v in swing) < 14, way, before, min(swing), max(swing))
        still = g.look.view_yaw
        g.head(-20 * way, side=at(21 * way, -20 * way)).run(1500)
        near("whatever the tracker says", g.look.view_yaw, still, 0.5)
        shifts(g, 21 * way, 0, (14 * way, 0))
        near("and nothing is left of it", g.run(3000).look.view_yaw, 0, 0.3)
    g = Game(options={**PLAIN, "edge": 0})
    g.head(20, side=at(25, 20)).run(2000)
    near("turned off", g.look.view_yaw, turned(20), 0.1)


def in_the_middle():
    """Nothing is changed there, not by a hair."""
    for side in (-14, 0, 14):
        for roll in (0, 28):
            with_it, without = (Game(options={**PLAIN, "edge": e}) for e in (MIDDLE, 0))
            for yaw, pitch in ((20, 10), (-25, -12), (5, 0)):
                lag = [g.head(yaw, pitch, roll, side=at(side, yaw) - (13 if roll else 0) * (side > 0)).run(1500).look.view_yaw for g in (with_it, without)]
                near("the same view: %s %s" % (side, roll), lag[0], lag[1], 1e-3)


def tilted():
    for way in (1, -1):
        g = Game(options=PLAIN)
        g.head(10, 5).run(1500)
        yaw, pitch = g.look.view_yaw, g.look.view_pitch
        g.head(10, 5, 45 * way).run(500).head(-15, -10, 50 * way, side=-10 * way).run(1500)
        near("a strong tilt holds the turn", g.look.view_yaw, yaw, 0.6)
        near("up and down too", g.look.view_pitch, pitch, 0.6)
        g.head(-15, -10).run(33)
        check("back gently", abs(g.look.view_yaw - yaw) < 12, g.look.view_yaw, yaw)
        near("and all the way", g.run(3000).look.view_yaw, turned(-15, -10), 0.6)
    g = Game(options=PLAIN).head(0, 0, 30).run(300).do("head_look.recenter()")
    near("counted from how the head is held", g.head(12, 0, 45).run(2000).look.view_yaw, turned(12), 0.3)


def little_by_little():
    """No step in how much is believed, or the view would jerk to a stop."""
    trust = Game().lua.globals().head_look_edge.trust
    for tilt, angle in ((0, None), (None, 0)):
        some = [trust(60 * math.tan(math.radians(angle if angle is not None else a / 10)), 60, tilt if tilt is not None else a / 5, MIDDLE) for a in range(0, 250)]
        check("less and less", all(b <= a for a, b in zip(some, some[1:])) and some[0] == 1 and some[-1] == 0, some[0], some[-1])
        check("without a step", max(a - b for a, b in zip(some, some[1:])) < 0.1)


def and_back():
    g = Game(options=PLAIN)
    g.head(0, side=at(22)).run(500).head(20, side=at(22, 20)).run(500)
    near("held", g.look.view_yaw, 0, 0.1)
    seen = [g.head(20).run(16).look.view_yaw for _ in range(150)]
    check("it takes a moment", seen[5] < 0.6 * turned(20), seen[5])
    check("without a jump", max(b - a for a, b in zip(seen, seen[1:])) < 4, seen[:20])
    near("and is there", seen[-1], turned(20), 0.3)


def the_center_key_out_there():
    g = Game(options=PLAIN)
    g.head(0, side=at(22)).run(500).head(20, side=at(22, 20)).run(800).do("head_look.recenter()")
    g.run(1500)
    near("straight ahead", g.look.view_yaw, 0, 0.1)
    near("and it stays that", g.head(20).run(2500).look.view_yaw, 0, 0.1)


def other_trackers():
    g = Game(options=PLAIN)
    g.head(20, side=at(25, 20), near=50).run(2000)                      # one that counts from where the head was centered
    near("one that doesn't count from itself is believed", g.look.view_yaw, turned(20), 0.1)
    g = Game(options=PLAIN)
    g.head(0, side=at(22)).run(500).head(25, side=at(22, 25)).run(500).stop().run(2500)
    g.head(10, side=at(22, 10)).connect().run(5000)
    near("a new one begins afresh", g.look.view_yaw, turned(10), 0.3)


if __name__ == "__main__":
    run([nobody_looks_away, in_the_middle, tilted, little_by_little, and_back, the_center_key_out_there, other_trackers], MUTANTS)
