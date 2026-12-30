"""Beside the bodycam engines and add-ons: docs/BODYCAM.md says what was read in each of them."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, COMPAT, CORE, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "a script called bodycam is the engine": (COMPAT, 'return find("bodycam", "get_active_motion_mode") ~= nil and find("bodycam", "get_bool") ~= nil', 'return rawget(_G, "bodycam") ~= nil'),
    "always the bodycam feel": (CORE, 'head_look_compat.bodycam_mode() and "bodycam" or "follow"', '"bodycam"'),
    "never the bodycam feel": (CORE, 'head_look_compat.bodycam_mode() and "bodycam" or "follow"', '"follow"'),
    "the camera's lag counts as aim": (COMPAT, "    if broken or not (find", "    if true or not (find"),
    "an unknown engine stops the mod": (COMPAT, "    local ok, v = pcall(function()\n", "    local ok, v = (function(f) return true, f() end)(function()\n"),
    "the gun comes by the player's direction": (COMPAT, 'local queue = level.queue_actor_camera_delta', "local queue = nil"),
    "the queue takes degrees": (COMPAT, "queue(math.rad(yaw), -math.rad(pitch))", "queue(yaw, -pitch)"),
    "the queue goes up for down": (COMPAT, "queue(math.rad(yaw), -math.rad(pitch))", "queue(math.rad(yaw), math.rad(pitch))"),
    "a refused turn counts": (COMPAT, "return done ~= 0", "return true"),
    "the turn is worked out from the old aim": (CAMERA, "local up = aim_up(actor) + coming", "local up = aim_up(actor)"),
    "the wobble counts as a lean": (CAMERA, "local told = head_look_compat.lean()", "local told = nil"),
    "the lean goes the other way": (COMPAT, "math.atan2(u.x * f.z - u.z * f.x, u.y)", "-math.atan2(u.x * f.z - u.z * f.x, u.y)"),
    "off but still bodycam": (COMPAT, "return ok2 and camera and", "return ok2 and"),
}


def engine(mode=0, camera="true", more=""):
    return Game(setup="W.make_bodycam(%d, %s) %s" % (mode, camera, more))


def finds_the_engine():
    g = engine().head(20).run(1500)
    check("in the log", "bodycam engine, camera classic; feel bodycam" in g.log, g.log)
    near("the calmer feel", g.look.view_yaw, turned(20, 0, 1.5, 40, 8))
    near("the gun stays", g.look.shot_yaw, 0, 0.05)
    check("the other camera too", "camera reference; feel bodycam" in engine(mode=1).log)
    g = engine(camera="false").head(20).run(1500)
    check("its camera is off", "camera off; feel follow" in g.log, g.log)
    near("then as on any other", g.look.view_yaw, turned(20))
    g = Game(options={"feel": "follow"}, setup="W.make_bodycam(0, true)").head(20).run(1500)
    near("the player's choice counts", g.look.view_yaw, turned(20))


def on_top_of_its_camera():
    """The engine lets the view trail the aim by some degrees. Both turns add up, and the mod doesn't take
    the engine's for a change of aim."""
    g = engine(more="W.lag = 8").run(1000)
    near("the engine's turn alone", g.look.view_yaw, 8)
    g.head(20).run(1500)
    near("and both", g.look.view_yaw, turned(20, 0, 1.5, 40, 8) + 8)
    g = engine(more="W.lag = 8 W.pitch = 50").head(20, 15).run(1500)
    s = g.lua.globals().head_look_compat.aim_up()
    near("the aim is what the engine says", s, 50, 0.01)


def the_gun_comes_to_the_gaze():
    """The engine lets the view trail when a script turns the player, but not through its queue. The picture stands still."""
    for yaw, pitch, up in ((12, 0, 0), (-10, 6, 0), (15, 12, 45), (-12, -8, -40)):
        g = engine(more="W.pitch = %d" % up).head(yaw, pitch).run(1500)
        x, y, since = g.look.view_yaw, g.look.view_pitch, len(g.w.trace)
        g.set(zoom=True).run(1200)
        off = max(max(abs(r["view_yaw"] - x), abs(r["view_pitch"] - y)) for r in g.frames(since))
        check("the picture stands still at %s" % ((yaw, pitch, up),), off < 0.1, off)
        near("and the gun is there", g.look.shot_yaw, x, 0.1)
        near("up and down too", g.look.shot_pitch, y, 0.1)
    g = engine().head(15).run(1500)
    goal = g.look.view_yaw
    g.set(full=True, zoom=True).run(500)
    near("refused: nothing has moved", g.w.yaw, 0, 0)
    g.set(full=False).run(1000)
    near("and it comes later", g.w.yaw, goal)


def its_lean():
    """The engine tells its lean, and that is used: its own wobble on top of the view is none."""
    def strengths(sway):
        g = engine(more="W.sway = %s" % sway).head(20, 8).run(500)
        g.w.finger(16, True)
        g.run(1500)
        return [e.power for e in g.w.effectors.values()]
    still, wobbling = strengths(0), strengths(2)
    check("the same turns, wobble or not", max(abs(a - b) for a, b in zip(still, wobbling)) < 1e-6, still, wobbling)
    for key in (16, 18):
        g = engine().head(25, 10).run(1500)
        x, y = g.look.view_yaw, g.look.view_pitch
        g.w.finger(key, True)
        g.run(1500)
        check("leaning", abs(g.w.lean) > 40, g.w.lean)
        near("the gun stays", g.look.shot_yaw, 0, 0.05)
        near("up and down", g.look.shot_pitch, 0, 0.05)
        near("and so does the view", g.look.view_yaw, x, 0.05)
        near("up and down too", g.look.view_pitch, y, 0.05)
        near("the engine's tilt stays", abs(g.look.tilt), 11.25, 0.05)


def another_script_of_that_name():
    """The add-on "bodycam like effect" has a bodycam.script, which is not the engine."""
    g = Game(setup="bodycam = setmetatable({ on_game_start = function() end }, { __index = _G })").head(20).run(1500)
    check("told apart", "Modded Exes, bodycam like effect; feel follow" in g.log, g.log)
    near("and no harm done", g.look.view_yaw, turned(20))
    g = Game(setup="zbc_bodycam = {}")
    check("Zone Bodycam", "Modded Exes, Zone Bodycam; feel follow" in g.log, g.log)


def an_engine_that_changed():
    g = Game(setup="W.make_bodycam(0, true) first_person.get_pose = function() error('No matching overload found') end").head(20).run(1500)
    near("goes by the camera instead", g.look.view_yaw, turned(20, 0, 1.5, 40, 8))
    check("without an error", "!" not in g.log, g.log)


run([finds_the_engine, on_top_of_its_camera, the_gun_comes_to_the_gaze, its_lean, another_script_of_that_name, an_engine_that_changed], MUTANTS)
