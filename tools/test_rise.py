"""Sitting up and down: the player's eyes go up and down a little, straight, gently, and with the gun."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import BODY, CAMERA, CORE, EDGE, MATH, READER, RISE, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "up is down": (READER, "up and up / 10", "up and -up / 10"),
    "a tilt sinks": (MATH, "up = up - ABOVE * (cos(roll) * cos(pitch) - 1) ", ""),
    "leans back when the player looks up": (CAMERA, "set(TURNS[2], rise * math.sin(up), ONE_WAY)", "set(TURNS[2], 0, ONE_WAY)"),
    "the gun stays below": (CAMERA, '"head_look\\\\rise.anm", gun = true', '"head_look\\\\rise.anm", gun = false'),
    "only while the head is turned": (CORE, "head_look_camera.turn(actor, 0, 0, 0, false, rise)", "head_look_camera.turn(actor, 0, 0, 0, false)"),
    "taken out while the head is straight": (CAMERA, "and roll == 0 and rise == 0 then", "and roll == 0 then"),
    "jumps": (RISE, "math.max(-FASTEST * dt, math.min(FASTEST * dt, step))", "(goal - at)"),
    "never quite back": (RISE, "    if math.abs(goal - at) < DONE then at = goal end\n", ""),
    "always a little in the camera": (RISE, "    if math.abs(goal) < DONE then goal = 0 end ", ""),
    "stays up without a face": (CORE, "s.rise and seen_lately and body.up", "s.rise and body.up"),
    "the center key forgets it": (BODY, "    side, near, up = 0, 0, 0\n    center", "    side, near = 0, 0\n    center"),
    "a wrong reading lifts": (EDGE, ' or far("up", move)', ""),
    "takes the height along to the next game": (CORE, "    head_look_rise.forget()\n", ""),
}
ALL = {"center_key": 60}


def eyes(g, ms=1500):
    return g.run(ms).frames(len(g.w.trace) - 1)[0]


def up_and_down():
    g = Game()
    near("at rest", eyes(g)["up"], 0, 1e-9)
    check("and nothing in the camera", g.look.turns == 0, g.look.turns)
    for way in (1, -1):
        for cm, goal in ((4, 2), (8, 4), (12, 5.3), (30, 6)):
            near("half as far, and never more than 6", eyes(g.head(up=cm * way))["up"] * 100 * way, goal, 0.15)
        g.head().run(1000)
    r = eyes(g.head())
    check("exactly back", r["up"] == 0 or abs(r["up"]) < 2e-7, r["up"])
    g.run(1500)
    check("and out of the camera", g.look.turns == 0, g.look.turns)
    near("off", eyes(Game(options={"rise": False}).head(up=8))["up"], 0, 1e-9)
    near("an option", eyes(Game(options={"rise_strength": 100, "rise_most": 15}).head(up=8))["up"], 0.08, 0.002)
    near("the other way around", eyes(Game(options={"invert_up": True}).head(up=8))["up"], -0.04, 0.002)


def straight_up():
    """Whatever the player aims at, however the head is turned: up is up, and view, gun and shots stay as they were."""
    for aim in (-70, -30, 0, 45, 75):
        for yaw, pitch in ((0, 0), (20, 0), (-15, 8)):
            flat = Game(options={"arms": False}).set(pitch=aim).head(yaw, pitch).run(1500).look
            g = Game(options={"arms": False}).set(pitch=aim).head(yaw, pitch, up=8)
            r = eyes(g)
            near("straight up, aim %d" % aim, r["up"], 0.04, 0.002)
            near("not forward", r["off"], 0, 0.0005)
            near("the gun with it", r["gun_off"], 0, 1e-6)
            for what in ("view_yaw", "view_pitch", "gun_yaw", "gun_pitch", "shot_yaw", "shot_pitch", "tilt"):
                near(what, g.look[what], flat[what], 0.01)


def the_head_alone():
    for pose in ((0, 0, 28), (0, 0, -28), (45, 0, 0), (0, 25, 0), (0, -25, 0), (30, -20, 15)):
        near("a head that turns isn't higher, %s" % (pose,), eyes(Game().head(*pose))["up"], 0, 0.001)


def gently():
    g = Game(options=ALL)
    at = len(g.w.trace)
    g.head(up=10).run(1000).head(up=-10).run(1000).do("W.press(60)").run(1000).head(up=10).run(700)
    g.set(menu=True).run(600).set(menu=False).run(700)
    g.set(dt=80).run(80).set(dt=16).do("head_look.suspend('a scene', true)").run(700)
    near("a scene has its own height", eyes(g, 16)["up"], 0, 1e-6)
    ups = [r["up"] for r in g.frames(at + 1)]
    check("never faster than a quarter of a meter a second", max(abs(a - b) for a, b in zip(ups, ups[1:])) <= 0.25 * 0.1 + 1e-6, max(abs(a - b) for a, b in zip(ups, ups[1:])))
    small = sorted(abs(a - b) for a, b in zip(ups, ups[1:]))[-12]
    check("4 mm in a frame of 16 ms", small <= 0.0041, small)


def when_the_face_is_gone():
    g = Game().head(up=8).run(1500)
    at = len(g.w.trace)
    g.blind = True
    g.run(1000)
    check("stays for a moment", all(abs(r["up"] - 0.04) < 0.002 for r in g.frames(at + 1)), g.frames(len(g.w.trace) - 1))
    near("then goes back", eyes(g, 2500)["up"], 0, 1e-6)
    g.blind = False
    near("and up again", eyes(g, 2500)["up"], 0.04, 0.002)
    at = len(g.w.trace)
    for _ in range(6):
        g.head(up=45).run(30).head(up=8).run(400)
    check("a wrong reading does nothing", all(abs(r["up"] - 0.04) < 0.004 for r in g.frames(at + 1)), min(r["up"] for r in g.frames(at + 1)))


def the_center_key():
    g = Game(options=ALL).head(up=8).run(1500).do("W.press(60)")
    near("the center key: at once", eyes(g, 700)["up"], 0, 0.001)
    near("that is how high the player sits now", eyes(g, 2500)["up"], 0, 0.001)
    near("and counts from there", eyes(g.head(up=16), 1500)["up"], 0.04, 0.002)
    g = Game().head(up=8).run(1500).do("W.leave()")
    check("the next game begins at rest", g.lua.globals().head_look_rise.follow(0, 0.5, 6, 0) == 0)


def a_restless_body():
    r = random.Random(11)
    g = Game().head(up=5).run(1500)
    at = len(g.w.trace)
    for _ in range(300):
        g.head(up=5 + r.uniform(-0.6, 0.6)).run(33)
    ups = [f["up"] for f in g.frames(at + 30)]
    check("5 mm at most", max(ups) - min(ups) < 0.005, max(ups) - min(ups))


if __name__ == "__main__":
    run([up_and_down, straight_up, the_head_alone, gently, when_the_face_is_gone, the_center_key, a_restless_body], MUTANTS)
