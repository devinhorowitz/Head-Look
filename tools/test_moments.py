"""Moments in which a mistake costs the player's life: the tracker drops out in the open, one reading is wrong, the body
isn't still while the sights are up, the game stutters."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import BODY, CAMERA, CORE, EDGE, READER, STEP, ZOOM, Game, check, near, run  # noqa: E402

MUTANTS = {
    "OpenTrack is back in 200 ms": (READER, "glides = since < BACK_MOST_MS and not", "glides = false and not"),
    "waits for a still head": (READER, "local BACK_MOST_MS = 500 ", "local BACK_MOST_MS = 1e9 "),
    "a glide is broken off": (CORE, "    local share = glides\n    glides = false\n    local far = 0\n    for axis, was in pairs(head) do far = max(far, abs(from_center(axis) - was)) end\n", "    local share = glides\n    glides = false\n    local far = 0\n    for axis, was in pairs(head) do far = max(far, abs(from_center(axis) - was)) end\n    if far < 3 then return end\n"),
    "the zoom jumps in a stutter": (CORE, "local dt = hitch and AFTER_GAP or", "local dt ="),
    "rushes to another reader": (CORE, "    glides = 1                                                          -- it may be another reader\n", ""),
    "rushes to a found face": (CORE, "if quiet > BLINK then glides = 1 end", ""),
    "rushes after a stutter": (CORE, "    if hitch then glides = 1 end\n", ""),
    "a short stutter is none": (CORE, "or gap >= HITCH_MS and gap > HITCH * last_gap", ""),
    "rushes to the new center": (CORE, "    glides = 1\n    head_look_body.forget()", "    head_look_body.forget()"),
    "glides all the time": (CORE, "if quiet > BLINK then glides = 1 end", "glides = 1"),
    "leans out again on return": (CORE, "head_look_lean.follow(actor, lean,", "head_look_lean.follow(actor, head.roll,"),
    "the menu ends the zoom": (CORE, "head_look_zoom.lend_back()", "head_look_zoom.give_back()"),
    "the zoom ignores walls": (ZOOM, "    taken = ok and off or 0\n", "    taken = 0\n"),
    "a wall in every mode": (ZOOM, 'console:get_integer("g_nearwall") ~= 1 or', ""),
    "a wall at any gun's distance": (CAMERA, "gun[name] = ini:line_exist(section, name) and ini:r_float(section, name) or usual", "gun[name] = usual"),
    "a wall isn't in the aim": (ZOOM, "    fov = math.max(1, fov - taken * 83)\n", ""),
    "believes the zeros": (READER, "if none and fills then blind = now end", ""),
    "believes OpenTrack too soon": (READER, "local BACK_MS = 200", "local BACK_MS = 1"),
    "sits by the wrong place": (CORE, "    if fresh and pose.own ~= own then", "    if false then"),
    "a wall out there stops the way home": (STEP, "then outward, idle = not outward, 0 end", "then outward = not outward end"),
    "slides along the wall": (STEP, "local SLIDES = 0.8 ", "local SLIDES = -9 "),
    "pushes again and again": (STEP, "            wall = { x = vx, z = vz, out = out, rx = rx, rz = rz }\n", ""),
    "slow to see a wall": (STEP, "local STUCK = 0.2 ", "local STUCK = 0.35 "),
    "a wall on every side": (STEP, "local TURNED = 0.9 ", "local TURNED = -2 "),
    "a wall on the other side": (STEP, "to * wall.out <= 0 or", ""),
    "a wall moves the corner": (STEP, "if not rest_x or ours > 0 then rest_x, rest_z = x, z end", "if not rest_x or ours > 0 then rest_x, rest_z = x, z spot.x, spot.z = x, z end"),
    "stays in the open": (CORE, "elseif s.step and unseen >= UNSEEN_FOR and", "elseif false and"),
    "leans on without a face": (CORE, "if s.lean and not why and unseen < UNSEEN_FOR and", "if s.lean and not why and"),
    "zooms on without a face": (CORE, "s.zoom and seen_lately and", "s.zoom and not why and"),
    "hides at once": (CORE, "local UNSEEN_FOR = 1.5", "local UNSEEN_FOR = 0"),
    "walks behind a menu": (CORE, "and unseen >= UNSEEN_FOR and not why_not(actor) then", "and unseen >= UNSEEN_FOR then"),
    "forgets the corner": (CORE, "if readers[i] ~= last_reader or now - seen_at > AWAY_MS then", "if true then"),
    "never learns anew": (CORE, "if readers[i] ~= last_reader or now - seen_at > AWAY_MS then", "if readers[i] ~= last_reader then"),
    "no slack": (BODY, "local SLACK = 1 ", "local SLACK = 0 "),
    "fidgets": (STEP, "local OUT, HOME = 0.12, 0.03", "local OUT, HOME = 0.03, 0.03"),
    "ends before it stands": (STEP, "left < THERE and still or", "left < THERE or"),
    "taps the keys": (STEP, "if rolls then return end", "if (ex - gx) * ex + (ez - gz) * ez <= 0 then return end"),
    "holds on to a stale pose": (CORE, "        if not pose.lost then                                           -- a pose", "        if true then                                                    -- a pose"),
    "believes a wrong turn": (EDGE, "local TURN, TURN_FREE = 400, 5", "local TURN, TURN_FREE = 1e9, 5"),
    "believes a wrong place": (EDGE, "local MOVE, MOVE_FREE = 150, 3", "local MOVE, MOVE_FREE = 1e9, 3"),
    "believes an arm's turn": (EDGE, "local SWUNG, SWING_MS = 55,", "local SWUNG, SWING_MS = 1e9,"),
    "takes a quick peek for an arm": (EDGE, "local SWUNG, SWING_MS = 55,", "local SWUNG, SWING_MS = 35,"),
    "believes an arm's place": (EDGE, "local CAME, CAME_MS = 11,", "local CAME, CAME_MS = 1e9,"),
    "takes any lean in for an arm": (EDGE, "local CAME, CAME_MS = 11, 150", "local CAME, CAME_MS = 11, 1e9"),
    "goes by the arm's first moments": (EDGE, "local BEFORE_MS = 700", "local BEFORE_MS = 200"),
    "forgets the lean before the arm": (CORE, "    return x > 0 and max(0, min(x, was)) or min(0, max(x, was))", "    return 0"),
    "asks OpenTrack's own numbers": (CORE, "local still = fresh and pose.still or quiet", "local still = quiet"),
    "an arm for ever": (CORE, "before, judged = nil, false", "judged = false"),
    "rushes back from a held pose": (READER, "far > math.rad(FAR) then blind = now end", "false then end"),
    "waits though the head is still there": (READER, "GONE_MS, FAR = 150, 10", "GONE_MS, FAR = 150, 0"),
    "a stutter is a lost face": (READER, "and now - polled < GONE_MS and far", "and far"),
    "never believes it": (EDGE, "local t = (now - sure.at) / 1000", "local t = 0"),
}
ALL = {"step": True}
PEEK = dict(yaw=8, roll=20, side=11, near=0)


def peeking(**more):
    g = Game(options={**ALL, **more}).set(walk_key=56).head(**PEEK).run(2500)
    check("out in the open", g.w.x > 100.2 and g.w.lean > 5, g.w.x, g.w.lean)
    return g


def hidden(g, what):
    check(what + ": behind the corner", abs(g.w.x - 100) < 0.045 and abs(g.w.lean) < 0.5, g.w.x, g.w.lean)


def the_tracker_drops_out():
    for how in ("face", "zeros", "program"):
        for seconds in (0.3, 1, 4, 20):
            g = peeking()
            x, lean = g.w.x, g.w.lean
            if how == "face":
                g.lost = True
            elif how == "zeros":
                g.blind = True
            else:
                g.stop()
            at, view = len(g.w.trace), g.look.view_yaw
            g.run(int(1000 * seconds))
            swing = max(abs(f["view_yaw"] - view) for f in g.frames(at))
            check("%s, %s s: the view goes nowhere else" % (how, seconds), swing < abs(view) + 1, swing, view)
            if seconds <= 1:
                check("%s, %s s: nothing happens" % (how, seconds), abs(g.w.x - x) < 0.02 and abs(g.w.lean - lean) < 1, g.w.x, g.w.lean)
            else:
                hidden(g, "%s, %s s" % (how, seconds))
            g.lost = g.blind = False
            at, now = len(g.w.trace), g.look.view_yaw
            g.connect().run(4000)
            seen = [f["view_yaw"] for f in g.frames(at)]
            check("%s, %s s: straight back" % (how, seconds), min(seen) > min(now, view) - 1 and max(seen) < max(now, view) + 1, min(seen), max(seen), now, view)
            check("%s, %s s: seen again, still leaning there" % (how, seconds), abs(g.w.x - x) < 0.13 and g.w.lean > 5, g.w.x, x, g.w.lean)
            g.head().run(2500)
            hidden(g, "%s, %s s: sat back" % (how, seconds))
    for how in ("face", "program"):
        g = peeking()
        g.lost, g.sends = how == "face", how == "face"
        g.run(4000)
        at, g.lost = len(g.w.trace), False
        g.head().connect().run(2500)
        check(how + ": sat back meanwhile, no peek on return", all(abs(f["lean"]) < 0.5 and abs(f["x"] - 100) < 0.045 for f in g.frames(at)), max(f["lean"] for f in g.frames(at)))
    g = Game().head(near=20).run(1500)
    g.lost = True
    near("no zoom without a face", g.run(3500).w.fov, 75, 0.01)
    g = peeking()
    g.lost = True
    x = g.set(menu=True).run(4000).w.x
    check("not behind a menu", x > 100.2, x)
    g = Game(options=ALL).stop().run(33000).head(side=20, near=20).connect().run(4000)
    check("long away: sits as they sit now", abs(g.w.x - 100) < 1e-6 and abs(g.w.fov - 75) < 0.01, g.w.x, g.w.fov)


def a_hand_over_the_tracker():
    """Zeros from the start, or again and again."""
    g = Game(options=ALL, tracker=False)
    g.blind = True
    g.connect().run(3000)
    g.blind = False
    g.head(side=20, near=25).run(4000)
    check("sits as they sit when they are first seen", abs(g.w.x - 100) < 0.045 and abs(g.w.fov - 75) < 0.01, g.w.x, g.w.fov)
    g = peeking()
    x, lean, at = g.w.x, g.w.lean, len(g.w.trace)
    for i in range(12):                                             # as at the edge, 2026-12-31
        g.blind = i % 2 == 0
        g.run(33 * (1 + i % 4))
    g.blind = False
    g.run(1000)
    for f in g.frames(at):
        check("it flickers, nothing moves", abs(f["x"] - x) < 0.02 and abs(f["lean"] - lean) < 1, f["x"], f["lean"])


def sweep(g, ms, to, by=33, **start):
    """The tracker says a pose that goes evenly from start to "to", 30 times a second."""
    n = max(1, ms // by)
    for i in range(1, n + 1):
        g.head(**{k: start.get(k, 0) + (v - start.get(k, 0)) * i / n for k, v in to.items()}).run(by)
    return g


def an_arm_over_the_tracker():
    """An arm on its way to the tracker is taken for a head that turns far in no time, or comes nearer. Then there is no face
    (an Eye Tracker 5 with OpenTrack holding the last pose, 2026-12-31)."""
    for how in ("face", "zeros"):
        for side in (-1, 1):
            g = Game(options=ALL).run(1000)
            sweep(g, 400, dict(yaw=-70 * side, roll=21 * side))
            g.lost, g.blind = how == "face", how == "zeros"
            g.run(550)
            at = len(g.w.trace)
            g.run(3000)
            check(how + ": no lean by an arm", all(abs(f["lean"]) < 0.5 for f in g.frames(at)), max(abs(f["lean"]) for f in g.frames(at)))
            check(how + ": the view stays", abs(g.look.view_yaw - g.w.yaw) > 20, g.look.view_yaw)
            g.lost = g.blind = False
            g.head(roll=20 * side).run(1500)
            check(how + ": the face is back, and leans", g.w.lean * side > 5, g.w.lean)
        g = Game(options=ALL).run(1000)
        sweep(g, 99, dict(near=16))
        g.lost, g.blind = how == "face", how == "zeros"
        g.run(900)
        at = len(g.w.trace)
        g.run(2000)
        check(how + ": no zoom by an arm", all(abs(f["fov"] - 75) < 1.5 for f in g.frames(at)), min(f["fov"] for f in g.frames(at)))
        # who leaned before the arm came goes on leaning, and the zoom stays
        g = peeking()
        lean = g.w.lean
        sweep(g, 400, dict(PEEK, yaw=-62, roll=32), **PEEK)
        g.lost, g.blind = how == "face", how == "zeros"
        g.run(500)
        at = len(g.w.trace)
        g.run(400)
        check(how + ": leans as before the arm", all(abs(f["lean"] - lean) < 2 for f in g.frames(at)), lean, g.w.lean)
        g = Game().head(near=15).run(2500)
        fov = g.w.fov
        check("zoomed in", fov < 70, fov)
        sweep(g, 400, dict(near=15, yaw=70), near=15)
        g.lost, g.blind = how == "face", how == "zeros"
        g.run(600)
        check(how + ": zooms as before the arm", abs(g.w.fov - fov) < 1.5, g.w.fov, fov)


def a_quick_peek_out_of_sight():
    """The face is lost at the end of a real, quick tilt, and with it the turn is misread by as much as 41 degrees (recorded 2026-12-31)."""
    for how in ("face", "zeros"):
        for ms in (300, 500, 700):
            for yaw in (20, -41):
                g = Game(options=ALL).run(1000)
                sweep(g, ms, dict(yaw=yaw, roll=26))
                g.lost, g.blind = how == "face", how == "zeros"
                g.run(600)
                at, lean = len(g.w.trace), g.w.lean
                g.run(500)
                check("%s, %d ms: leans on" % (how, ms), lean > 20 and all(abs(f["lean"] - lean) < 3 for f in g.frames(at)), lean, g.w.lean)
    g = Game(options=ALL).run(1000)
    sweep(g, 500, dict(near=16))
    g.lost = True
    g.run(900)
    check("a quick look at something: the zoom stays", g.w.fov < 70, g.w.fov)
    g = Game(options=ALL).run(1000)
    sweep(g, 400, dict(yaw=60, roll=21))
    g.run(1000)
    check("a very quick head that is seen is a head", g.w.lean > 5, g.w.lean)


def a_gap_in_the_middle():
    """The tracker says nothing for a quarter of a second, and the head is about where it was: nothing waits (recorded 2026-12-31)."""
    g = peeking()
    g.lost = True
    g.run(260)
    g.lost = False
    x = g.head(**dict(PEEK, yaw=11, roll=13)).run(140).look.view_yaw
    y = g.run(2000).look.view_yaw
    z = peeking().look.view_yaw
    check("it goes on at once", abs(x - z) > 0.4 * abs(y - z), z, x, y)
    g = Game().run(1000)                                            # it was the game that stood still, not the tracker
    g.head(yaw=30).set(dt=400).w.frame()
    x = g.set(dt=16).run(230).look.view_yaw
    y = g.run(2000).look.view_yaw
    check("nor after a stutter", x > 0.25 * y, x, y)


def one_wrong_reading():
    for start in ({}, PEEK):
        for wrong in (dict(yaw=40), dict(yaw=-40, pitch=25), dict(roll=-45), dict(side=-30), dict(near=30), dict(yaw=50, roll=50, side=25, near=25)):
            g = Game(options=ALL).set(walk_key=56).head(**start).run(2500)
            at = len(g.w.trace)
            g.head(**{**start, **wrong}).run(33).head(**start).run(1500)
            seen = g.frames(at)
            for name, most in (("view_yaw", 4), ("view_pitch", 4), ("lean", 1), ("x", 0.02), ("fov", 0.5)):
                values = [f[name] for f in seen]
                check("%s after %s" % (name, wrong), max(values) - min(values) < most, max(values) - min(values))
    g = Game().head(40).run(300)
    check("a quick turn is only a turn", g.look.view_yaw > 40, g.look.view_yaw)
    for speed in (100, 300):                                        # degrees a second: nothing is held back
        g, free = Game(), Game(options={"edge": 0})
        for i in range(1, 9):
            for one in (g, free):
                one.head(speed * i * 0.016).run(16)
            near("at %d degrees a second" % speed, g.look.view_yaw, free.look.view_yaw, 1e-6)


def wobble(g, ms, by=0.25, **pose):
    """A body that isn't still, as Devin's: it drifts about, a centimeter or so."""
    r, side, close = random.Random(4), 0, 0
    at = len(g.w.trace)
    for _ in range(ms // 33):
        side, close = 0.97 * side + r.gauss(0, by), 0.97 * close + r.gauss(0, by)
        g.head(**{**pose, "side": pose.get("side", 0) + side, "near": pose.get("near", 0) + close}).run(33)
    return g.frames(at + 1)


def nobody_sits_still():
    for side in (5, 6, 7, 9, 11, 14):
        g = Game(options=ALL).set(walk_key=56).head(side=side).run(2500)
        walks = [f["step"] != 0 for f in wobble(g, 60000, side=side)]
        begun = sum(b and not a for a, b in zip(walks, walks[1:]))
        check("steps a minute, at %d cm" % side, begun <= 12, begun)
    for close in (8, 10, 12):
        g = Game().head(near=close).run(2500)
        fov = [f["fov"] for f in wobble(g, 60000, near=close)]
        way = sum(abs(b - a) for a, b in zip(fov, fov[1:]))
        check("the zoom breathes, at %d cm" % close, way < 170, way)             # without the slack it is 700 to 1000 degrees


def quick_peeks():
    """In and out again before the player is back, or with a wall in the way home: still the same corner."""
    for name, speed in (("quick", 17), ("tired", 5)):
        g = Game(options=ALL).set(walk_key=56, walk_accel=speed)
        for i in range(12):
            g.head(side=12).run(900).head().run(250).head(side=12).run(250)
            g.head().run(1500)
            off = math.hypot(g.w.x - 100, g.w.z + 50)
            check("%s, peek %d: the same corner" % (name, i + 1), off < 0.045, off)
    g = Game(options=ALL).set(walk_key=56)
    for _ in range(4):
        g.head(side=12).run(1000)
        g.w.walls.left = 100.1
        g.head().run(1500)
        g.w.walls.left = None
    g.head(side=12).run(1000).head().run(1500)
    check("a wall on the way back", abs(g.w.x - 100) < 0.045, g.w.x)


def beside_a_wall():
    """Square to the player or slanted, touching or a little off: no pushing, no long slide, and the same corner."""
    for angle in (0, 20, 45, 70):
        for gap in (0, 0.1, 0.25):
            nx, nz = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            name = "a wall at %d degrees, %d cm off" % (angle, 100 * gap)
            g = Game(options=ALL).set(walk_key=56)
            g.do("W.walls.slant = { %f, %f, %f }" % (nx, nz, nx * 100 - nz * 50 + gap))
            r, side, at = random.Random(2), 0, len(g.w.trace)
            for _ in range(4):
                for goal in (13, 0):
                    for _ in range(45):                             # a body takes a moment to get there, and isn't still
                        side += (goal - side) * 0.25
                        g.head(side=side + r.gauss(0, 0.3)).run(33)
                off = math.hypot(g.w.x - 100, g.w.z + 50)
                check(name + ": the same corner", off < 0.045, off)
            seen = g.frames(at)
            slid = max(abs(f["z"] + 50) for f in seen)
            check(name + ": hardly along it", slid < 0.13, slid)
            held = sum(f["step"] != 0 for f in seen) * 0.016 / 4
            check(name + ": seconds of walking a peek", held < (0.3 if gap == 0 and angle < 45 else 0.9), held)
    for ms in range(200, 500, 16):                                  # back at any moment of it
        g = Game(options=ALL).set(walk_key=56)
        g.w.walls.right = 100.1
        g.head(side=13).run(ms).head().run(1500)
        check("back after %d ms" % ms, abs(g.w.x - 100) < 0.045, g.w.x)
    g = Game(options=ALL).set(walk_key=56)
    g.w.walls.right = 100
    g.head(side=9).run(1000)
    at = len(g.w.trace)
    for i in range(60):                                             # slowly further, at the wall
        g.head(side=9 + i * 0.12).run(33)
    check("it doesn't push again", sum(f["step"] != 0 for f in g.frames(at)) == 0, sum(f["step"] != 0 for f in g.frames(at)))
    g.head(side=-13).run(1200)
    check("the other side is free", g.w.x < 99.7, g.w.x)
    g = Game(options=ALL).set(walk_key=56)
    g.w.walls.right = 100
    g.head(side=10).run(1000).set(yaw=90).head(side=16).run(1200)
    check("turned away from it: free", abs(g.w.z + 50) > 0.2, g.w.z)


def zoom_at_a_wall():
    """The game draws the gun larger near a wall. The zoom enlarges what is there, wall or not, and the gun stays on the aim."""
    guns = ("", "W.ini['wpn_ak74.hud_fov'] = 0.65", "W.ini['wpn_ak74.nearwall_target_hud_fov'] = 0.1 W.ini['wpn_ak74.nearwall_dist_max'] = 2")
    for gun in guns:
        for mode in (0, 1, 2):
            for sights in (False, True):
                for ahead in (0, 0.1, 0.4, 0.8, 50):
                    if "hud_fov'] = 0.65" in gun and not sights:
                        continue                                    # such a gun grows only with the sights up
                    g = Game(setup=gun).set(hud_fov=0.65, fov=80, ahead=ahead, nearwall=mode, zoom=sights).run(1000)
                    was, world = g.w.gun_fov(), g.w.seen_fov
                    g.head(near=20).run(2000)
                    grows, by = math.tan(math.radians(was) / 2) / math.tan(math.radians(g.w.gun_fov()) / 2), math.tan(math.radians(world) / 2) / math.tan(math.radians(g.w.seen_fov) / 2)
                    check("%s, mode %d, %.1f m, sights %s: the gun grows with the rest" % (gun, mode, ahead, sights), abs(grows / by - 1) < 0.03, grows, by)
    g = Game().set(hud_fov=0.65, fov=80).head(15, near=20).run(2000)
    for i in range(120):                                            # to a wall and away from it, with the head turned
        g.set(ahead=abs(60 - i) / 60 * 1.2 + 0.1).run(16)
        look = g.look
        check("the gun stays on the aim", abs(look.gun_yaw) < 1, look.gun_yaw, g.w.ahead)


def fastest(frames):
    """How far the view turns within a frame, at most, and the horizon."""
    pairs = list(zip(frames, frames[1:]))
    return max(max(abs(b["view_yaw"] - a["view_yaw"]), abs(b["view_pitch"] - a["view_pitch"]), abs(b["tilt"] - a["tilt"])) for a, b in pairs)


def the_view_glides():
    """Whenever the view has to be somewhere else than it was, without the head having gone there in between, it glides."""
    from_, to = dict(yaw=15, pitch=6, roll=15), dict(yaw=-10, pitch=-4)
    feel = dict(feel="own", yaw_strength=150, yaw_most=40, pitch_strength=100, pitch_most=20, roll_strength=25, soft_center=8, smooth=90)

    def game(**more):
        return Game(options={**feel, **more}).head(**from_).run(2500)

    def judge(what, g, at, frames=None):
        g.run(1200)
        most = fastest(frames or g.frames(at))
        check(what + ": no rush", most < 3.2, most)
        there = game().head(**to).run(2500).look
        check(what + ": and it gets there", abs(g.look.view_yaw - there.view_yaw) < 1.5, g.look.view_yaw, there.view_yaw)

    for how in ("face", "zeros", "program"):
        for ms in (300, 1200):
            g = game()
            at = len(g.w.trace)
            g.lost, g.blind = how == "face", how == "zeros"
            if how == "program":
                g.stop()
            g.run(ms / 2).head(**to).run(ms / 2)
            g.lost = g.blind = False
            judge("%s gone for %d ms" % (how, ms), g.connect(), at)
    for ms in (240, 320):                                           # OpenTrack takes longer to get there
        g = game()
        at = len(g.w.trace)
        g.glides, g.blind = ms, True
        g.head(yaw=-50).run(1000)
        g.blind = False
        g.run(1500)
        check("OpenTrack takes %d ms: no rush" % ms, fastest(g.frames(at)) < 3.5, fastest(g.frames(at)))
        check("and it gets there", g.look.view_yaw < -30, g.look.view_yaw)
    g = game()
    g.blind = True
    g.run(1000)
    g.blind = False
    held = g.look.view_yaw
    for i in range(55):                                             # who goes on turning isn't left waiting
        g.head(yaw=-60 + 2.2 * i).run(16)
    check("the view goes along with a head that never rests", abs(g.look.view_yaw - held) > 5, g.look.view_yaw, held)
    for gap in (120, 200, 1000):                                    # a stutter
        g = game()
        at = len(g.w.trace)
        g.head(**to).set(dt=gap).w.frame()
        judge("a stutter of %d ms" % gap, g.set(dt=16), at - 1)
        g = Game().run(1000)
        at = len(g.w.trace)
        g.head(near=20).set(dt=gap).w.frame()                       # and leans in while it lasts
        g.set(dt=16).run(1000)
        F = g.frames(at - 1)
        most = max(abs(b["fov"] - a["fov"]) for a, b in zip(F, F[1:]))
        check("a stutter of %d ms: the zoom doesn't jump" % gap, most < 4, most)
    g = game(center_key=72)
    at = len(g.w.trace)
    g.w.press(72)
    g.run(1200)
    check("the center key: no rush", fastest(g.frames(at - 1)) < 3.2, fastest(g.frames(at - 1)))
    check("and it is the center", abs(g.look.view_yaw) < 0.5, g.look.view_yaw)
    for off in (12, 20, 30):                                        # wrong for a moment, but not so far that it couldn't be true
        for ms in (32, 48, 64, 96, 160):
            g = game()
            at = len(g.w.trace)
            g.head(**{**from_, "yaw": 15 - off}).run(ms).head(**from_).run(1200)
            check("%d degrees off for %d ms: no rush" % (off, ms), fastest(g.frames(at)) < 5, fastest(g.frames(at)))
    g = game()
    at = len(g.w.trace)
    g.option(demo=True)
    g.run(1000)
    check("another reader: no rush", fastest(g.frames(at)) < 3.2, fastest(g.frames(at)))
    g = game()
    at = len(g.w.trace)
    g.head(**to).run(400)                                           # the head itself may be quick
    check("a real turn is as quick as ever", abs(g.look.view_yaw - game().head(**to).run(2500).look.view_yaw) < 4, g.look.view_yaw)


def the_menu_keeps_the_zoom():
    g = Game().head(near=20).run(2500)
    zoomed, gun = g.w.seen_fov, g.w.gun_fov()
    g.w.open_menu(True)
    check("the menu saves the player's own", g.w.fov == 75, g.w.fov)
    g.run(3000)
    g.w.open_menu(False)
    at = len(g.w.trace)
    g.run(800)
    check("zoomed as before", all(abs(f["fov"] - zoomed) < 0.1 and abs(f["gun_fov"] - gun) < 0.1 for f in g.frames(at)), zoomed, max(f["fov"] for f in g.frames(at)))
    g.w.open_menu(True)
    g.head().run(3000)
    g.w.open_menu(False)
    at = len(g.w.trace)
    g.run(1500)
    steps = [abs(b["fov"] - a["fov"]) for a, b in zip(g.frames(at - 1), g.frames(at))]
    check("sat back meanwhile: it zooms out gently", max(steps) < 4 and g.w.fov == 75, max(steps), g.w.fov)
    for how in ("die", "leave"):
        g = Game().head(near=20).run(2500)
        g.w.open_menu(True)
        g.w.open_menu(False)
        g.w[how]()
        check(how + ": the player's own", g.w.fov == 75 and abs(g.w.hud_fov - 0.45) < 1e-5, g.w.fov)


def many_peeks():
    """Behind the same corner after every one of them, and without taps on the keys."""
    for side in (12, -12, 30):
        for turn in (0, 35):
            g = Game(options=ALL).set(walk_key=56)
            at = len(g.w.trace)
            for i in range(20):
                g.head(side=side).run(1000).set(yaw=turn * (i % 2)).head().run(1300)
                off = math.hypot(g.w.x - 100, g.w.z + 50)
                check("peek %d, %d cm, turned %d: the same corner" % (i + 1, side, turn), off < 0.045, off)
            if side == 12:
                for dt, inertia in ((7, 60), (33, 60), (16, 20), (16, 120)):
                    h = Game(options=ALL).set(walk_key=56, dt=dt, inertia=inertia)
                    for i in range(8):
                        h.head(side=side).run(1000).set(yaw=turn * (i % 2)).head().run(1500)
                    off = math.hypot(h.w.x - 100, h.w.z + 50)
                    check("%d ms a frame, inertia %d: the same corner" % (dt, inertia), off < 0.06, off)
            held = "".join("x" if f["step"] else " " for f in g.frames(at)).split()
            taps = sum(len(h) == 1 for h in held)
            check("%d cm, turned %d: taps in 20 peeks" % (side, turn), taps <= 5, taps)


def stutters():
    for gap in (120, 200, 400, 1000, 3000):
        g = peeking()
        x, lean, at = g.w.x, g.w.lean, len(g.w.trace)
        g.set(dt=gap).w.frame()
        g.set(dt=16).run(1500)
        for f in g.frames(at):
            check("%d ms: nothing moves" % gap, abs(f["x"] - x) < 0.02 and abs(f["lean"] - lean) < 1 and abs(f["view_yaw"] - g.look.view_yaw) < 1, f["x"], f["lean"], f["view_yaw"])
        g.head().run(2500)
        hidden(g, "%d ms" % gap)


if __name__ == "__main__":
    run([the_tracker_drops_out, a_hand_over_the_tracker, an_arm_over_the_tracker, a_quick_peek_out_of_sight, a_gap_in_the_middle, one_wrong_reading, nobody_sits_still, quick_peeks, beside_a_wall, zoom_at_a_wall, the_view_glides, the_menu_keeps_the_zoom, many_peeks, stutters], MUTANTS)
