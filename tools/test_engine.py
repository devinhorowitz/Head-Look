"""The pretend camera against numbers from the engine's own code (tools/engine), the turn files, and the
strengths that head_look_math.script works out: do they give the view that was asked for?"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_turns  # noqa: E402
from pretend_game import CAMERA, HERE, MATH, Game, check, near, run, turns  # noqa: E402

MUTANTS = {
    "the gun comes along too far": (MATH, "dot(k, vi) / ratio", "dot(k, vi)"),
    "up and down ignores the ratio": (MATH, "dot(k, level_j) / ratio", "dot(k, level_j)"),
    "the horizon tilts": (MATH, "return gun_yaw, gun_pitch, rest_yaw, rest_pitch, rest_roll", "return gun_yaw, gun_pitch, rest_yaw, rest_pitch, 0"),
    "lengths brought back to 1": (MATH, "dot(vk, side) / dot(side, side) / scale", "dot(vk, side) / scale"),
    "ratio upside down": (MATH, "tan(rad(world_fov) / 2) / tan(rad(gun_fov) / 2)", "tan(rad(gun_fov) / 2) / tan(rad(world_fov) / 2)"),
    "the turns in the wrong order": (CAMERA, "for i = #TURNS, 1, -1 do", "for i = 1, #TURNS do"),
    "a turn that takes the gun along": (CAMERA, '{ id = 8462003, file = "head_look\\\\yaw.anm", gun = false }', '{ id = 8462003, file = "head_look\\\\yaw.anm", gun = true }'),
}
FILES = ("yaw", "pitch", "yaw", "pitch", "roll")


def pretend_camera():
    """Sixty cases, worked out by the engine's own matrices, and by the pretend game."""
    g = Game(setup="W.ini['wpn_ak74.nearwall_speed_mod'] = 1e6")     # the gun has its new size at once
    files = turns()
    for case in json.load(open(os.path.join(HERE, "engine", "numbers.json"))):
        pitch, world, hud, *strength = case["in"]
        g.set(pitch=math.degrees(pitch), fov=world, hud_fov=hud / 83)
        g.w.effectors = g.lua.table_from([g.lua.table_from({"id": i, "turn": g.lua.table_from(files["head_look\\%s.anm" % f]), "hud": i < 2, "power": s})
                                          for i, (f, s) in enumerate(zip(FILES, strength))])
        g.w.camera()
        v, u = g.w.view, g.w.gun
        got = [*v.d.values(), *v.n.values(), *u.d.values(), *u.n.values()]
        off = max(abs(a - b) for a, b in zip(got, case["out"]))
        check("the same view and gun", off < 2e-4, off, case["in"])
        look = g.look
        # hud_to_world_dir also has the two cameras' near planes in it, which the pretend game leaves out
        yaw, up = math.radians(look.gun_yaw), math.radians(look.gun_pitch)
        same = sum(a * b for a, b in zip(case["out"][12:], (math.sin(yaw) * math.cos(up), math.sin(up), math.cos(yaw) * math.cos(up))))
        near("the gun is drawn there", math.degrees(math.acos(min(1, same))), 0, 0.1)


def turn_files():
    for name in make_turns.TURNS:
        data = open(make_turns.path(name), "rb").read()
        check(name + " is as the tool writes it", data == make_turns.turn(name))
        near(name + ": one curve turns", sum(map(abs, make_turns.read(data))), 0.1, 1e-6)


def any_view():
    """Any turn of the head, from any aim, with any two fields of view: the view is where it was asked for,
    the horizon is level but for the tilt, and the gun is drawn at the aim, where its shots go."""
    random.seed(3)
    g = Game(setup="W.ini['wpn_ak74.nearwall_speed_mod'] = 1e6")     # the gun has its new size at once
    solve = g.lua.globals().head_look_camera
    for _ in range(300):
        up, yaw = random.uniform(-70, 70), random.uniform(-75, 75)
        pitch, roll = random.uniform(-40, 40), random.uniform(-20, 20)
        pitch = max(-78 - up, min(78 - up, pitch))
        g.set(yaw=0, pitch=up, fov=random.uniform(50, 90), hud_fov=random.uniform(0.3, 0.6), aimpos=True)
        for _ in range(12):
            g.w.now += 16
            g.lua.globals().head_look_zoom.follow(g.lua.globals().db.actor, 0, 1, 1, 0.016)
            solve.turn(g.lua.globals().db.actor, yaw, pitch, roll, True)
            g.w.camera()
        look, seen = g.look, (up, yaw, pitch, roll)
        near("sideways", look.view_yaw, yaw, 0.05)
        near("up and down", look.view_pitch, up + pitch, 0.05)
        near("the tilt", look.tilt, roll, 0.05)
        check("the gun is drawn at the aim", abs(look.gun_yaw) < 0.05 and abs(look.gun_pitch - up) < 0.05, look.gun_yaw, look.gun_pitch - up, seen)
        check("and shoots there", abs(look.shot_yaw) < 0.05 and abs(look.shot_pitch - up) < 0.05)


run([pretend_camera, turn_files, any_view], MUTANTS)
