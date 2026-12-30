"""The mod in the pretend game: when the view turns, when it goes back, and what it leaves behind."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, COMPAT, CORE, Game, check, near, run  # noqa: E402

MUTANTS = {
    "the turns stay in the camera": (CAMERA, "if idle > 60 or not on then return remove() end", ""),
    "the shots follow the view": (CORE, "view.roll * w, s.shots)", "view.roll * w, false)"),
    "the setting isn't given back": (CAMERA, 'exec_console_cmd("g_aimpos " .. (yes and "on" or "off"))', 'if yes then exec_console_cmd("g_aimpos on") end'),
    "takes the player's own setting away": (CAMERA, 'if yes and get_console_cmd(1, "g_aimpos") then return end', ""),
    "doesn't notice who else sets it": (CORE, 'RegisterScriptCallback("on_console_execute"', 'local _ = ("on_console_execute"'),
    "its own command counts as another's": (CAMERA, 'if not ours and name == "g_aimpos"', 'if name == "g_aimpos"'),
    "borrows under a grenade launcher": (COMPAT, "return known and up or false", "return false"),
    "the menu saves the borrowed setting": (CORE, 'guarded(function() head_look_camera.give_back() end))', "guarded(function() end))"),
    "the view stays while aiming": (CORE, "axr_main.weapon_is_zoomed and s.aim_strength or 1", "1"),
    "a menu doesn't matter": (CORE, 'if not actor_menu.is_hud_free() then return "menu" end', ""),
    "free look doesn't matter": (CORE, 'level.actor_freelook_state() ~= 0 then return "free look" end', 'false then return "" end'),
    "third person doesn't matter": (CORE, 'level.get_active_cam() ~= 0 then return "third person" end', 'false then return "" end'),
    "in a vehicle too": (CORE, "actor:get_attached_vehicle() then", "false then"),
    "while talking too": (CORE, 'if actor:is_talking() then return "talking" end', ""),
    "the view jumps": (CORE, "local EASE = 0.35", "local EASE = 0.001"),
    "over the top": (CAMERA, "pitch = max(min(-STEEPEST - up, 0), min(max(STEEPEST - up, 0), pitch))", ""),
    "flung when the face is found again": (CORE, "local FASTEST = 600", "local FASTEST = 1e9"),
    "a glance ends where it began": (CORE, "local GLANCE_END = 0.6", "local GLANCE_END = 1"),
    "others can't stop it": (CORE, 'if next(holds) ~= nil then return "asked by " .. tostring(next(holds)) end', ""),
    "stays on after death": (CORE, 'guarded(function() head_look_camera.remove() end))', "guarded(function() end))"),
    "a missing file ends the game": (CORE, "    if not ok then error(", "    if false then error("),
    "an error comes back every frame": (CORE, "local function fail(err)\n    off = true", "local function fail(err)"),
    "the last level's turns": (CORE, "    head_look_camera.forget()\n", ""),
    "the gun's own field of view ignored": (CAMERA, "gun.own and gun.own ~= 0 and gun.own or get_console_cmd", "get_console_cmd"),
    "never lets go of the camera": (CORE, "local UNSEEN = 0.02", "local UNSEEN = 0"),
    "no center": (CORE, "center.yaw, center.pitch, center.roll = pose.yaw, pose.pitch, pose.roll", ""),
    "no pause": (CORE, "        paused = not paused\n", ""),
}


def follows():
    """The view follows the head, the gun and its shots stay, and the mouse keeps aiming."""
    g = Game().head(20, 10).run(1500)
    near("twice the head's turn, less the soft center", g.look.view_yaw, 33.568)
    near("up", g.look.view_pitch, 12.588)
    for what in ("gun_yaw", "gun_pitch", "shot_yaw", "shot_pitch"):
        near(what, g.look[what], 0, 0.05)
    g.set(yaw=50, pitch=-30).run(200)
    near("the mouse turns both: the view", g.look.view_yaw, 83.568)
    near("the shots", g.look.shot_yaw, 50, 0.05)
    near("and up and down", g.look.shot_pitch, -30, 0.05)
    g.head(-20).run(1500)
    near("to the left", g.look.view_yaw, 50 - 32.818)
    near("the horizon stays level", g.look.tilt, 0, 0.05)


def smooth():
    """No jump, whatever the head and the game do."""
    g = Game().head(25, 10).run(700).set(zoom=True).run(200).set(zoom=False).run(300).set(menu=True).run(300).set(menu=False).run(400).head(-60).run(900)
    f = [r for r in g.frames() if r["view_yaw"] != 0]        # the turns come in one frame late
    step = max(abs(b["view_yaw"] - a["view_yaw"]) for a, b in zip(f, f[1:]))
    check("no faster than 600 degrees a second", step < 10.2, step)
    away = max(abs(r["gun_yaw"]) + abs(r["gun_pitch"]) for r in f)
    check("the gun never leaves the aim", away < 0.1, away)


def back_to_the_middle():
    """Coming back to straight ahead is one even movement: nothing hangs loose, nothing pulls."""
    g = Game()
    seen = [g.head(i / 2).run(600).look.view_yaw for i in range(13)]
    steps = [b - a for a, b in zip(seen, seen[1:])]
    check("every half degree moves the view", min(steps) > 0.35, steps)
    check("and each a little less than the one before it", all(0 <= b - a < 0.12 for a, b in zip(steps, steps[1:])), steps)
    straight, slanted = Game().head(5).run(1500).look.view_yaw, Game().head(3, 4).run(1500).look.view_yaw
    near("a slanted turn is a straight one", slanted / 3, straight / 5, 0.01)


def leaves_nothing():
    """With the head straight, and without a tracker, the game is exactly the game's."""
    g = Game().run(500)
    check("no turn in the camera", g.look.turns == 0, g.look.turns)
    check("nothing asked of the console", len(g.w.commands) == 0)
    g.head(20).run(800)
    check("five while the head is turned", g.look.turns == 5, g.look.turns)
    g.head(0).run(3000)
    check("none after it", g.look.turns == 0, g.look.turns)
    near("the view is the aim", g.look.view_yaw, 0, 0)
    g = Game(tracker=False).head(20).run(3000)
    check("no tracker, no turn", g.look.turns == 0 and g.w.added is None)
    check("and no error", "!" not in g.log, g.log)


def borrows_the_setting():
    g = Game().head(20).run(800)
    check("on while the head is turned", g.aimpos)
    g.w.open_menu(True)
    check("given back before the menu can save it", not g.aimpos)
    g.w.open_menu(False)
    g.run(100)
    check("and on again after it", g.aimpos)
    g.head(0).run(1500)
    check("back when the head is straight", not g.aimpos)
    check("not switched back and forth", len(g.w.commands) == 4, list(g.w.commands.values()))
    g = Game(setup="W.aimpos = true").head(20).run(800).head(0).run(1500)
    check("the player's own setting stays", g.aimpos and len(g.w.commands) == 0)
    g = Game(options={"shots": False}).head(20).run(800)
    check("not if the player doesn't want it", not g.aimpos)
    near("then the shots go where the view does", g.look.shot_yaw, g.look.view_yaw, 0.01)
    g = Game().head(20).run(800)
    g.w.leave()
    check("back when the level ends", not g.aimpos)
    g = Game().head(20).run(800)
    g.w.die()
    check("back on death", not g.aimpos and g.w.look().turns == 0)


# What 3DSS for GAMMA's ubgl_no_3db.script does: g_aimpos off while a grenade launcher is up, back to the
# player's value after it, and that value again whenever the main menu opens.
SCOPES = """
    scopes = { own = "%s" }
    function scopes.up() W.launcher = "up" exec_console_cmd("g_aimpos off") end
    function scopes.down() W.launcher = "down" exec_console_cmd("g_aimpos " .. scopes.own) end
"""


def beside_the_scope_mod():
    """Another mod sets g_aimpos too. Its word counts, and the player's own setting survives both."""
    for own in ("on", "off"):
        g = Game(setup=SCOPES % own + "W.aimpos = %s W.launcher = 'down'" % str(own == "on").lower()).head(20).run(800)
        check("the shots follow the gun", g.aimpos)
        g.do("scopes.up()").run(300)
        check("not under a grenade launcher", not g.aimpos, own)
        g.do("scopes.down()").run(300)
        check("again after it", g.aimpos, own)
        g.head(0).run(1500)
        check("and the player's own is back", g.aimpos == (own == "on"), own)
    # it gives the player's "on" back a moment after the launcher is down, or while it is borrowed
    g = Game(setup=SCOPES % "on" + "W.launcher = 'down'").head(20).run(800)
    g.do("exec_console_cmd('g_aimpos on')").run(300).head(0).run(1500)
    check("an on from someone else stays", g.aimpos)
    check("no error", "!" not in g.log, g.log)


def goes_back():
    """Aiming, menus, talks, vehicles, free look and the third person get the game's own view."""
    g = Game().head(20).run(1000).set(zoom=True).run(170)
    near("the sights are up: straight ahead", g.look.view_yaw, 0, 0.05)
    g.set(zoom=False).run(500)
    near("and turned again", g.look.view_yaw, 32.818)
    g = Game(options={"aim_strength": 25}).head(20).run(1000).set(zoom=True).run(300)
    near("a quarter, if the player likes", g.look.view_yaw, 8.205)
    for what, there, away in (("menu", True, False), ("talking", True, False), ("vehicle", True, False), ("cam", 2, 0), ("freelook", 2, 0)):
        g = Game().head(20).run(1000).set(**{what: there}).run(500)
        near(what, g.look.view_yaw, 0, 0.05)
        g.set(**{what: away}).run(600)
        near(what + " is over", g.look.view_yaw, 32.818)


def for_others():
    g = Game().head(20).run(1000).do("head_look.suspend('a scene', true)").run(500)
    near("another script wants the game's view", g.look.view_yaw, 0, 0.05)
    g.do("head_look.suspend('a scene', false)").run(600)
    near("and lets go", g.look.view_yaw, 32.818)
    s = g.lua.globals().head_look.state()
    check("they can ask", s.on and s.tracking and s.version and abs(s.yaw - 32.818) < 0.3 and s.weight == 1, dict(s.items()))


def glances():
    g = Game(options={"feel": "glance"}).head(8).run(1000)
    near("not yet", g.look.view_yaw, 0, 0)
    g.head(14).run(1000)
    near("three times as far", g.look.view_yaw, 42, 0.5)
    g.head(8).run(1000)
    near("still", g.look.view_yaw, 24, 0.5)
    g.head(4).run(1000)
    near("over", g.look.view_yaw, 0, 0.05)


def limits():
    g = Game().set(pitch=70).head(0, 40).run(1500)
    check("not over the top", g.look.view_pitch < 80.1, g.look.view_pitch)
    near("the shots stay", g.look.shot_pitch, 70, 0.1)
    g = Game(options={"feel": "own", "yaw_strength": 600, "yaw_most": 75}).head(90, 40).run(2000)
    check("never further than asked for", 70 < g.look.view_yaw <= 75.01, g.look.view_yaw)
    near("even then", g.look.shot_yaw, 0, 0.1)


def any_gun():
    """The gun's field of view comes from the console, or from the weapon's own section."""
    for setup in ("W.hud_fov = 0.6", "W.ini['wpn_ak74.hud_fov'] = 0.35", "W.ini['wpn_ak74.hud_fov_addition_modifier'] = 0.1", "W.fov = 60"):
        g = Game(setup=setup).head(20, 10).run(1500)
        near(setup, g.look.shot_yaw, 0, 0.05)
        near(setup, g.look.shot_pitch, 0, 0.05)
        near(setup, g.look.view_yaw, 33.568)
    g = Game().head(20).run(1000).do("W.ini['wpn_pm.hud_fov'] = 0.7").set(item="wpn_pm").run(100)
    near("another gun in hand", g.look.shot_yaw, 0, 0.05)
    g = Game().set(item=None).head(20).run(1500)
    near("no gun at all", g.look.view_yaw, 32.818)
    check("then the setting is left alone", not g.aimpos)


def keys():
    g = Game(options={"center_key": 65, "pause_key": 66}).head(12).run(1000)
    check("turned", g.look.view_yaw > 5)
    g.w.press(65)
    g.run(1000)
    near("this is ahead now", g.look.view_yaw, 0, 0.05)
    g.head(32).run(1000)
    near("and turns count from there", g.look.view_yaw, 32.818)
    g.w.press(66)
    g.run(600)
    near("paused", g.look.view_yaw, 0, 0.05)
    g.w.press(66)
    g.run(600)
    near("on again", g.look.view_yaw, 32.818)
    check("said so", len(g.w.says) == 3, list(g.w.says.values()))
    g.w.press(-1)


def levels():
    """A new level has a new camera; the mod goes on in it."""
    g = Game().head(20).run(1000)
    g.w.leave()
    g.run(1500)
    near("turned again", g.look.view_yaw, 32.818)
    near("and aims", g.look.shot_yaw, 0, 0.05)
    check("no error", "!" not in g.log, g.log)


def errors():
    """Something is wrong: one line in the log, and the game's own view."""
    g = Game(files=False).head(20).run(1000)
    check("the turn files are missing", "is missing: install the whole mod" in g.log and g.log.count("!") == 1, g.log)
    g = Game().head(20).run(1000).do("device = function() error('oh') end").run(500)
    check("said once", g.log.count("switched off after an error") == 1, g.log)
    check("nothing left behind", g.w.look().turns == 0 and not g.aimpos)
    g = Game().head(20).run(1000)
    before = g.w.added
    g.do("level.remove_cam_effector(8462003)").run(300)
    near("a turn that something else removed is put back", g.look.view_yaw, 32.818)
    check("once", g.w.added == before + 5, g.w.added)


def demo():
    g = Game(tracker=False, options={"demo": True, "show": True}).run(16000)
    f = g.frames()
    check("the pretend head looks both ways", max(r["view_yaw"] for r in f) > 30 and min(r["view_yaw"] for r in f) < -30)
    check("up and down", max(r["view_pitch"] for r in f) > 5 and min(r["view_pitch"] for r in f) < -5)
    check("the values say whose head it is", "the pretend head" in g.w.says[len(g.w.says)], g.w.says[len(g.w.says)])
    g = Game().run(5000)
    near("never unless asked for", max(abs(r["view_yaw"]) for r in g.frames()), 0, 0)
    g.option(demo=True).run(3000)
    check("switched on in the options, tracker or not", max(abs(r["view_yaw"]) for r in g.frames()) > 20)


run([follows, smooth, back_to_the_middle, leaves_nothing, borrows_the_setting, beside_the_scope_mod, goes_back, for_others, glances, limits, any_gun, keys, levels, errors, demo], MUTANTS)
