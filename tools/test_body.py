"""Moving the body: leaning toward the screen zooms in, and shifting to the side steps that way."""
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fake_tracker  # noqa: E402
from pretend_game import BODY, CAMERA, COMPAT, CORE, LEAN, MATH, READER, STEP, ZOOM, Game, check, near, run  # noqa: E402

MUTANTS = {
    "a tilt is a step": (MATH, "- ABOVE * sin(roll) * cos(pitch)", ""),
    "a turn is a step": (MATH, "side = side - AHEAD * sin(yaw) * cos(pitch)", "side = side"),
    "looking down zooms": (MATH, "+ ABOVE * sin(pitch)", ""),
    "nobody asks how the player sits": (BODY, "if center.time < LEARN then", "if false then"),
    "the first pose is how the player sits": (BODY, "local LEARN = 1 ", "local LEARN = 0.001 "),
    "the center key forgets the body": (CORE, "    glides = 1\n    head_look_body.forget()", "    glides = 1"),
    "another tracker counts from the old place": (CORE, "                head_look_body.forget() ", "                "),
    "away is near": (READER, "near and -near / 10", "near and near / 10"),
    "left is right": (READER, "side and -side / 10", "side and side / 10"),
    "goes by what OpenTrack makes of it": (READER, "number(heap.raw_x, 1e5), number(heap.raw_z, 1e5)", "number(heap.x, 1e5), number(heap.z, 1e5)"),
    "only OpenTrack's own values": (READER, "    if none then\n", "if false then"),
    "a lost face goes on walking": (READER, "pose.lost = now - changed > LOST_MS", "pose.lost = false"),
    "the zoom jumps": (ZOOM, "local EASE = 0.25", "local EASE = 0.001"),
    "leaning back does nothing": (CORE, "body.near < 0 and -leans or leans", "leans"),
    "leaning back while the button is down": (ZOOM, "head_look_compat.focus() < 1 and 1 or", "false or"),
    "the mouse stays fast": (ZOOM, "        set(\"fov\")\n        set(\"mouse_sens\")\n", "        set(\"fov\")\n"),
    "both zooms add up": (COMPAT, 'if not find("Free_ZoomV2_mcm", "freezooming") then return 1 end', "if true then return 1 end"),
    "others see the zoomed number": (ZOOM, "if kind == 2 and own[name] then return own[name] end", ""),
    "others set the zoomed number": (ZOOM, "            if name and own[name] and tonumber(to) then", "            if false then"),
    "a script past _g is ignored": (ZOOM, "own[name], other = now, true", "other = true"),
    "the menu saves the zoom": (CORE, "head_look_camera.give_back() head_look_zoom.lend_back()", "head_look_camera.give_back()"),
    "the next level keeps the zoom": (CORE, "    head_look_zoom.give_back()\n    head_look_step.forget()", "    head_look_step.forget()"),
    "death keeps the zoom": (CORE, "head_look_lamp.let_go(db.actor) head_look_zoom.give_back()", "head_look_lamp.let_go(db.actor)"),
    "the gun keeps its size": (ZOOM, 'local GUN = { "hud_fov", "hud_fov_aim_factor" }', "local GUN = {}"),
    "a gun with its own number keeps its size": (ZOOM, "if not (held and held.own) or held.aimed <= 0 then", "if true then"),
    "a gun grows twice": (ZOOM, "if not (held and held.own) or held.aimed <= 0 then", "if held.aimed <= 0 then"),
    "forgets what is added": (ZOOM, "local more = held and held.more or 0", "local more = 0"),
    "forgets the gun's share": (ZOOM, "/ fov / held.aimed", "/ fov"),
    "forgets the player's share": (ZOOM, "local part = own.hud_fov_aim_factor > 0 and", "local part = false and"),
    "the gun's size isn't given back": (ZOOM, "        if back[name] then exec", "        if back[name] and name ~= 'hud_fov' then exec"),
    "the sights' size isn't given back": (ZOOM, "        if back[name] then exec", "        if back[name] and name ~= 'hud_fov_aim_factor' then exec"),
    "asks an old engine again and again": (ZOOM, "then refused[name], own[name] = true, nil end", "then end"),
    "the gun is where it will be": (ZOOM, "math.min(1, held.speed * (tonumber(device().time_delta) or dt * 1000) / 1000)", "1"),
    "the gun a frame behind the zoom": (CAMERA, "head_look_zoom.next_fov(device().fov)", "device().fov"),
    "a step ends too early": (STEP, "local THERE = 0.025", "local THERE = 0.2"),
    "as fast at the end": (STEP, "local SLOWS = 0.25", "local SLOWS = 0.001"),
    "glides past the end": (STEP, "local GLIDE = 0.08", "local GLIDE = 0"),
    "pushes at the wall for good": (STEP, "local STUCK = 0.2 ", "local STUCK = 1e9 "),
    "a wall counts as passed": (STEP, "elseif left >= THERE then\n", "elseif false then\n"),
    "comes back by the view": (STEP, "vx, vz = vx * to / out, vz * to / out", "vx, vz = rx * to, rz * to"),
    "steps to the north": (STEP, "math.cos(yaw), -math.sin(yaw)", "1, 0"),
    "only sideways": (STEP, "    if math.abs(z) > part then", "    if false then"),
    "pulls the player back": (STEP, "if by_hand() or moves or", "if false or"),
    "pulls back who still glides": (STEP, "local COAST = 0.3", "local COAST = 0"),
    "pulls back who was moved": (STEP, "or off >= AWAY or (not going and math.abs(x - since.x) + math.abs(z - since.z) > 0.1) then", "then"),
    "the end of a step is a push": (STEP, "        last.x, last.z, ours = at.x, at.z, ours - dt\n", ""),
    "the spot stays behind": (STEP, "            spot.x, spot.z, rest_x, rest_z = spot.x + dx, spot.z + dz, x, z\n", ""),
    "the center key pulls back": (CORE, "    head_look_step.rest()\nend", "end"),
    "off pulls back": (CORE, "    if not n.step then head_look_step.rest() end\n", ""),
    "the speed isn't given back": (STEP, "then actor:set_actor_walk_accel(base) end", "then end"),
    "another mod's speed is lost": (STEP, "if mine and actor and math.abs(actor:get_actor_walk_accel() - mine) < 0.001 then", "if mine and actor then"),
    "a saved speed stays": (STEP, "actor:set_actor_walk_accel(base) end\nend", "actor:set_actor_walk_accel(base) end\n    base, mine = nil, nil\nend"),
    "a finger doesn't win": (STEP, "if key_state(bind_to_dik(key_bindings[name])) == 1 then return true end", ""),
    "a second key doesn't win": (STEP, "if action == key_bindings[name] and key_state(dik) == 1 then fingers[dik] = true end", ""),
    "somebody getting up walks": (STEP, "local FAR = 40", "local FAR = 4000"),
    "steps off a ladder": (STEP, "or math.floor(state / CLIMB) % 2 ~= 0 then", "then"),
    "steps run": (STEP, "    if key then level.hold_action(key) end\n", ""),
    "a run at a walk's number": (STEP, "(runs and math.max(1, actor:get_actor_run_coef()) or 1)", "1"),
    "low crouch": (STEP, "local slow = has(CROUCH) or", "local slow ="),
    "a step stops a lean": (LEAN, "and not head_look_step.moving() ", ""),
    "an error in the zoom takes the view": (CORE, "    local ok, err = pcall(work, ...)\n    if ok then return end\n    broken[name] = true", "    local ok, err = true, work(...)\n    if ok then return end\n    broken[name] = true"),
}
FREE_ZOOM = """
    Free_ZoomV2_mcm = { freezooming = false, free_zoom_mult = 0.61 }
    function W.free_zoom(down)      -- its toggleFreezoom and change_zoom: numbers of its own, set and never asked for
        Free_ZoomV2_mcm.freezooming = down
        local fov = down and 75 * 0.61 or 75
        exec_console_cmd("fov " .. fov)
        exec_console_cmd("mouse_sens " .. fov * 0.25 / 75)
    end
"""
STEPS = {"step": True}


def settle(g, ms=1500):
    return g.run(ms).w


def leans_in():
    g = Game().head(near=7)
    near("a little is nothing", settle(g).fov, 75, 0.001)
    seen = [settle(g.head(near=n)).fov for n in (10, 13, 16, 18, 25)]
    check("the further the closer", all(a > b for a, b in zip([75] + seen, seen[:4])), seen)
    near("half way", seen[1], 75 * (1 - 0.39 / 2), 1)
    near("all of it", seen[4], 75 * 0.61, 0.05)
    near("the mouse with it", g.w.mouse_sens, 0.25 * 0.61, 0.001)
    w = settle(g.head())
    check("and back, exactly", abs(w.fov - 75) < 1e-4 and abs(w.mouse_sens - 0.25) < 1e-6, w.fov, w.mouse_sens)
    sets = w.sets
    check("nothing is set at rest", settle(g).sets == sets)
    near("an option", settle(Game(options={"zoom_most": 80, "zoom_start": 2, "zoom_full": 5}).head(near=6)).fov, 60, 0.05)
    near("off", settle(Game(options={"zoom": False}).head(near=20)).fov, 75, 1e-6)
    g = Game().head(near=-7)
    near("a little back is nothing", settle(g).fov, 75, 0.001)
    back = [settle(g.head(near=-n)).fov for n in (10, 13, 16, 18, 40)]
    check("the further back the more there is to see", all(b > a for a, b in zip([75] + back, back[:4])), back)
    near("a little more", back[4], 75 * 1.07, 0.05)
    near("the mouse with it too", g.w.mouse_sens, 0.25 * 1.07, 0.001)
    near("and back again", settle(g.head()).fov, 75, 1e-4)
    near("100 is off", settle(Game(options={"zoom_back": 100}).head(near=-30)).fov, 75, 1e-3)
    near("the other way around", settle(Game(options={"invert_near": True}).head(near=-20)).fov, 75 * 0.61, 0.05)


def smoothly():
    g = Game()
    at = len(g.w.trace)
    fovs = [r["fov"] for r in g.head(near=20).run(1500).head(near=-20).run(1500).head(near=20).run(1500).head().run(1500).frames(at)]
    check("no jump", max(abs(a - b) for a, b in zip(fovs, fovs[1:])) < 4, max(abs(a - b) for a, b in zip(fovs, fovs[1:])))
    g = Game(options={"arms": False}).head(20).run(1500)
    at = len(g.w.trace)
    for r in g.head(20, near=20).run(1000).head(20).run(1000).frames(at + 1):
        near("the gun stays at the aim meanwhile", r["gun_yaw"], 0, 0.1)


def the_head_alone():
    """Turning, nodding and tilting move the face, but not the body."""
    g = Game(options={**STEPS, "step_start": 2})
    for pose in ((0, 0, 28), (0, 0, -28), (45, 0, 0), (-45, 0, 0), (0, 40, 0), (0, -40, 0), (30, -20, 15)):
        at = len(g.w.trace)
        for r in g.head(*pose).run(1200).frames(at + 1):
            check("no step", r["step"] == 0, pose, r["step"])
            near("nor a move", r["x"], 100, 1e-6)
            near("no zoom", r["fov"], 75, 0.001)


def how_the_player_sits():
    g = Game(options={**STEPS, "center_key": 60})
    settle(g.head(side=12, near=14))
    check("steps and zooms", g.w.x > 100.2 and g.w.fov < 70, g.w.x, g.w.fov)
    x = g.w.x
    g.w.press(60)
    settle(g, 2500)
    near("the center key: that is how the player sits now, and where they stand", g.w.x, x, 0.02)
    near("no zoom", g.w.fov, 75, 1e-3)
    g = Game(options=STEPS, tracker=False).head(side=12, near=14).connect().run(3500)
    check("so is the first second", g.w.x == 100 and abs(g.w.fov - 75) < 1e-3, g.w.x, g.w.fov)
    settle(g.stop(), 33000)
    settle(g.head(side=30, near=34).connect(), 4000)
    check("and that of a tracker that comes back", g.w.x == 100 and abs(g.w.fov - 75) < 1e-3, g.w.x, g.w.fov)
    g = Game(options=STEPS).head(side=-12).run(90).do("head_look.recenter()")
    x = g.run(100).w.x
    g.head().run(3000)                                              # still sitting down
    near("not the first pose", g.w.x, x, 0.05)


def what_the_tracker_says():
    """OpenTrack bends and stretches the place; the tracker's own is taken, if it is there."""
    for raw in (True, False):
        real = fake_tracker.heap

        def heap(count, x=0.0, z=0.0, **angles):
            v = list(struct.unpack(fake_tracker.LAYOUT, real(count, x=x, z=z, **angles)))
            if raw:
                v[6], v[8] = 200 - v[6] * 3, 77                     # what OpenTrack made of it
            else:
                v[9:15] = [0.0] * 6
            return struct.pack(fake_tracker.LAYOUT, *v)
        fake_tracker.heap = heap
        try:
            g = Game(options=STEPS)
            g.do("head_look.recenter()").run(1500)
            settle(g.head(side=-14, near=20))
            check("to the left, raw %s" % raw, g.w.x < 99.8, g.w.x)
            near("and in", g.w.fov, 75 * 0.61, 0.05)
        finally:
            fake_tracker.heap = real


def free_zoom():
    g = Game(setup=FREE_ZOOM)
    g.do("W.free_zoom(true)").run(200)
    near("its own", g.w.fov, 45.75, 0.001)
    at = len(g.w.trace)
    settle(g.head(near=20))
    g.do("W.free_zoom(false)").run(400)
    near("the head holds it", g.w.fov, 45.75, 0.05)
    g.do("W.free_zoom(true)").run(400)
    for r in g.frames(at + 1):
        near("never both, never neither", r["fov"], 45.75, 0.1)
        near("nor for the mouse", r["sens"], 0.25 * 0.61, 0.001)
    settle(g.head())
    near("the button holds it", g.w.fov, 45.75, 0.001)
    g.do("W.free_zoom(false)").run(100)
    near("and all is back", g.w.fov, 75, 0.001)
    settle(g.head(near=-20))
    g.do("W.free_zoom(true)").run(400)
    near("who holds the button doesn't want to see more", g.w.fov, 45.75, 0.001)
    g.do("W.free_zoom(false)").run(400)
    near("who leans back does", g.w.fov, 75 * 1.07, 0.05)


def other_scripts():
    """They see and set the numbers without the zoom."""
    g = Game()
    settle(g.head(near=20))
    g.do("W.kept = get_console_cmd(2, 'fov') exec_console_cmd('fov ' .. W.kept * 1.02)")        # the kick of a shot
    g.run(60)
    near("sees its own", g.w.kept, 75, 0.001)
    near("a kick on top", g.w.fov, 75 * 1.02 * 0.61, 0.05)
    g.do("exec_console_cmd('fov ' .. W.kept) exec_console_cmd('g_aimpos off')").run(60)
    near("and back", g.w.fov, 75 * 0.61, 0.05)
    g.do("W.console_set('fov', 90)").run(60)                        # get_console():execute, which nobody hears of
    near("the console's own", g.w.fov, 90 * 0.61, 0.05)
    near("is the player's then", settle(g.head()).fov, 90, 0.001)


def larger(fov, than):
    return math.tan(math.radians(than) / 2) / math.tan(math.radians(fov) / 2)


GUNS = (                                                            # what is in the gun's files; is it larger from the hip too?
    ("", True), ("W.ini['wpn_ak74.hud_fov_addition_modifier'] = 0.1", True), ("W.item = nil", True),
    ("W.ini['wpn_ak74.hud_fov'] = 0.65", False), ("W.ini['wpn_ak74.hud_fov'] = 0.6 W.ini['wpn_ak74.hud_fov_addition_modifier'] = -0.1", False),
    ("W.ini['wpn_ak74.hud_fov'] = 0.65 W.ini['wpn_ak74.hud_fov_aim_factor'] = 0.8", False),
    ("W.hud_fov_aim_factor = 0.9 W.ini['wpn_ak74.hud_fov_aim_factor'] = 0.8", True),
    ("W.hud_fov_aim_factor = 0.9 W.ini['wpn_ak74.hud_fov'] = 0.65 W.ini['wpn_ak74.hud_fov_aim_factor'] = 0.8", False),
)


def the_gun_too():
    """Not binoculars behind a gun: the gun and its sights come closer by as much as everything else."""
    for setup, hip in GUNS:
        for sights in (False, True):
            plain, g = Game(setup=setup).set(zoom=sights).run(1500), Game(setup=setup).set(zoom=sights)
            before = g.w.hud_fov, g.w.hud_fov_aim_factor
            settle(g.head(near=20))
            world = larger(g.w.seen_fov, plain.w.seen_fov)
            near("the world", world, larger(45.75, 75), 0.005)
            near("the gun with it, sights %s: %s" % (sights, setup), larger(g.w.gun_fov(), plain.w.gun_fov()), world if hip or sights else 1, 0.03)
            settle(g.head())
            check("and back", abs(g.w.hud_fov - before[0]) < 1e-5 and abs(g.w.hud_fov_aim_factor - before[1]) < 1e-5, g.w.hud_fov, g.w.hud_fov_aim_factor)
        g = Game(setup=setup).head(near=-20).run(1500)
        near("and smaller when leaning back", larger(g.w.gun_fov(), Game(setup=setup).run(1500).w.gun_fov()), larger(75 * 1.07, 75) if hip else 1, 0.01)
    for setup, _ in GUNS:                                           # head turned, sights up and down, in and out: the gun stays on the aim
        if "nil" in setup:
            continue
        g = Game(setup=setup, options={"aim_strength": 100, "gaze": False})
        settle(g.head(15))
        at = len(g.w.trace)
        for near_by, sights in ((20, False), (-20, False), (-20, True), (20, True), (0, True), (20, True), (20, False), (0, False)):
            g.head(15, near=near_by).set(zoom=sights).run(700)
        off = max(abs(r["gun_yaw"]) for r in g.frames(at + 1))
        near("on the aim all the time: " + setup, off, 0, 0.35)
    g = Game()
    settle(g.head(near=20))
    g.do("W.kept = get_console_cmd(2, 'hud_fov') exec_console_cmd('hud_fov 0.4')").run(400)       # as 3DSS does for a scope
    near("others see their own", g.w.kept, 0.45, 1e-6)
    near("and set it", larger(g.w.gun_fov(), 0.4 * 83), larger(45.75, 75), 0.01)
    near("which stays", settle(g.head()).hud_fov, 0.4, 1e-5)
    g = Game(setup="W.ini['wpn_ak74.hud_fov'] = 0.65 W.no_aim_factor = true").set(zoom=True)
    settle(g.head(near=20))
    check("an engine without that number is asked once", g.w.refused == 1 and "after an error" not in g.log, g.w.refused, g.log)


def given_back():
    for what in ("W.open_menu(true)", "W.leave()", "W.die()"):
        g = Game()
        settle(g.head(near=20))
        g.do(what)
        check(what, abs(g.w.fov - 75) < 1e-4 and abs(g.w.mouse_sens - 0.25) < 1e-6 and abs(g.w.hud_fov - 0.45) < 1e-6 and g.w.hud_fov_aim_factor == 0, g.w.fov, g.w.mouse_sens)
    for what in ("menu", "talking", "vehicle"):
        g = Game()
        settle(g.head(near=20))
        near(what, settle(g.set(**{what: True})).fov, 75, 0.001)
    g = Game()
    settle(g.head(near=20))
    near("the tracker stops", settle(g.stop(), 3000).fov, 75, 0.001)


def through_a_scope():
    """No rebound: the zoom of the lean stays as it is while the sights or a scope go up and down."""
    for scope in (None, 30):                                        # a 3D scope magnifies in its lens; an older one has a field of view of its own
        g = Game()
        settle(g.head(near=20))
        at = len(g.w.trace)
        for up in (True, False, True, False):
            g.set(zoom=up, scoped=up, scope=scope if up else None).run(400)
        seen_at = [r["fov"] for r in g.frames(at + 1)]
        check("nothing but the two", all(min(abs(f - 45.75), abs(f - (scope or 45.75))) < 0.1 for f in seen_at), scope, sorted(set(round(f, 1) for f in seen_at)))
        near("the mouse as before", g.w.mouse_sens, 0.25 * 0.61, 0.001)
        g.set(zoom=True, scoped=True, scope=scope).run(300).head().run(1500).set(zoom=False, scope=None)
        near("leaned back behind the scope", settle(g).fov, 75, 0.001)


def meters(g, cm=0, ms=1500, **head):
    """Where the player stands, to the right of where the game began, once the body is there."""
    return settle(g.head(side=cm, **head), ms).x - 100


def half_steps():
    """Out as far as the body, for as long as the body, and back to the same spot."""
    near("off unless asked for", meters(Game(), 15), 0)
    for key in (56, 0):                                             # a walk key, or none
        for inertia in (20, 60, 120):
            for way in (1, -1):
                g = Game(options=STEPS).set(walk_key=key, inertia=inertia)
                near("a little is nothing", meters(g, 5 * way), 0)
                for cm, to in ((9, 0.15), (11, 0.25), (16, 0.5), (30, 0.5), (11, 0.25)):
                    near("as far as the body: %d cm, inertia %d, key %d" % (cm, inertia, key), meters(g, cm * way) * way, to, 0.13)
                x = g.w.x
                at = len(g.w.trace)
                check("and it stays there", abs(meters(g, 11 * way, 3000) - x + 100) < 0.005 and all(r["step"] == 0 for r in g.frames(at + 1)), x)
                near("and back", meters(g), 0, 0.045)
                near("not to the front", g.w.z, -50, 0.035)
                check("the speed too", g.w.walk_accel == 17)
    near("an option", meters(Game(options={**STEPS, "step_far": 100}), 20), 1, 0.065)
    near("the other way around", meters(Game(options={**STEPS, "invert_side": True}), 20), -0.5, 0.065)


def quick_and_quiet():
    g = Game(options=STEPS).set(walk_key=56).head(side=20)
    at = len(g.w.trace)
    g.run(1500)
    xs = [r["x"] - 100 for r in g.frames(at + 1)]
    check("there in less than a second", next(i for i, x in enumerate(xs) if x > 0.43) * 16 < 900, xs[-1])
    check("never far past it", max(xs) < 0.56, max(xs))
    slippery = Game(options=STEPS).set(walk_key=56, inertia=90).head(side=11).run(1500)
    furthest = max(r["x"] for r in slippery.frames(1))
    check("nor out too far and back again", furthest - slippery.w.x < 0.01, furthest, slippery.w.x)
    check("a walk at most", max(r["step"] for r in g.frames(at + 1)) <= 17.01)
    g.head().run(200)
    check("quietly", g.w.step[32])
    settle(g, 3000)
    at = len(g.w.trace)
    r = random.Random(3)
    for _ in range(300):                                            # a body that isn't still
        g.head(side=11 + r.uniform(-0.4, 0.4)).run(33)
    walked = [f["step"] != 0 for f in g.frames(at + 90)]
    check("no fidgeting", sum(walked) < 0.05 * len(walked), sum(walked), len(walked))


def the_same_corner():
    """Turning out there changes nothing about the way back."""
    for yaw in (35, 90, 180, -60, -135):
        g = Game(options=STEPS)
        near("out", meters(g, 16), 0.5, 0.065)
        x = g.w.x
        g.w.yaw = yaw
        near("turning moves nobody", meters(g, 16), x - 100, 0.001)
        meters(g, 11)
        check("half way back is on the same line", abs(g.w.x - 100.25) < 0.13 and abs(g.w.z + 50) < 0.045, yaw, g.w.x, g.w.z)
        meters(g, 0, 2500)
        check("back behind the corner", abs(g.w.x - 100) < 0.045 and abs(g.w.z + 50) < 0.045, yaw, g.w.x, g.w.z)
    g = Game(options=STEPS)
    g.w.yaw = 90
    meters(g, 16)
    near("to the right of the player", g.w.z, -50.5, 0.065)
    near("not of the map", g.w.x, 100, 0.03)


def a_wall():
    g = Game(options=STEPS)
    g.w.walls.right = 100.2
    near("as far as it goes", meters(g, 16), 0.2, 0.01)
    at = len(g.w.trace)
    g.run(3000)
    check("no walking on the spot", all(r["step"] == 0 for r in g.frames(at + 1)))
    near("and back", meters(g), 0, 0.035)
    meters(g, 16)
    g.w.walls.left = 100.15                                         # a door has closed behind
    near("not all the way back", meters(g), 0.15, 0.01)
    g.w.walls.left = None
    near("nor later on", meters(g, 0, 3000), 0.15, 0.01)
    near("the corner is still the corner", meters(g, -16), -0.5, 0.065)
    g = Game(options=STEPS).run(500)
    for _ in range(50):                                             # a crowd shoves the player along, slowly
        g.w.x += 0.02
        g.run(32)
    near("shoved: steps out from there", meters(g, 16), 1.5, 0.065)
    near("and back to there", meters(g), 1, 0.045)


def step_and_lean():
    for key in (56, 0):
        g = Game(options=STEPS).set(walk_key=key)
        near("a step", meters(g, 14), 0.4, 0.065)
        g.head(roll=20, side=14).run(1500)
        check("and a lean with it", g.w.lean > 5 and g.w.x > 100.33, g.w.lean, g.w.x)
        g.head(roll=20).run(1500)
        check("the lean alone", g.w.lean > 5 and abs(g.w.x - 100) < 0.04, g.w.lean, g.w.x)
        g.head(roll=20, side=16).run(1500)
        check("out again", g.w.lean > 5 and g.w.x > 100.43, g.w.lean, g.w.x)
        g.head().run(1500)
        check("both back: hidden", g.w.lean == 0 and abs(g.w.x - 100) < 0.04, g.w.lean, g.w.x)
        g.head(roll=20, side=16).run(450)
        check("the lean doesn't wait for the step", g.w.lean > 3, g.w.lean)
        g.run(1050)
        check("both at once", g.w.lean > 5 and g.w.x > 100.43, g.w.lean, g.w.x)
    g = Game(options={**STEPS, "step_far": 100}).head(side=20).run(250).head(roll=25, side=20).run(330)
    check("a lean begins in the middle of a step", g.w.stepped != 0 and g.w.lean > 2, g.w.stepped, g.w.lean)
    g = Game(options=STEPS).set(walk_key=56, moving=16).head(side=20).run(200)
    check("crouched, not lower", g.w.x > 100 and not g.w.step[32], g.w.x)


def fingers_win():
    for dik, side in ((17, 0), (31, 0), (30, -1), (32, 1), (203, -1), (205, 1)):
        g = Game(options=STEPS)
        meters(g, 11)
        g.w.finger(dik, True)
        w = settle(g, 300)
        near("key %d" % dik, w.stepped, side * 17 * 2.1, 0.01)
        g.head(side=-20).run(300)                                   # and the body may do what it likes
        near("key %d, still" % dik, g.w.stepped, side * 17 * 2.1, 0.01)
        g.head(side=11).run(700)
        g.run(1000)
        g.w.finger(dik, False)
        g.run(450)
        x, z = g.w.x, g.w.z
        check("nobody is pulled back", abs(settle(g).x - x) < 0.005 and abs(g.w.z - z) < 0.005 and abs(x - 100) + abs(z + 50) > 1.5, x, z)
        g.head().run(2000)
        near("the shift is taken back from there", g.w.x, x - 0.25, 0.065)


def a_key_held_from_before():
    g = Game(options=STEPS)
    g.head(side=-16).run(150)                                       # and one that is pressed during a step, the second one for that side
    g.w.finger(205, True)
    near("in the middle of a step", g.run(300).w.stepped, 17 * 2.1, 0.01)
    g = Game(options=STEPS)
    g.head(side=-16).run(150)
    g.do("W.held[32] = true")                                       # nor of this one, in the middle of a step
    near("no press, but it wins", g.run(300).w.stepped, 17 * 2.1, 0.01)
    g = Game(options=STEPS)
    g.do("W.held[32] = true")                                       # no press was heard of
    near("wins too", settle(g.head(side=-14)).stepped, 17 * 2.1, 0.01)


def nobody_walks_off():
    g = Game(options={**STEPS, "step_far": 100})
    x = meters(g, 16, 80)
    g.lost = True
    x = g.run(700).w.x
    check("the tracker doesn't see the face: no farther", 100.03 < x < 100.8, x)
    near("and nobody moves", settle(g, 500).x, x, 0.001)
    g.lost = False
    near("it does again", meters(g, 16), 1, 0.065)
    near("and back", meters(g), 0, 0.035)
    x = meters(g, 14)
    near("it stops: not left in the open", settle(g.stop(), 3500).x - 100, 0, 0.045)
    near("somebody gets up", meters(Game(options=STEPS), 80), 0)
    for what, to in (("menu", True), ("talking", True), ("cam", 2), ("moving", 2048), ("moving", 1)):
        g = Game(options=STEPS).set(**{what: to})
        check(what, meters(g, 14) == 0 and g.w.walk_accel == 17, g.w.x)
    g = Game(options=STEPS)
    g.do("db.actor:set_actor_walk_accel(0)")
    check("another mod stops the player", meters(g, 14) == 0 and g.w.walk_accel == 0, g.w.walk_accel)
    for ahead in (0.8, 30):                                         # pushed, or put somewhere else, while the game talks
        g = Game(options=STEPS)
        meters(g, 14)
        z = g.set(menu=True).run(500).w.z + ahead
        g.set(z=z, menu=False).run(2000)
        near("moved: not pulled back", g.w.z, z, 0.001)
    g = Game(options=STEPS)
    x = meters(g, 14)
    g.option(**{**STEPS, "step": False})
    near("off", meters(g, 14), x)
    g.head().run(500)
    g.option(**STEPS)
    near("on again: nobody is pulled back", settle(g).x - 100, x)


def a_camera_that_saves_the_speed():
    """Cinematic Camera - CLIKRAD reads the walking speed between two of our frames, sets 0, and later sets what it read."""
    for frozen in (0, 50, 2000):
        for still in (True, False):                                 # the body stays shifted, or goes back meanwhile
            g = Game(options=STEPS)
            g.head(side=16)
            while g.w.walk_accel == 17:
                g.w.frame()
            g.do("W.saved = db.actor:get_actor_walk_accel() db.actor:set_actor_walk_accel(0)")
            check("a borrowed speed was saved", 0 < g.w.saved < 17, g.w.saved)
            if not still:
                g.head()
            if frozen:
                check("the player stands", g.run(frozen).w.walk_accel == 0, g.w.walk_accel)
            g.do("db.actor:set_actor_walk_accel(W.saved)")
            w = settle(g.head())
            check("the player's own speed is back", w.walk_accel == 17 and w.stepped == 0, frozen, still, w.walk_accel)


def an_error_costs_only_itself():
    for module in ("head_look_zoom", "head_look_step"):
        g = Game(options=STEPS)
        settle(g.head(20, side=8, near=12))
        g.do(module + ".follow = function() error('broken') end")
        settle(g)
        check("the view goes on", g.look.view_yaw > 20, g.look.view_yaw)
        check("once in the log", g.log.count("after an error") == 1, g.log)
        w = g.w
        if module == "head_look_zoom":
            near("the zoom is off", w.fov, 75, 0.001)
        else:
            check("the steps are off", w.stepped == 0 and w.walk_accel == 17, w.stepped)


def any_body():
    """A restless body: the numbers always come back."""
    r = random.Random(5)
    for _ in range(25):
        g = Game(options={**STEPS, "center_key": 60}, setup=FREE_ZOOM).set(walk_key=r.choice((0, 56)))
        for _ in range(12):
            g.head(r.uniform(-40, 40), r.uniform(-25, 25), r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(-20, 30))
            g.do(r.choice(("", "", "W.free_zoom(true)", "W.free_zoom(false)", "W.finger(17, true)", "W.finger(17, false)", "W.open_menu(true) W.open_menu(false)")))
            g.set(zoom=r.random() < 0.3, menu=r.random() < 0.2).run(r.randint(16, 700))
        g.do("W.free_zoom(false) W.finger(17, false)").set(menu=False).head().run(2000)
        w = g.w
        check("no error", "after an error" not in g.log, g.log)
        check("all is back", abs(w.fov - 75) < 1e-3 and abs(w.mouse_sens - 0.25) < 1e-5 and w.walk_accel == 17 and w.stepped == 0, w.fov, w.mouse_sens, w.walk_accel, w.stepped)


if __name__ == "__main__":
    run([leans_in, smoothly, the_gun_too, the_head_alone, how_the_player_sits, what_the_tracker_says, free_zoom, other_scripts, given_back, through_a_scope,
         half_steps, quick_and_quiet, the_same_corner, a_wall, step_and_lean, fingers_win, a_key_held_from_before, nobody_walks_off,
         a_camera_that_saves_the_speed, an_error_costs_only_itself, any_body], MUTANTS)
