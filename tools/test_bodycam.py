"""Beside the bodycam engines and add-ons: docs/BODYCAM.md says what was read in each of them."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import COMPAT, CORE, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "a script called bodycam is the engine": (COMPAT, 'return find("bodycam", "get_active_motion_mode") ~= nil and find("bodycam", "get_bool") ~= nil', 'return rawget(_G, "bodycam") ~= nil'),
    "always the bodycam feel": (CORE, 'head_look_compat.bodycam_mode() and "bodycam" or "follow"', '"bodycam"'),
    "never the bodycam feel": (CORE, 'head_look_compat.bodycam_mode() and "bodycam" or "follow"', '"follow"'),
    "the camera's lag counts as aim": (COMPAT, "    if broken or not (find", "    if true or not (find"),
    "an unknown engine stops the mod": (COMPAT, "    local ok, up = pcall(function()", "    local ok, up = (function(f) return true, f() end)(function()"),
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


run([finds_the_engine, on_top_of_its_camera, another_script_of_that_name, an_engine_that_changed], MUTANTS)
