"""Leaning: what a lean does to the turned view, tilting the head to lean, and the lean keys beside it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, COMPAT, CORE, LEAN, MATH, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "a lean drags the view along": (CAMERA, "rad(roll), ratio, lean) }", "rad(roll), ratio, 0) }"),
    "the lean is never read": (CAMERA, "if last.yaw and (leaning or lean ~= 0) then", "if false then"),
    "steps are taken for a lean": (CAMERA, "if last.yaw and (leaning or lean ~= 0) then", "if last.yaw then"),
    "the lean read the wrong way": (MATH, "return assumed + atan2(sin(off), cos(off))", "return assumed - atan2(sin(off), cos(off))"),
    "the horizon is forced level": (MATH, "    roll = roll + lean\n", ""),
    "leans the other way": (LEAN, "way < 0 and left or right", "way < 0 and right or left"),
    "always the full lean": (LEAN, "actor:set_actor_lookout_coef(full * share)", "actor:set_actor_lookout_coef(full)"),
    "the keys stay weak": (LEAN, "    if full then actor:set_actor_lookout_coef(full) end\n", ""),
    "against a finger": (LEAN, " or key_state(left) == 1 or key_state(right) == 1", ""),
    "too late for the other mod": (CORE, "if head_look_lean.is_lean_key(dik) then head_look_lean.let_go(db.actor) end", ""),
    "asks before the other mod gave it back": (LEAN, "    level.hold_action(way < 0 and left or right)\n    full = full or actor:get_actor_lookout_coef()                       -- after the key: a mod that had it may give it back there\n",
                                               "    full = full or actor:get_actor_lookout_coef()\n    level.hold_action(way < 0 and left or right)\n"),
    "flutters where it begins": (LEAN, "local END = 0.8", "local END = 1"),
    "leans out of a sprint": (CORE, "floor(level.actor_moving_state() / SPRINT) % 2 == 0", "true"),
    "leans behind a menu": (CORE, "if s.lean and not why and", "if s.lean and"),
    "the option does nothing": (CORE, "if s.lean and not why and", "if not why and"),
    "beside a mod that leans by itself": (COMPAT, 'return rawget(_G, "dlac") ~= nil or', "return false and"),
}
Q, E = 16, 18

# What Hall Effect Keys 0.2.0 does about leaning (hall_keys.script: lean, straighten, on_update): the number at
# the press is the full lean, and it comes back once no finger is on the key. depth: how far the key is down.
HALL = """
    hall = { depth = 0.5 }
    local actor = db.actor
    local function back() if hall.base then actor:set_actor_lookout_coef(hall.base) hall.base = nil end end
    RegisterScriptCallback("on_key_hold", function(dik)
        hall.frame = W.now
        if key_state(dik) ~= 1 then return back() end
        hall.base = hall.base or actor:get_actor_lookout_coef()
        actor:set_actor_lookout_coef(hall.base * hall.depth)
    end)
    RegisterScriptCallback("actor_on_update", function()
        if hall.frame ~= W.now and level.actor_moving_state() == 0 then back() end
    end)
"""


def view_stays():
    """A lean by the keys, with the head turned: the view, the gun and the shots stay where they are."""
    for head, aim, wall in (((20, 5), 0, 90), ((-20, -10), 30, 90), ((15, 0), -40, 20), ((3, 0), 0, 90)):
        g = Game(options={"lean": False}, setup="W.wall = %d" % wall).set(yaw=70, pitch=aim).head(*head).run(1500)
        was, since = dict(g.look.items()), len(g.w.trace)
        for key in (E, Q):
            g.do("W.finger(%d, true)" % key).run(900)
            near("it leans", abs(g.w.lean), min(45, wall), 0.1)
            near("and tilts as the game does", abs(g.look.tilt), min(45, wall) / 4, 0.1)
            g.do("W.finger(%d, false)" % key).run(900)
        for f in g.frames(since):
            for what in ("gun_yaw", "gun_pitch", "shot_yaw", "shot_pitch"):
                near(what, f[what], was[what], 0.1)
            near("the view", f["view_yaw"], was["view_yaw"], 0.8)
            near("its height", f["view_pitch"], was["view_pitch"], 0.8)
        near("level again", g.look.tilt, 0, 0.05)
    # the bob of the steps tilts the camera too, and is left alone
    g = Game(options={"lean": False}).head(20).run(1500)
    was = g.look.view_pitch
    g.do("W.sway = 4").run(500)
    check("no lean is seen in a step", abs(g.look.view_pitch - was) > 0.3, g.look.view_pitch - was)


def aims_round_a_corner():
    """Look aside, lean and raise the sights: the gun still goes to the gaze."""
    g = Game(options={"lean": False}).head(20, 5).run(1500).do("W.finger(18, true)").run(900)
    was = dict(g.look.items())
    g.set(zoom=True).run(700)
    near("the view stands still", g.look.view_yaw, was["view_yaw"], 0.3)
    near("in height too", g.look.view_pitch, was["view_pitch"], 0.3)
    near("the gun is on it", g.look.gun_yaw, was["view_yaw"], 0.3)
    near("and as high", g.look.gun_pitch, was["view_pitch"], 0.3)


def by_the_head():
    """Tilt the head and the player leans that way, the further the more."""
    g = Game().head(0, 0, 9).run(1500)
    near("a small tilt is just a tilt", g.w.lean, 0, 0)
    seen = [abs(g.head(0, 0, side * t).run(1500).w.lean) * (1 if g.w.lean * side >= 0 else -1) for side in (1, -1) for t in (13, 20, 27, 35)]
    check("further with the tilt, to both sides", 2 < seen[0] < seen[1] < seen[2] < seen[3] == 45 and 2 < seen[4] < seen[5] < seen[6] < seen[7] == 45, seen)
    near("while it leans, the number is borrowed", Game().head(0, 0, 20).run(1500).w.lean_coef, (20 - 9.6) / (28 - 9.6), 0.02)
    g.head(0, 0, 0).run(1500)
    near("upright again", g.w.lean, 0, 0)
    near("and the keys lean as ever", g.w.lean_coef, 1, 0)
    # a head that wavers right where it begins
    g, changes = Game().head(0, 0, 14).run(1500), 0
    for i in range(20):
        g.head(0, 0, 12.6 if i % 2 else 11).run(150)
        changes += g.w.lean == 0
    check("no flutter", changes == 0, changes)
    # turned and leaning, as when looking round a corner
    g = Game().head(15, 0, 28).run(2000)
    near("both at once: the lean", g.w.lean, 45, 0.5)
    near("the turn", g.look.view_yaw, turned(15))
    near("and the gun", g.look.gun_yaw, 0, 0.1)


def not_always():
    for what, there, away in (("menu", True, False), ("talking", True, False), ("cam", 2, 0), ("freelook", 2, 0), ("moving", 4096, 0)):
        g = Game().set(**{what: there}).head(0, 0, 25).run(1500)
        check("no lean: " + what, g.w.lean == 0 and g.w.lean_coef == 1, g.w.lean)
        near("then it does", abs(g.set(**{what: away}).run(1500).w.lean), 37.5, 3)
        g.set(**{what: there}).run(1500)
        check("and stops: " + what, g.w.lean == 0 and g.w.lean_coef == 1, g.w.lean)
    g = Game(options={"lean": False}).head(0, 0, 30).run(1500)
    near("not if the player doesn't want it", g.w.lean, 0, 0)
    g = Game(setup="dlac = {}").head(0, 0, 30).run(1500)
    near("nor beside a mod that leans by a number of its own", g.w.lean, 0, 0)
    g = Game().head(0, 0, 20).run(1500).stop().run(4000)
    check("the tracker is gone: upright", g.w.lean == 0 and g.w.lean_coef == 1, g.w.lean)
    g = Game().head(0, 0, 20).run(1500)
    g.w.die()
    near("given back on death", g.w.lean_coef, 1, 0)
    g = Game(setup="db.actor.set_actor_lookout_coef = nil").head(0, 0, 30).run(1500)
    check("an older game: no lean, no error", g.w.lean == 0 and "!" not in g.log, g.log)


def beside_the_keys():
    """A key under a finger wins, with and without Hall Effect Keys, and neither weakens the other."""
    g = Game().head(0, 0, 20).run(1500).do("W.finger(16, true)").run(1500)
    near("Q against the head: all the way", g.w.lean, -45, 0.1)
    g.do("W.finger(16, false)").run(1500)
    near("then the head again", g.w.lean, 45 * (20 - 9.6) / (28 - 9.6), 1)
    for key in (Q, E):
        g = Game(setup=HALL).head(0, 0, 14).run(1500)
        slight = g.w.lean
        check("the head leans a little", 5 < slight < 15, slight)
        g.do("W.finger(%d, true)" % key).run(1500)
        near("half a key is half the game's lean", abs(g.w.lean), 22.5, 0.1)
        g.do("hall.depth = 1").run(1000)
        near("a whole one all of it", abs(g.w.lean), 45, 0.1)
        g.do("hall.depth = 0.3").run(1000)
        g.do("W.finger(%d, false)" % key).run(1500)
        near("the head again, as before", g.w.lean, slight, 0.1)
        g.head(0, 0, 0).run(1500)
        near("and nothing is left behind", g.w.lean_coef, 1, 0)


run([view_stays, aims_round_a_corner, by_the_head, not_always, beside_the_keys], MUTANTS)
