"""The mod in the pretend game: when the view turns, when it goes back, and what it leaves behind."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, COMPAT, CORE, MATH, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "the view turns too far": (CAMERA, "yaw = max(-WIDEST, min(WIDEST, yaw))", ""),
    "upside down": (MATH, "local MOST_ROLL = rad(88)", "local MOST_ROLL = rad(179)"),
    "the aim is lost where the roll stops": (MATH, "vj = plus(plus({ 0, 0, 0 }, cos(angle) / flat_long, flat), sin(angle) / right_long, right)", ""),
    "a broken off swing snaps": (CORE, "abs(view[axis] - viewed[axis]) + LEFTOVER * dt", "1000"),
    "the engine's short top is taken as it is": (MATH, "sqrt(top.x * top.x + top.y * top.y + top.z * top.z)", "1"),
    "an older engine's lean is ignored": (CAMERA, "lean = (leaning or math.abs(lean) >= 0.003) and max(-0.3, min(0.3, tilt)) or 0", "lean = 0"),
    "a jump after the menu": (CORE, "gap > GAP_MS and AFTER_GAP or ", ""),
    "held for good": (CORE, "    for who in pairs(holds) do holds[who] = nil end", ""),
    "the turns stay in the camera": (CAMERA, "if idle > 60 or not on then return remove() end", ""),
    "the shots follow the view": (CORE, "out.roll * w, s.shots)", "out.roll * w, false)"),
    "the setting isn't given back": (CAMERA, 'exec_console_cmd(name .. (yes and " on" or " off"))', 'if yes then exec_console_cmd(name .. " on") end'),
    "takes the player's own setting away": (CAMERA, 'if yes and get_console_cmd(1, name) then return end', ""),
    "doesn't notice who else sets it": (CORE, 'RegisterScriptCallback("on_console_execute"', 'local _ = ("on_console_execute"'),
    "its own command counts as another's": (CAMERA, "if not ours then borrowed[name] = nil end", "borrowed[name] = nil"),
    "borrows under a grenade launcher": (COMPAT, "return known and up or false", "return false"),
    "the menu saves the borrowed setting": (CORE, 'guarded(function() head_look_camera.give_back() end))', "guarded(function() end))"),
    "the view stays while aiming": (CORE, "aiming and s.aim_strength or 1", "1"),
    "a menu doesn't matter": (CORE, 'if not actor_menu.is_hud_free() then return "menu" end', ""),
    "free look doesn't matter": (CORE, 'level.actor_freelook_state() ~= 0 then return "free look" end', 'false then return "" end'),
    "third person doesn't matter": (CORE, 'level.get_active_cam() ~= 0 then return "third person" end', 'false then return "" end'),
    "in a vehicle too": (CORE, "actor:get_attached_vehicle() then", "false then"),
    "while talking too": (CORE, 'if actor:is_talking() then return "talking" end', ""),
    "the view jumps": (CORE, "local EASE = 0.35", "local EASE = 0.001"),
    "over the top": (CAMERA, "    pitch = reachable(pitch, up)\n", ""),
    "flung when the face is found again": (CORE, "local FASTEST = 600", "local FASTEST = 1e9"),
    "a glance ends where it began": (CORE, "local GLANCE_END = 0.6", "local GLANCE_END = 1"),
    "others can't stop it": (CORE, 'if next(holds) ~= nil then return "asked by " .. tostring(next(holds)) end', ""),
    "stays on after death": (CORE, 'guarded(function() head_look_lamp.let_go(db.actor) head_look_camera.remove() head_look_lean.let_go(db.actor, true) end))', "guarded(function() end))"),
    "a missing file ends the game": (CORE, "    if not ok then error(", "    if false then error("),
    "an error comes back every frame": (CORE, "local function fail(err)\n    off = true", "local function fail(err)"),
    "the last level's turns": (CORE, "    head_look_camera.forget()\n", ""),
    "the gun's own field of view ignored": (CAMERA, "gun.own and gun.own ~= 0 and gun.own or get_console_cmd", "get_console_cmd"),
    "the gun jumps to the gaze": (CORE, "min(1, raised + dt / swing)", "1"),
    "the gun starts and stops with a jerk": (CORE, "(head_look_math.smoothstep(next_raised) - gone) / (1 - gone)", "(next_raised - raised) / (1 - raised)"),
    "a long way as fast as a short one": (CORE, "local SWING, SWING_MORE = 0.15, 0.003", "local SWING, SWING_MORE = 0.15, 0"),
    "the gun comes the wrong way": (CAMERA, "at.x + rad(yaw)", "at.x - rad(yaw)"),
    "up is down for the gun": (CAMERA, "at.y - rad(pitch)", "at.y + rad(pitch)"),
    "the aim goes over the top": (CAMERA, "pitch = reachable(pitch, aim_up(actor))", ""),
    "the head steers the raised gun": (CORE, "            raised = next_raised\n", "            raised = 0\n"),
    "the view turns away when the sights go down": (CORE, "local goal = max(min(view[axis], 0), min(max(view[axis], 0), v))", "local goal = 0"),
    "used up for good": (CORE, "local goal = max(min(view[axis], 0), min(max(view[axis], 0), v))", "local goal = v"),
    "behind a menu too": (CORE, "carry(actor, yaw * w, pitch * w)", "carry(actor, yaw, pitch)"),
    "tilted is like the sights": (CORE, "not (sights == 1 and s.tilted)", "true"),
    "any second sights are tilted": (CORE, "sights == 1 and s.tilted", "sights ~= 0 and s.tilted"),
    "the option for the tilted aim does nothing": (CORE, "sights == 1 and s.tilted", "sights == 1"),
    "the raised gun's setting isn't borrowed": (CAMERA, 'borrow("g_aimpos_zoom", yes and zoomed or false)', ""),
    "trusts that the player can be turned": (CORE, "n.gaze and head_look_camera.can_carry(db.actor)", "n.gaze"),
    "never lets go of the camera": (CORE, "local UNSEEN = 0.02", "local UNSEEN = 0"),
    "no center": (CORE, "center.yaw, center.pitch, center.roll = pose.yaw, pose.pitch, pose.roll", ""),
    "the arms' ends show": (CORE, "s.arms and (actor:active_item() or actor:active_detector())", "false"),
    "empty hands count as arms": (CORE, "s.arms and (actor:active_item() or actor:active_detector())", "s.arms"),
    "the option for the arms does nothing": (CORE, "s.arms and (actor:active_item()", "(actor:active_item()"),
    "the arms' limit comes with a jerk": (CORE, "local HANDS = 0.5", "local HANDS = 0.001"),
    "as far down on the left": (MATH, "down * (1 + yaw / left)", "down"),
    "as far down to the wrong side": (MATH, "down * (1 + yaw / left)", "down * (1 - yaw / left)"),
    "left without an end": (MATH, "    if yaw < 0 then yaw = shape(yaw, 1, left) end\n", ""),
    "no pause": (CORE, "        paused = not paused\n", ""),
}


def follows():
    """The view follows the head, the gun and its shots stay, and the mouse keeps aiming."""
    g = Game(options={"arms": False}).head(20, 10).run(1500)
    near("twice the head's turn, less the soft center", g.look.view_yaw, turned(20, 10))
    near("up", g.look.view_pitch, turned(20, 10, 1.65, 30, axis=1))
    for what in ("gun_yaw", "gun_pitch", "shot_yaw", "shot_pitch"):
        near(what, g.look[what], 0, 0.05)
    g.set(yaw=50, pitch=-30).run(200)
    near("the mouse turns both: the view", g.look.view_yaw, 50 + turned(20, 10))
    near("the shots", g.look.shot_yaw, 50, 0.05)
    near("and up and down", g.look.shot_pitch, -30, 0.05)
    g.head(-20).run(1500)
    near("to the left", g.look.view_yaw, 50 - turned(20))
    near("the horizon stays level", g.look.tilt, 0, 0.05)


ARMS = dict(feel="own", soft_center=0, yaw_strength=100, pitch_strength=100, yaw_most=75, pitch_most=60, smooth=0)


def arms_end():
    """With something in the hands, the view doesn't go where the arms end: to the left, and down, the less the further left."""
    def seen(yaw, pitch, **more):
        look = Game(options=dict(ARMS, **more)).head(yaw, pitch).run(2500).look
        return look.view_yaw, look.view_pitch
    for yaw in (-60, -50, -40, -25, -10, 0, 20, 45):
        x, y = seen(yaw, -40)
        check("never past the line, at %d" % yaw, x > -50.1 and y > min(0, -18 * (1 + x / 50)) - 0.1, x, y)
    near("no further left than that", seen(-75, 0)[0], -50, 2)
    near("nor down, ahead", seen(0, -40)[1], -18, 1)
    check("further down to the right", seen(30, -40)[1] < -24, seen(30, -40))
    near("up is free", seen(-20, 25)[1], 25)
    near("and so is the right", seen(50, 0)[0], 50)
    x, y = seen(-10, -5)
    near("near the middle nothing changes: left", x, -10)
    near("down", y, -5)
    near("the player's own numbers", seen(0, -50, arms_down=40)[1], -40, 3)
    near("and to the left", seen(-70, 0, arms_left=30)[0], -30, 1)
    near("off: as far as the head", seen(-45, -30, arms=False)[1], -30)
    empty = Game(options=ARMS, setup="W.item = nil").head(-45, -30).run(2500).look
    near("empty hands: as far as the head", empty.view_pitch, -30)
    g = Game(options=ARMS, setup="W.item = nil").head(-45, -30).run(1000)
    since = len(g.w.trace)
    g.set(item="wpn_ak74").run(1500)
    f = g.frames(since)
    step = max(abs(b["view_pitch"] - a["view_pitch"]) for a, b in zip(f, f[1:]))
    check("the gun comes out: gently there", 0 < step < 2.5, step)
    check("and there it is", g.look.view_pitch > -5, g.look.view_pitch)
    g.w.item = None
    near("and back when it is put away", g.run(1500).look.view_pitch, -30)


def smooth():
    """No jump, whatever the head and the game do."""
    g = Game(options={"gaze": False}).head(25, 10).run(700).set(zoom=True).run(200).set(zoom=False).run(300).set(menu=True).run(300).set(menu=False).run(400).head(-60).run(900)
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
    g = Game(options={"gaze": False}).head(20).run(1000).set(zoom=True).run(170)
    near("the sights are up: straight ahead", g.look.view_yaw, 0, 0.05)
    g.set(zoom=False).run(500)
    near("and turned again", g.look.view_yaw, turned(20))
    g = Game(options={"aim_strength": 25, "gaze": False}).head(20).run(1000).set(zoom=True).run(300)
    near("a quarter, if the player likes", g.look.view_yaw, turned(20) / 4)
    for what, there, away in (("menu", True, False), ("talking", True, False), ("vehicle", True, False), ("cam", 2, 0), ("freelook", 2, 0)):
        g = Game().head(20).run(1000).set(**{what: there}).run(500)
        near(what, g.look.view_yaw, 0, 0.05)
        g.set(**{what: away}).run(600)
        near(what + " is over", g.look.view_yaw, turned(20))


def sights_go_to_the_gaze():
    """Raising the sights brings the gun to what the player looks at; the view itself doesn't move."""
    for head, aim in (((20, 0), 0), ((-15, 10), 0), ((12, -15), -20), ((5, 40), 70)):
        g = Game().set(pitch=aim).head(*head).run(1500)
        since, was = len(g.w.trace), dict(g.look.items())
        g.set(zoom=True).run(400)
        moved = max(max(abs(f["view_yaw"] - was["view_yaw"]), abs(f["view_pitch"] - was["view_pitch"])) for f in g.frames(since))
        check("the view stands still", moved < 0.1, head, moved)
        for what in ("gun_yaw", "shot_yaw"):
            near("on the gaze: " + what, g.look[what], was["view_yaw"], 0.05)
        near("and its height", g.look.gun_pitch, was["view_pitch"], 0.05)
        f = g.frames(since - 1)
        step = max(abs(b["gun_yaw"] - a["gun_yaw"]) for a, b in zip(f, f[1:]))
        check("the gun swings there, it doesn't jump", step < 0.14 * abs(was["view_yaw"]) + 0.2, step)
    # like an arm: gently off, gently in, and longer for a longer way
    took = []
    for head in (5, 25):
        g = Game().head(head).run(1500)
        since = len(g.w.trace)
        g.set(zoom=True).run(600)
        steps = [b["aim_yaw"] - a["aim_yaw"] for a, b in zip(g.frames(since - 1), g.frames(since)) if b["aim_yaw"] - a["aim_yaw"] > 1e-6]
        took.append(len(steps) * 16)
        check("gently", steps[0] < 0.4 * max(steps) and steps[-1] < 0.4 * max(steps), steps)
    check("in its time", 140 < took[0] < 200 and 270 < took[1] < 340, took)
    # with the sights up the head no longer turns anything
    g = Game().head(20).run(1500).set(zoom=True).run(400)
    there = g.w.yaw
    g.head(-10, 10).run(600)
    near("the head doesn't steer the gun", g.w.yaw, there, 0)
    near("nor the view", g.look.view_yaw, there, 0.05)
    # down again: nothing moves by itself, and the head coming back doesn't turn the view away
    g = Game().head(20).run(1500).set(zoom=True).run(400).set(zoom=False).run(800)
    there = g.w.yaw
    near("lowered: the view stays", g.look.view_yaw, there, 0.05)
    g.head(10).run(800)
    near("the head comes back: it still stays", g.look.view_yaw, there, 0.05)
    g.head(0).run(1500)
    near("straight ahead", g.look.view_yaw, there, 0.05)
    g.head(20).run(1500)
    near("and turns count from there", g.look.view_yaw, there + turned(20))
    g = Game().head(20).run(1000).set(zoom=True).run(60).set(zoom=False).run(60).set(zoom=True).run(300)
    near("a hurried hand", g.look.gun_yaw, turned(20), 0.5)
    g = Game().run(500).set(zoom=True).run(300).head(20).run(800)
    near("turned only with the sights up: nothing", abs(g.look.view_yaw) + abs(g.w.yaw), 0, 0)
    g = Game().head(20).run(1000).set(menu=True).run(600).set(zoom=True).run(300)
    near("not behind a menu", g.w.yaw, 0, 0)
    g = Game().head(20).run(1000).set(menu=True).run(600).set(menu=False).run(80).set(zoom=True).run(400)
    check("only as far as the view has come back from one", 2 < g.w.yaw < 0.8 * turned(20), g.w.yaw)
    g = Game(setup="db.actor.set_actor_direction = nil").head(20).run(1000).set(zoom=True).run(300)
    near("a game that can't turn the player: back to the sights", g.look.view_yaw, 0, 0.05)
    check("no error", "!" not in g.log, g.log)


def tilted_aim():
    """The gun held at an angle is aimed over, not through: there the head may go on looking."""
    for zoom_setting in ("true", "false"):
        g = Game(setup="W.zoom_type = 1 W.aimpos_zoom = " + zoom_setting).head(20).run(1000).set(zoom=True).run(400)
        near("still turned", g.look.view_yaw, turned(20))
        near("the gun stays on the aim", g.look.gun_yaw, 0, 0.05)
        near("and its shots", g.look.shot_yaw, 0, 0.05)
        g.set(zoom=False).run(300).head(0).run(1500)
        check("the settings are the player's again", not g.aimpos and str(g.w.aimpos_zoom).lower() == zoom_setting)
    g = Game(setup="W.zoom_type = 1").head(20).run(1000).set(zoom=True).run(400).set(zoom_type=0).run(400)
    near("to the real sights: the gun comes", g.look.gun_yaw, turned(20))
    g.set(zoom_type=1).head(0).run(1000).head(20).run(1000)
    near("and back: the head looks again", g.look.view_yaw, 2 * turned(20), 0.6)
    g = Game(options={"tilted": False}, setup="W.zoom_type = 1").head(20).run(1000).set(zoom=True).run(400)
    near("not if the player doesn't want it", g.look.view_yaw, g.w.yaw, 0.05)
    g = Game(setup="W.zoom_type = 2").head(20).run(1000).set(zoom=True).run(400)
    near("a grenade launcher is no tilted aim", g.look.view_yaw, g.w.yaw, 0.05)


def for_others():
    g = Game().head(20).run(1000).do("head_look.suspend('a scene', true)").run(500)
    near("another script wants the game's view", g.look.view_yaw, 0, 0.05)
    g.do("head_look.suspend('a scene', false)").run(600)
    near("and lets go", g.look.view_yaw, turned(20))
    s = g.lua.globals().head_look.state()
    check("they can ask", s.on and s.tracking and s.version and abs(s.yaw - turned(20)) < 0.3 and s.weight == 1, dict(s.items()))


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
        near(setup, g.look.view_yaw, turned(20, 10))
    g = Game().head(20).run(1000).do("W.ini['wpn_pm.hud_fov'] = 0.7").set(item="wpn_pm").run(100)
    near("another gun in hand", g.look.shot_yaw, 0, 0.05)
    g = Game().set(item=None).head(20).run(1500)
    near("no gun at all", g.look.view_yaw, turned(20))
    check("then the setting is left alone", not g.aimpos)


def keys():
    g = Game(options={"center_key": 65, "pause_key": 66}).head(12).run(1000)
    check("turned", g.look.view_yaw > 5)
    g.w.press(65)
    g.run(1000)
    near("this is ahead now", g.look.view_yaw, 0, 0.05)
    g.head(32).run(1000)
    near("and turns count from there", g.look.view_yaw, turned(20))
    g.w.press(66)
    g.run(600)
    near("paused", g.look.view_yaw, 0, 0.05)
    g.w.press(66)
    g.run(600)
    near("on again", g.look.view_yaw, turned(20))
    check("said so", len(g.w.says) == 3, list(g.w.says.values()))
    g.w.press(-1)


def levels():
    """A new level has a new camera; the mod goes on in it."""
    g = Game().head(20).run(1000)
    g.w.leave()
    g.run(1500)
    near("turned again", g.look.view_yaw, turned(20))
    near("and aims", g.look.shot_yaw, 0, 0.05)
    check("no error", "!" not in g.log, g.log)


def sights_up_and_down():
    """The sights come up and go down again before the gun is there, while the head comes back: no snap."""
    for side in (-1, 1):
        g = Game().head(30 * side).run(1500).set(zoom=True).run(1000).set(zoom=False).run(300)
        since = len(g.w.trace)
        g.head().set(zoom=True).run(120).set(zoom=False).run(800)
        steps = [r["view_yaw"] - r["aim_yaw"] for r in g.frames(since)]
        check("it was turned the other way", max(abs(s) for s in steps) > 15, max(abs(s) for s in steps))
        check("and eases back", max(abs(b - a) for a, b in zip(steps[7:], steps[8:])) < 5, max(abs(b - a) for a, b in zip(steps[7:], steps[8:])))
        near("all the way", steps[-1], 0, 0.1)


def never_upside_down():
    """Looking nearly straight down or up, turned far and tilted: more than the last turn can do. It stops short."""
    own = dict(feel="own", yaw_strength=600, yaw_most=75, roll_strength=100, lean=False)
    seen = {}
    for old in (None, "db.actor.get_actor_direction, db.actor.set_actor_direction = nil, nil"):
        for steep in (-85, 85):
            for yaw, roll in ((45, 40), (45, -40), (-45, 40), (-45, -40)):
                g = Game(options=own, setup=old).set(pitch=steep).head(yaw, 0, roll).run(2000)
                worst = max(abs(r["tilt"]) for r in g.frames())
                check("the horizon stays below", worst < 100, worst, steep, yaw, roll, old)
                check("the gun is at the aim", abs(g.look.gun_pitch - steep) < 0.5, g.look.gun_pitch, steep, yaw, roll, old)
                now = g.look.view_yaw, g.look.view_pitch, g.look.tilt
                there = seen.setdefault((steep, yaw, roll), now)
                check("an older engine shows the same", max(abs(x - y) for x, y in zip(now, there)) < 0.5, now, there)
                g.set(pitch=20).run(500)
                check("and the aim isn't lost by it", abs(g.look.gun_pitch - 20) < 0.2 and abs(g.look.tilt - roll) < 1, g.look.gun_pitch, g.look.tilt)


def older_engine():
    """One that doesn't tell where the player aims: it is worked back from the view, leaning and zoomed in too."""
    g = Game(setup="db.actor.get_actor_direction, db.actor.set_actor_direction = nil, nil").set(pitch=25).head(45, 20).run(1500)
    view = g.look.view_yaw, g.look.view_pitch
    g.w.finger(18, True)
    g.run(1500)
    for fov in (75, 30, 10):
        at = len(g.w.trace)
        for r in g.set(fov=fov).run(500).frames(at + 1):
            near("no flicker to the side", r["view_yaw"], view[0])
            near("nor up and down", r["view_pitch"], view[1])
            near("the gun stays", abs(r["gun_yaw"]) + abs(r["gun_pitch"] - 25), 0)
            near("the lean's own tilt and no more", r["tilt"], r["lean"] / 4)


def after_a_gap():
    """The head moves on behind the game's menu: the view follows quickly, but not in one frame."""
    g = Game().run(500)
    g.w.open_menu(True)
    g.head(50).run(3000)
    g.w.open_menu(False)
    at = len(g.w.trace)
    g.run(1000)
    steps = [r["view_yaw"] for r in g.frames(at)]
    check("no jump", max(abs(b - a) for a, b in zip([0] + steps, steps)) < 25, steps[:4])
    near("it gets there", steps[-1], turned(50), 0.5)


def cut_off_scene():
    """A script holds the view for a scene, and a save is loaded in the middle of it."""
    g = Game().do("head_look.suspend('a scene', true)").run(500)
    g.w.leave()
    g.head(20).run(1500)
    near("the next game isn't held", g.look.view_yaw, turned(20))


def never_too_far():
    """While the gun is still on its way to the gaze, the mod's own number can be over the most there is. The camera stops there."""
    for side in (-1, 1):
        g = Game().head(20 * side).run(1000)
        g.do("local turn = head_look_camera.turn head_look_camera.turn = function(actor, yaw, ...) return turn(actor, yaw * 4, ...) end").run(300)
        near("75 degrees and no more", g.look.view_yaw, 75 * side, 0.1)
        check("the gun is at the aim", abs(g.look.gun_yaw) < 0.6, g.look.gun_yaw)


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
    near("a turn that something else removed is put back", g.look.view_yaw, turned(20))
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


run([follows, arms_end, smooth, back_to_the_middle, leaves_nothing, borrows_the_setting, beside_the_scope_mod, goes_back, sights_go_to_the_gaze, tilted_aim, for_others, glances, limits, any_gun, keys, levels, sights_up_and_down, never_upside_down, older_engine, after_a_gap, cut_off_scene, never_too_far, errors, demo], MUTANTS)
