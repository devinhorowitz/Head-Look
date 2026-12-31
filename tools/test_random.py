"""Random play: hundreds of things happen in any order, and what must always hold is checked in every frame.

    python tools/test_random.py             the games the build plays, always the same ones
    python tools/test_random.py 500 7000    game 7000 and the 499 after it, to look for something new

A problem names its game and the last things that happened, so it can be played again.
"""
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CAMERA, CORE, LAMP, LEAN, STEP, ZOOM, Failed, Game, run  # noqa: E402

MUTANTS = {
    "the lean isn't given back": (LEAN, "    if full then actor:set_actor_lookout_coef(full) end\n", ""),
    "the setting isn't given back": (CAMERA, 'exec_console_cmd(name .. (yes and " on" or " off"))', 'if yes then exec_console_cmd(name .. " on") end'),
    "the zoom isn't given back": (ZOOM, "        if back[name] then exec", "        if back[name] and name ~= 'fov' then exec"),
    "the walking speed isn't given back": (STEP, "then actor:set_actor_walk_accel(base) end", "then end"),
    "the lamp has two beams": (LAMP, "    torch:update_torch()\n", ""),
    "the lamp goes dark": (LAMP, "if torch and torch:id() == hidden then torch:enable_torch(true) end", ""),
    "the gun leaves the aim": (CAMERA, "gun_ratio(head_look_zoom.next_fov(device().fov), head_look_zoom.gun_fov(fov))", "gun_ratio(75, fov)"),
}
GAMES, STEPS = 80, 60
CENTER, PAUSE = 60, 61
SHIFT = 42
MOVE_KEYS = 17, 31, 30, 32, 203, 205                        # W, S, A, D, and a second one for the last two
LEAN_KEYS = 16, 18, 200, 201                                # Q, E, and a second one for each
ENGINES = (None, None, "W.make_bodycam(0, true)", "db.actor.get_actor_direction, db.actor.set_actor_direction = nil, nil")


def wrapped(a):
    return (a + 180) % 360 - 180


class Player:
    def __init__(self, seed):
        self.r, self.seed, self.done = random.Random(seed), seed, []
        self.on, self.own, self.zoomed, self.muzzle, self.fov = True, False, False, True, 75
        engine = ENGINES[seed % len(ENGINES)]
        self.g = Game(options=dict(center_key=CENTER, pause_key=PAUSE, step=True), setup=engine)
        self.w = self.g.w
        # what the camera is asked for in the end: the mod's own number may be more while the gun swings to the gaze
        self.g.do("local turn = head_look_camera.turn head_look_camera.turn = function(...) local seen = turn(...) W.sent = seen and seen.yaw or 0 return seen end")
        self.w.keys_first = seed // len(ENGINES) % 2 == 1   # both orders of the keys and the update
        self.g.do("""
            W.make_torch()
            for k, v in pairs({ light_section = "lamp" }) do W.ini["device_torch." .. k] = v end
            for k, v in pairs({ range_r2 = 25, spot_angle = 60, color_r2 = "1,0.9,0.9,0.9", omni_range_r2 = 0.75, omni_color_r2 = "0.5,0.4,0.4,0.1" }) do W.ini["lamp." .. k] = v end
        """)
        self.last = self.w.now
        self.tilt = 10                                      # the farthest so far; the pretend head's to begin with
        self.kept = None                                    # the view, less the aim, in the last frame

    def fail(self, what, *seen):
        raise Failed("game %d, %s (%s) after %s" % (self.seed, what, ", ".join("%.2f" % s if isinstance(s, float) else str(s) for s in seen), "; ".join(self.done[-8:])))

    # ------------------------------------------------------------------ what can happen

    def turn_head(self):
        r = self.r
        self.g.head(r.uniform(-60, 60), r.uniform(-40, 40), r.choice((0, r.uniform(-45, 45))), r.choice((0, r.uniform(-30, 30))), r.choice((0, r.uniform(-20, 30))), r.choice((0, r.uniform(-15, 15))))
        self.tilt = max(self.tilt, abs(self.g.pose["roll"]))

    def straight(self):
        self.g.head()

    def tracker(self):
        self.g.stop() if self.g.sends else self.g.connect()

    def sights(self):
        w = self.w
        w.zoom = not w.zoom
        w.zoom_type = self.r.choice((0, 0, 0, 1, 2)) if w.zoom else 0
        w.launcher = "up" if w.zoom_type == 2 else False
        w.scope = self.r.choice((None, 55.3, 30.3, 10.3)) if w.zoom else None    # not 30: 75 at a zoom of 40% is 30 too, and for a frame nobody can tell them apart

    def gun(self):
        self.w.item = self.r.choice(("wpn_ak74", "wpn_near", None))

    def state(self):
        """Something that has the view to itself for a while."""
        name = self.r.choice(("menu", "talking", "vehicle"))
        self.w[name] = True
        self.done[-1] += " " + name
        self.pass_time(self.r.choice((30, 200, 1500)))
        self.w[name] = False

    def camera(self):
        self.w[self.r.choice(("cam", "freelook"))] = 1
        self.pass_time(self.r.choice((30, 200, 1500)))
        self.w.cam, self.w.freelook = 0, 0

    def main_menu(self):
        self.w.open_menu(True)
        if self.w.aimpos != self.own or self.w.aimpos_zoom != self.muzzle:
            self.fail("the menu would save a borrowed setting", self.w.aimpos, self.w.aimpos_zoom)
        if abs(self.w.fov - 75) > 1e-3 or abs(self.w.mouse_sens - 0.25) > 1e-5 or abs(self.w.hud_fov - 0.45) > 1e-5 or self.w.hud_fov_aim_factor != 0:
            self.fail("the menu would save the zoom", self.w.fov, self.w.mouse_sens)
        self.g.run(self.r.choice((100, 3000)))
        if self.r.random() < 0.5:
            self.setting()
        self.w.open_menu(False)

    def setting(self):
        """The player, or another mod, sets g_aimpos."""
        self.own = self.r.random() < 0.5
        self.w.commands[len(self.w.commands) + 1] = "player"
        self.w.aimpos = self.own
        self.w.send("on_console_execute", "g_aimpos", "on" if self.own else "off")

    def option(self):
        r = self.r
        name, value = r.choice((
            ("on", r.random() < 0.85), ("feel", r.choice(("auto", "follow", "glance", "bodycam", "own"))), ("gaze", r.random() < 0.6),
            ("tilted", r.random() < 0.6), ("lean", r.random() < 0.7), ("aim_strength", r.choice((0, 0, 50, 100))), ("shots", r.random() < 0.8),
            ("yaw_most", r.choice((10, 75))), ("pitch_most", r.choice((5, 60))), ("roll_strength", r.choice((0, 100))), ("smooth", r.choice((0, 40, 100))),
            ("start", r.choice((0, 30))), ("soft_center", r.choice((0, 20))), ("yaw_strength", r.choice((25, 600))), ("invert_yaw", r.random() < 0.5),
            ("lean_start", r.choice((5, 30))), ("lean_full", r.choice((10, 45))), ("zoom", r.random() < 0.8), ("zoom_start", r.choice((2, 20))), ("zoom_full", r.choice((5, 40))), ("zoom_most", r.choice((40, 95))),
            ("step", r.random() < 0.8), ("step_start", r.choice((2, 20))), ("step_full", r.choice((5, 35))), ("invert_side", r.random() < 0.5), ("demo", r.random() < 0.3), ("show", r.random() < 0.5),
            ("head", r.random() < 0.7), ("lamp", r.random() < 0.8), ("arms", r.random() < 0.7), ("arms_down", r.choice((5, 18, 60))), ("arms_left", r.choice((10, 50, 75))), ("head_size", r.choice((50, 250)))))
        self.done[-1] += " %s=%s" % (name, value)
        self.g.option(**{name: value})
        if name in ("gaze", "aim_strength"):
            self.settle = 3                                 # another way to aim: it holds at once

    def key(self):
        dik = self.r.choice((CENTER, CENTER, 30, PAUSE))
        self.paused = self.paused != (dik == PAUSE)
        self.w.press(dik)

    def finger(self):
        dik = self.r.choice(LEAN_KEYS)
        self.w.finger(dik, not self.w.held[dik])

    def walk(self):
        """A finger on one of the movement keys, or off it."""
        dik = self.r.choice(MOVE_KEYS)
        self.w.finger(dik, not self.w.held[dik])

    def shot(self):
        """A script that changes the field of view for a moment, as the kick of a shot does."""
        self.g.do("W.kept = get_console_cmd(2, 'fov') exec_console_cmd('fov ' .. W.kept * 1.02)")
        self.pass_time(self.r.choice((0, 75, 300)))
        self.g.do("exec_console_cmd('fov ' .. W.kept)")

    def wall(self):
        self.w.wall = self.r.choice((90, 90, 10, 0))
        self.w.ahead = self.r.choice((50, 50, 0.6, 0.1, 0))

    def sprint(self):
        self.w.moving = self.r.choice((0, 0, 1, 5, 33, 17, 4097))

    def shift(self):
        w = self.w
        w.moving = self.r.choice((1, 1, 1, 5, 0))
        w.tired = self.r.random() < 0.1
        w.sprint_toggle = self.r.random() < 0.5
        w.finger(SHIFT, not w.held[SHIFT])

    def level(self):
        self.w.leave()
        self.w.lean = 0
        self.w.lean_coef = 1
        self.w.shines = self.w.lit                          # to the engine another lamp, switched as it was saved
        self.kept = None

    def lamp(self):
        """The headlamp: switched, changed for another, taken off, or flickering."""
        w, what = self.w, self.r.choice(("on", "on", "off", "another", "none", "flicker", "steady"))
        self.done[-1] += " " + what
        if what == "none":
            w.torch, w.lit = None, False
        elif what in ("flicker", "steady"):
            w.flicker = what == "flicker"
        else:
            if what == "another" or not w.torch:
                w.torch_id = self.r.randint(100, 60000)
                self.g.do("W.make_torch()")
            if w.lit != (what != "off"):                    # item_device.script asks first, too
                if what == "off":
                    self.put_out = w.now
                elif self.put_out == w.now:                 # off and on between two frames: the mod can't see that,
                    self.relit = w.now                      # and hides the game's light again within a second
                w.torch.enable_torch(None, what != "off")

    def slow(self):
        self.w.dt = self.r.choice((4, 7, 16, 16, 33, 120, 400))

    ACTIONS = [turn_head] * 6 + [straight] * 2 + [sights] * 4 + [option] * 4 + [walk, shot] + [finger] * 2 + [key] * 2 + [
        lamp, lamp, tracker, gun, state, state, camera, main_menu, setting, wall, sprint, shift, shift, level, slow]

    # ------------------------------------------------------------------ what must hold

    def look(self, mouse_yaw, mouse_pitch, aim_before):
        g, w, look = self.g, self.w, self.g.look
        s = g.lua.eval("head_look.state()")
        if "after an error" in g.log:
            self.fail([line for line in w.log.values() if "after an error" in line][0])
        if look.turns not in (0, 7):
            self.fail("some turns are missing", look.turns)
        if abs(w.sent or 0) > 75.01 or abs(s.pitch) > 60.01 or abs(s.roll) > 2 * self.tilt + 0.01:     # straight may be a tilt to the other side
            self.fail("too far", w.sent, s.pitch, s.roll)
        if w.dt < 100 and self.times and max(self.times) < 0.1 and abs(look.tilt) > max(100, 2 * self.tilt + 30):
            self.fail("upside down", look.tilt)
        # the picture: the mouse moves it, and the head no faster than it may
        self.times = self.times[-1:] + [(w.now - self.last) / 1000]
        self.last = w.now
        off = wrapped(look.view_yaw - aim_before[0] - mouse_yaw), look.view_pitch - aim_before[1] - mouse_pitch
        self.settle = max(0, self.settle - 1)
        if self.kept and not self.settle and w.dt < 200 and self.times[0] < 0.2 and abs(w.pitch) < 60 and abs(look.view_pitch) < 60:
            # (not at three frames a second; there a frame can hold anything)
            # two frames may count at once: the engine takes the turns up a frame after they are asked for
            time = sum(min(0.1, t if t <= 0.25 else 0.02) for t in self.times)
            most = 600 * time + 150 * time + 1.5
            if abs(wrapped(off[0] - self.kept[0])) > most or abs(off[1] - self.kept[1]) > most:
                self.fail("the picture jumps", off[0] - self.kept[0], off[1] - self.kept[1], most)
        self.kept = wrapped(look.view_yaw - w.yaw), look.view_pitch - w.pitch
        # the gun, and the shots with it
        if look.turns and w.item and abs(w.pitch) < 75 and w.seen_fov == self.was_fov:
            across = abs(wrapped(look.gun_yaw - w.yaw))
            if across > 0.6 or abs(look.gun_pitch - w.pitch) > 0.6:
                self.fail("the gun left the aim", across, look.gun_pitch - w.pitch)
        self.was_fov = w.seen_fov
        beam = w.beam()
        unseen = w.lit and beam.own == beam.mine == 1 and w.now - self.relit <= 1000 + w.dt
        if beam.own + beam.mine != (1 if w.lit else 0) and not unseen:
            self.fail("the headlamp's beams", w.lit, beam.own, beam.mine)
        if not -0.001 <= w.lean_coef <= 1:
            self.fail("the lean's number", w.lean_coef)
        if not (25 <= w.fov <= 80 * 1.07 + 0.01 and 0.08 <= w.mouse_sens <= 0.26 * 1.07):
            self.fail("the zoom's numbers", w.fov, w.mouse_sens)

    was_fov, paused, times, settle = None, False, [], 0
    put_out = relit = -10000

    def pass_time(self, ms):
        w, r = self.w, self.r
        speed = r.choice((0, 0, r.uniform(-300, 300))), r.choice((0, 0, r.uniform(-90, 90)))
        end = w.now + ms
        while w.now < end:
            dt = w.dt / 1000
            aim = w.yaw, w.pitch
            yaw, pitch = speed[0] * dt, max(-85, min(85, aim[1] + speed[1] * dt)) - aim[1]
            w.yaw, w.pitch = aim[0] + yaw, aim[1] + pitch
            w.frame()
            self.look(yaw, pitch, aim)

    def rest(self):
        """Whatever has happened: with the head straight, all is as if the mod weren't there."""
        self.done.append("rest")
        w = self.w
        w.dt = 16
        self.g.head()
        self.g.option(demo=False)
        for dik in LEAN_KEYS + MOVE_KEYS + (SHIFT,):
            if w.held[dik]:
                w.finger(dik, False)
        self.pass_time(500)
        w.press(CENTER)
        self.pass_time(4000)
        look = self.g.look
        if look.turns or abs(wrapped(look.view_yaw - w.yaw)) > 0.01 or abs(look.view_pitch - w.pitch) > 0.01:
            self.fail("the view isn't given back", look.turns, look.view_yaw - w.yaw, look.view_pitch - w.pitch)
        if w.aimpos != self.own or w.aimpos_zoom != self.muzzle:
            self.fail("the setting isn't given back", w.aimpos, self.own, w.aimpos_zoom)
        if w.lean_coef != 1:
            self.fail("the lean isn't given back", w.lean_coef)
        if abs(w.fov - 75) > 1e-3 or abs(w.mouse_sens - 0.25) > 1e-5 or abs(w.hud_fov - 0.45) > 1e-5 or w.hud_fov_aim_factor != 0 or w.walk_accel != 17 or w.stepped != 0:
            self.fail("the zoom or the steps aren't given back", w.fov, w.mouse_sens, w.walk_accel, w.stepped)
        # and what comes next begins with the mod at work
        if self.paused:
            w.press(PAUSE)
            self.paused = False
        self.g.connect().option(on=True)

    def play(self, steps):
        self.w.ini["wpn_near.hud_fov"] = 0.7
        for i in range(steps):
            action = self.r.choice(self.ACTIONS)
            self.done.append(action.__name__)
            action(self)
            self.pass_time(self.r.choice((0, 30, 200, 200, 800, 2500)))
            if i % 20 == 19:
                self.rest()


def games(first, count):
    def test_random_play():
        for seed in range(first, first + count):
            Player(seed).play(STEPS)
    return test_random_play


def problem(seed):
    try:
        Player(seed).play(STEPS)
    except Exception as e:
        return str(e)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1].isdigit():
        count, first = int(sys.argv[1]), int(sys.argv[2])
        with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
            problems = [p for p in pool.map(problem, range(first, first + count), chunksize=10) if p]
        for p in problems[:20]:
            print(p)
        print("%d games, %d with a problem" % (count, len(problems)))
        sys.exit(1 if problems else 0)
    run([games(1, GAMES)], MUTANTS)
