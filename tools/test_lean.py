"""Leaning: what a lean does to the turned view, tilting the head to lean, and the lean keys beside it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, COMPAT, CORE, LEAN, MATH, Game as Any, check, near, run, turned  # noqa: E402


def Game(options=None, **more):
    """How a lean works, at angles that aren't the defaults: 12 and 28 degrees. new_angles() tries the defaults."""
    return Any(options={"lean_start": 12, "lean_full": 28, **(options or {})}, **more)

MUTANTS = {
    "a second pressed() takes the other mod's number": (LEAN, "    full, side = nil, 0\nend", "    side = 0\nend"),
    "a lean drags the view along": (CAMERA, "rad(roll), ratio, lean) }", "rad(roll), ratio, 0) }"),
    "the lean is never read": (CAMERA, "if last.yaw and (leaning or lean ~= 0) then", "if false then"),
    "steps are taken for a lean": (CAMERA, "if last.yaw and (leaning or lean ~= 0) then", "if last.yaw then"),
    "the lean read the wrong way": (MATH, "return assumed + atan2(sin(off), cos(off))", "return assumed - atan2(sin(off), cos(off))"),
    "the horizon is forced level": (MATH, "    roll = roll + lean\n", ""),
    "leans the other way": (LEAN, "way < 0 and left or right", "way < 0 and right or left"),
    "always the full lean": (LEAN, "actor:set_actor_lookout_coef(full * share)", "actor:set_actor_lookout_coef(full)"),
    "the keys stay weak": (LEAN, "    if full then actor:set_actor_lookout_coef(full) end\n", ""),
    "a kick at the end": (LEAN, "now or math.floor(level.actor_moving_state() / LEANING) % 4 == 0", "true"),
    "leans with keys that toggle": (LEAN, 'if get_console_cmd(1, "g_lookout_toggle") then', "if false then"),
    "knows only the first key": (LEAN, "if key_state(dik) == 1 then fingers[dik] = way end", ""),
    "a finger that let go still counts": (LEAN, "if key_state(dik) ~= 1 then", "if false then"),
    "upright between the finger and the head": (LEAN, "if its == way then level.hold_action(key) end", ""),
    "the wish is the lean": (LEAN, "return asked * share", "return side * share"),
    "against a finger": (LEAN, "    if key then\n", "    if false then\n"),
    "too late for the other mod": (LEAN, "    give_back(actor)\nend\n\n-- the lean key", "end\n\n-- the lean key"),
    "asks before the other mod gave it back": (LEAN, "    level.hold_action(way < 0 and left or right)\n    full = full or actor:get_actor_lookout_coef()                       -- after the key: a mod that had it may give it back there\n",
                                               "    full = full or actor:get_actor_lookout_coef()\n    level.hold_action(way < 0 and left or right)\n"),
    "flutters where it begins": (LEAN, "local END = 0.8", "local END = 1"),
    "leans out of a sprint": (CORE, "floor(level.actor_moving_state() / SPRINT) % 2 == 0", "true"),
    "a tilt stops a run": (LEAN, " or asked == 0 and again == 0 and running()", ""),
    "a lean ends as the player walks off": (LEAN, "asked == 0 and again == 0 and running()", "running()"),
    "walking is running": (LEAN, "and not (bits(state, WALK) or bits(state, CROUCH) or axr_main.weapon_is_zoomed)", ""),
    "a lean stops a sprint": (CORE, "not head_look_lean.makes_way(lean, s.lean_start, now) and", ""),
    "the lost wish stays lost": (LEAN, "            level.press_action(key)\n", ""),
    "pressed twice for one sprint": (LEAN, "not dash.asked and", ""),
    "a finger stops a sprint": (LEAN, "return not (dash and", "return not (false and"),
    "every key is stopped": (LEAN, "now - dash.now < BEGIN and side_of(dik)", "now - dash.now < BEGIN"),
    "the lean doesn't come back": (LEAN, "asked == 0 and again == 0 and running()", "asked == 0 and running()"),
    "gone, and yet it comes back": (LEAN, "    if again ~= 0 and tilt * again < start * END then again = 0 end ", ""),
    "tries for a sprint for ever": (LEAN, "    elseif now - dash.from > BEGIN then\n        dash, refused = nil, true\n", ""),
    "tries again and again": (LEAN, "down and not refused", "down"),
    "straightens up without a step": (LEAN, "or not bits(state, 1) or", "or"),
    "a new lean is no lean": (LEAN, "then dash, refused = nil, true end", "then end"),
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
        local action = dik_to_bind(dik)
        if action ~= key_bindings.kL_LOOKOUT and action ~= key_bindings.kR_LOOKOUT then return end
        hall.frame = W.now
        if key_state(dik) ~= 1 then return back() end
        hall.base = hall.base or actor:get_actor_lookout_coef()
        actor:set_actor_lookout_coef(hall.base * hall.depth)
    end)
    RegisterScriptCallback("actor_on_update", function()
        if hall.frame ~= W.now and math.floor(level.actor_moving_state() / 8192) % 4 == 0 then back() end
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


def new_angles():
    """As the options come: nothing at 9 degrees, how far a head drifts by itself, and all of the lean at 20."""
    near("drifting", Any().head(0, 0, 9).run(1500).w.lean, 0, 0)
    for side in (1, -1):
        near("half way", Any().head(0, 0, 14 * side).run(1500).w.lean, side * 45 * (14 - 8) / (20 - 8), 1)
        near("all of it", Any().head(0, 0, 20 * side).run(1500).w.lean, side * 45, 0.5)
    g = Any().head(0, 0, 11).run(1500)
    since = len(g.w.trace)
    for i in range(20):
        g.head(0, 0, 10.4 if i % 2 else 9).run(150)
    check("no flutter", all(f["lean"] != 0 for f in g.frames(since)))


def ends_gently():
    """The game leans for one more step after the key: the number must not be back before that is over."""
    for tilt, side in ((14, 1), (20, 1), (-20, -1)):
        g = Game().head(0, 0, tilt).run(1500)
        most, since = abs(g.w.lean), len(g.w.trace)
        g.head().run(1500)
        leans = [abs(f["lean"]) for f in g.frames(since)]
        check("no kick at the end", max(leans) <= most + 0.01, most, max(leans))
        check("upright, and the number is back", g.w.lean == 0 and g.w.lean_coef == 1, g.w.lean, g.w.lean_coef)
    g = Game().head(0, 0, 14).run(1500)
    since = len(g.w.trace)
    g.head(0, 0, -14).run(1500)
    check("nor from one side to the other", max(abs(f["lean"]) for f in g.frames(since)) < 11, max(abs(f["lean"]) for f in g.frames(since)))
    g = Game().head(0, 0, 14).run(1500)
    since = len(g.w.trace)
    g.option(lean=False).run(1500)
    check("nor when it is switched off", max(abs(f["lean"]) for f in g.frames(since)) < 11 and g.w.lean_coef == 1, g.w.lean_coef)


def toggled_keys():
    """With g_lookout_toggle a script can't hold a lean, so the head leaves it all alone."""
    g = Game().set(toggle=True).do("W.finger(18, true) W.finger(18, false)").head(0, 0, -16).run(1500)
    check("a lean switched on by E stays whole", g.w.lean == 45 and g.w.lean_coef == 1, g.w.lean, g.w.lean_coef)
    near("and the head asks for nothing", g.lua.eval("head_look_lean.wish()"), 0, 0)
    g = Game().head(0, 0, 20).run(1500).set(toggle=True).run(1500)
    near("switched on in the middle of a lean", g.w.lean_coef, 1, 0)


def second_keys():
    """Each lean may have two keys, and bind_to_dik tells only the first."""
    for key, side in ((200, -45), (201, 45)):
        for tilt in (20, -20):
            g = Game().head(0, 0, tilt).run(1500).do("W.finger(%d, true)" % key).run(1500)
            near("the finger wins", g.w.lean, side, 0.1)
            g.do("W.finger(%d, false)" % key).run(1500)
            near("then the head", g.w.lean, (1 if tilt > 0 else -1) * 45 * (20 - 9.6) / (28 - 9.6), 1)


def for_the_other_mod():
    """What Hall Effect Keys builds on: wish(), and a lean that goes on as the finger lets go."""
    wish = "head_look_lean.wish()"
    g = Game(setup=HALL).head(0, 0, 20).run(1500)
    asked = (20 - 9.6) / (28 - 9.6)
    near("what the head asks for", g.lua.eval(wish), asked, 0.02)
    g.do("W.finger(16, true)").run(500)
    near("against a finger too", g.lua.eval(wish), asked, 0.02)
    g.do("W.finger(16, false)").run(1000)
    g.do("hall.depth = 0.8 W.finger(18, true)").run(1000)
    near("and with one", g.lua.eval(wish), asked, 0.02)
    near("which leans as far as it presses", g.w.lean, 36, 0.1)
    g.do("hall.depth = %f" % asked).run(1000)               # as far as the head, so any break shows
    since = len(g.w.trace)
    g.do("W.finger(18, false)").run(1000)
    leans = [f["lean"] for f in g.frames(since)]
    check("from the finger to the head without a break", max(leans) - min(leans) < 0.3, min(leans), max(leans))
    near("nothing is left behind", g.head().run(1500).w.lean_coef, 1, 0)
    near("a head held straight asks for nothing", g.lua.eval(wish), 0, 0)
    g.head(0, 0, -40).run(1500)
    near("to the left, at most all the way", g.lua.eval(wish), -1, 0)
    near("nothing where it may not lean", g.set(menu=True).run(500).lua.eval(wish), 0, 0)
    # it calls pressed() by itself before it takes the number, and maybe once more after that
    g = Game().head(0, 0, 20).run(1500)
    near("borrowed", g.w.lean_coef, asked, 0.02)
    near("given back when asked", g.do("head_look_lean.pressed(db.actor, 18)").w.lean_coef, 1, 0)
    near("a second call leaves the other mod's number", g.do("W.lean_coef = 0.5 head_look_lean.pressed(db.actor, 18)").w.lean_coef, 0.5, 0)


def not_while_running():
    """The game walks in a lean, so a tilted head mustn't stop a run. FORWARD, LEFT, CROUCH, WALK as in actor_moving_state."""
    FORWARD, LEFT, CROUCH, WALK = 1, 4, 16, 32
    lean = 45 * (20 - 9.6) / (28 - 9.6)
    for way in (FORWARD, LEFT, FORWARD + LEFT):
        g = Game().set(moving=way).head(0, 0, 20).run(1500)
        check("no lean in a run", g.w.lean == 0 and g.w.lean_coef == 1, way, g.w.lean)
        near("and none is asked for", g.lua.eval("head_look_lean.wish()"), 0, 0)
        near("it comes with the stop", g.set(moving=0).run(1500).w.lean, lean, 1)
        near("and stays when the player walks off", g.set(moving=way).run(1500).w.lean, lean, 1)
        near("to the other side too", g.head(0, 0, -20).run(2500).w.lean, -lean, 1)
        g.head().run(1500).head(0, 0, 20).run(1500)
        near("the next one waits again", g.w.lean, 0, 0)
    for slow in (dict(moving=FORWARD + WALK), dict(moving=FORWARD + CROUCH), dict(moving=FORWARD, zoom=True)):
        near("walking, crouched or aiming it leans", Game().set(**slow).head(0, 0, 20).run(1500).w.lean, lean, 1)
    g = Game().set(moving=FORWARD).head(0, 0, 20).run(1000).do("W.finger(16, true)").run(1500)
    near("Q leans in a run as ever", g.w.lean, -45, 0.1)
    near("and the run goes on after it", g.do("W.finger(16, false)").run(1500).w.lean, 0, 0)


def a_sprint_wins():
    """Shift in a lean: the lean gives way, and comes back after the sprint if the head or the finger is still there."""
    FORWARD, SHIFT = 1, 42
    lean = 45 * (20 - 9.6) / (28 - 9.6)
    down, up = "W.finger(42, true)", "W.finger(42, false)"
    for toggle in (True, False):
        for hall in (None, HALL):
            for what, there, gone in (("the head", dict(roll=20), dict(roll=0)), ("Q", "W.finger(16, true)", "W.finger(16, false)")):
                def do(g, it):
                    return g.do(it) if isinstance(it, str) else g.head(0, 0, **it)
                def stop(g):
                    return g.do(down).run(60).do(up) if toggle else g.do(up)
                g = Game(setup="W.sprint_toggle = %s %s" % (str(toggle).lower(), hall or "")).head().run(500)
                do(g, there).run(1500).set(moving=FORWARD).run(500)
                before = g.w.lean
                check("a lean: " + what, abs(before) > 20, before, toggle)
                g.do(down).run(100)
                if toggle:
                    g.do(up)
                g.run(300)
                check("the sprint begins: " + what, g.w.sprint, toggle, hall)
                since = len(g.w.trace)
                g.run(2000)
                check("and goes on, upright: " + what, g.w.sprint and g.w.lean == 0 and g.w.lean_coef == 1, g.w.lean, g.w.lean_coef, toggle)
                near("the head asks for nothing", g.lua.eval("head_look_lean.wish()"), 0, 0)
                stop(g).run(1500)
                near("the lean is back, though the player still runs: " + what, g.w.lean, before, 0.5)
                check("and the sprint is over", not g.w.sprint)
                g.do(down).run(100)
                if toggle:
                    g.do(up)
                g.run(500)
                do(g, gone).run(1000)
                check("again", g.w.sprint, toggle, what)
                stop(g).run(1500)
                near("no lean left to come back: " + what, g.w.lean, 0, 0)
                check("the number is the game's", g.w.lean_coef == 1, g.w.lean_coef)
    # what isn't a sprint leaves the lean alone
    for toggle in ("true", "false"):
        g = Game(setup="W.sprint_toggle = " + toggle).head(0, 0, 20).run(1500)
        since = len(g.w.trace)
        g.do(down).run(1000)
        near("standing still, nothing moves", min(r["lean"] for r in g.frames(since)), lean, 1)
        check("no sprint", not g.w.sprint)
        g = Game(setup="W.shifts = 0 RegisterScriptCallback('on_key_press', function(dik) if dik == 42 then W.shifts = W.shifts + 1 end end) W.tired = true W.sprint_toggle = " + toggle).head(0, 0, 20).run(1500).set(moving=FORWARD).do(down).run(2500)
        near("too tired: the lean comes back", g.w.lean, lean, 1)
        steps = [r["lean"] for r in g.frames(len(g.w.trace) - 60)]
        check("the key is pressed for the player once at most", g.w.shifts <= 2, g.w.shifts)
        near("and stays", max(steps) - min(steps), 0, 0.5)
    g = Game().head(0, 0, 20).run(1500).set(moving=FORWARD).do(down).run(60).do(up).run(500)
    check("in the sprint", g.w.sprint)
    near("a tilt to the other side is a new one: not while the player runs", g.head(0, 0, -20).run(300).do(down).run(60).do(up).run(1500).w.lean, 0, 0)
    g = Game().head(0, 0, 20).run(1500).set(moving=FORWARD).do(down).run(60).do(up).run(500).head().run(300).do(down).run(60).do(up).run(500)
    near("and so is one after the head was straight", g.head(0, 0, 20).run(1500).w.lean, 0, 0)
    g = Game().head(0, 0, 20).run(1500).set(moving=FORWARD).do(down).run(60).do(up).run(500).do("W.finger(16, true)").run(1500)
    near("a lean key pressed in the sprint leans as ever", g.w.lean, -45, 0.1)
    g = Game(options={"lean": False}).run(500).do("W.finger(16, true)").run(1500).set(moving=FORWARD).do(down).run(1500)
    near("with the option off, Q is the game's", g.w.lean, -45, 0.1)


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


def keys_before_the_update():
    """The same with the engine's rarer order (mt_schedulerRT 1), where the keys come before the player's update."""
    play, made = Any.__init__, []

    def keys_first(self, *a, **k):
        k["setup"] = "W.keys_first = true " + (k.get("setup") or "")
        made.append(play(self, *a, **k))
    Any.__init__ = keys_first
    try:
        for test in (by_the_head, ends_gently, second_keys, for_the_other_mod, not_while_running, a_sprint_wins, beside_the_keys):
            test()
    finally:
        Any.__init__ = play
    check("the games were played so", len(made) > 10)


run([view_stays, aims_round_a_corner, by_the_head, new_angles, ends_gently, toggled_keys, second_keys, for_the_other_mod, not_while_running, a_sprint_wins, not_always, beside_the_keys, keys_before_the_update], MUTANTS)
