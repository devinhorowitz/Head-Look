"""The reader for OpenTrack, against the memory that tools/fake_tracker.py fills; and what the mod promises
other readers. tools/test_windows.py has the same reader on real Windows memory."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fake_tracker  # noqa: E402
from pretend_game import CORE, READER, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "left is right": (READER, "pose.yaw, pose.pitch, pose.roll = -math.deg(yaw)", "pose.yaw, pose.pitch, pose.roll = math.deg(yaw)"),
    "up is down": (READER, "-math.deg(yaw), -math.deg(pitch)", "-math.deg(yaw), math.deg(pitch)"),
    "reads the raw pose": (READER, "float yaw, pitch, roll, x, y, z;\n                float raw_yaw, raw_pitch, raw_roll, raw_x, raw_y, raw_z;",
                           "float raw_yaw, raw_pitch, raw_roll, raw_x, raw_y, raw_z;\n                float yaw, pitch, roll, x, y, z;"),
    "an old pose counts": (READER, "if counted == 0 or now - counted > STILL_MS then return false end", ""),
    "looks for OpenTrack every frame": (READER, "next_look = now + LOOK_MS", "next_look = now"),
    "doesn't let go of the memory": (READER, 'RegisterScriptCallback("actor_on_net_destroy", reader.close)', ""),
    "takes what isn't a number": (READER, "return v == v and v > -most and v < most and v or nil", "return v"),
    "crashes without the library": (READER, "if not k32 or not (heap or open(now)) then return false end", "if not (heap or open(now)) then return false end"),
    "lets go at once": (CORE, "local HOLD_MS = 1500", "local HOLD_MS = 0"),
    "never lets go": (CORE, "return reader ~= nil and now - seen_at <= HOLD_MS", "return true"),
    "a broken reader stops the mod": (CORE, "local ok, there = pcall(r.poll, pose, now)", "local ok, there = true, r.poll(pose, now)"),
    "swapping doesn't work": (CORE, 'if s["invert_" .. axis] then x = -x end', ""),
}


def layout():
    check("108 bytes", fake_tracker.SIZE == 108)
    v = struct.unpack(fake_tracker.LAYOUT, fake_tracker.heap(7, yaw=90, pitch=90, x=1))
    check("the count first", v[0] == 7)
    near("to the right is minus", v[3], -1.5708, 1e-4)
    near("up is minus", v[4], -1.5708, 1e-4)
    near("millimeters", v[6], 10, 1e-6)


def directions():
    for axis, look in (("yaw", "view_yaw"), ("pitch", "view_pitch")):
        for way in (1, -1):
            g = Game().head(**{axis: 15 * way}).run(1500)
            check("%s %d" % (axis, way), g.look[look] * way > 5, g.look[look])
            g = Game(options={"invert_" + axis: True}).head(**{axis: 15 * way}).run(1500)
            check("%s %d, swapped" % (axis, way), g.look[look] * way < -5, g.look[look])
    g = Game(options={"feel": "bodycam", "lean": False}).head(roll=20).run(1500)
    near("a tilt to the right", g.look.tilt, 5)


def comes_and_goes():
    """OpenTrack may start before the game, after it, or never, and stop at any time."""
    g = Game(tracker=False).run(5000)
    check("looks every two seconds, not every frame", 2 <= g.w.looks <= 4, g.w.looks)
    g.connect().head(20).run(4500)
    near("found once it runs", g.look.view_yaw, turned(20))
    g.stop().run(1200)
    near("a gap holds the view", g.look.view_yaw, turned(20))
    g.connect().run(500)
    near("and it goes on", g.look.view_yaw, turned(20))
    g.stop().run(2500)
    near("a longer one lets it go", g.look.view_yaw, 0, 0.05)
    check("the turns are gone too", g.run(1500).look.turns == 0)
    g.connect().run(1500)
    near("back again", g.look.view_yaw, turned(20))
    check("the same memory all along", g.w.opened == 1 and g.w.closed == 0, g.w.opened, g.w.closed)
    g.w.leave()
    check("let go of at the end", g.w.closed == 1)


def an_old_pose():
    """The memory is still there from a run of OpenTrack that is over: nobody's head is turned."""
    g = Game(tracker=False)
    import ctypes
    ctypes.memmove(g.memory, fake_tracker.heap(99, yaw=40), fake_tracker.SIZE)
    g.connect().stop().run(4000)
    near("the view is the aim", g.look.view_yaw, 0, 0)


def nonsense():
    g = Game().head(20).run(1000)
    for bad in (float("nan"), 1e30, float("-inf")):
        g.w.tracker = lambda now, bad=bad: _write(g, bad)
        g.run(400)
        check("held, then let go", abs(g.look.view_yaw - turned(20)) < 0.5, g.look.view_yaw)
    g.run(3000)
    near("at rest", g.look.view_yaw, 0, 0.05)
    check("no error", "!" not in g.log, g.log)
    g = Game(setup="W.no_kernel = true").head(20).run(3000)
    check("no Windows library: no turn and no error", g.look.view_yaw == 0 and "!" not in g.log, g.log)


def _write(g, bad):
    import ctypes
    g.count += 4
    data = bytearray(fake_tracker.heap(g.count))
    struct.pack_into("<f", data, 12, bad)
    ctypes.memmove(g.memory, bytes(data), fake_tracker.SIZE)


def other_readers():
    g = Game(tracker=False).do("""
        head_look.add_reader({ name = "broken", poll = function() error("oh") end })
        head_look.add_reader({ name = "mine", poll = function(pose, now) pose.yaw, pose.pitch, pose.roll = 20, 0, 0 return true end })
    """).run(1500)
    near("another source of the head's pose", g.look.view_yaw, turned(20))
    check("the broken one is left out, and said so once", g.log.count("broken failed and is not used any more") == 1, g.log)


run([layout, directions, comes_and_goes, an_old_pose, nonsense, other_readers], MUTANTS)
