"""The pretend game (pretend_game.lua) for the tests, and the checks they share.

    g = Game()                          the mod in the game, with a tracker that says "straight ahead"
    g.head(20).run(1000)                the head turns 20 degrees to the right; a second passes
    g.look.view_yaw, .gun_yaw, .shot_yaw, .tilt

A test file ends with run(TESTS, MUTANTS). With the name of a mutant as its argument it runs against
a broken copy of the scripts, and must fail: tools/mutants.py does that for all of them.
"""
import ctypes
import math
import struct
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fake_tracker  # noqa: E402
import make_turns  # noqa: E402
from lua_jit import L  # noqa: E402

ROOT = os.path.dirname(HERE)
GAMEDATA = os.path.join(ROOT, "gamedata")
NAMES = ("head_look", "head_look_body", "head_look_camera", "head_look_compat", "head_look_demo", "head_look_display", "head_look_edge", "head_look_freetrack",
         "head_look_head", "head_look_lamp", "head_look_lean", "head_look_math", "head_look_mcm", "head_look_rise", "head_look_step", "head_look_zoom")
SCRIPTS = {name: "scripts/%s.script" % name for name in NAMES}
CORE, BODY, CAMERA, COMPAT, DEMO, DISPLAY, EDGE, READER, HEAD, LAMP, LEAN, MATH, OPTIONS, RISE, STEP, ZOOM = (SCRIPTS[n] for n in NAMES)
TEXTS = {lang: "configs/text/%s/st_head_look.xml" % lang for lang in ("eng", "rus")}

mutant = None                   # (file, text, replacement) while a broken copy is tested


def original(file):
    return open(os.path.join(GAMEDATA, file), "rb").read().decode("cp1251")


def source(file):
    """One of the mod's files, by its path under gamedata. This is where a broken copy gets its fault."""
    text = original(file)
    return text.replace(mutant[1], mutant[2]) if mutant and file == mutant[0] else text


def strings(lang="eng"):
    return {s.get("id"): s.findtext("text") for s in ET.fromstring(source(TEXTS[lang]).split("?>", 1)[1]).iter("string")}


def turns():
    """The mod's camera turns, read from its files the way the engine does: file -> pitch, heading, bank, and the way it moves the camera."""
    out = {}
    for name in make_turns.TURNS:
        v = make_turns.read(open(make_turns.path(name), "rb").read())
        out["head_look\\%s.anm" % name] = (v[make_turns.PITCH], v[make_turns.HEADING], v[make_turns.BANK], *v[:3])
    return out


class Game:
    def __init__(self, options=None, setup=None, tracker=True, files=True):
        self.lua = L.LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(open(os.path.join(HERE, "pretend_game.lua"), encoding="utf-8").read())
        w = self.w = self.lua.globals().W
        w.strings = self.lua.table_from(strings())
        w.files = self.lua.table_from({f: self.lua.table_from(v) for f, v in turns().items()} if files else {})
        w.options = self.lua.table_from({"head_look/" + k: v for k, v in (options or {}).items()})
        w.pictures = self.lua.table_from({"ui\\head_look\\" + f[:-4]: True for f in os.listdir(os.path.join(GAMEDATA, "textures", "ui", "head_look"))})
        self.memory = ctypes.create_string_buffer(fake_tracker.SIZE)
        self.count, self.sends = 0, tracker
        self.head()
        w.tracker = self._send
        if tracker:
            self.connect()
        if setup:
            self.lua.execute(setup)
        for name, file in SCRIPTS.items():
            w.load(name, source(file))
        w.begin(self.lua.table_from(sorted(NAMES)))
        self.run(1700)                                      # by then the mod knows how the player sits

    def _send(self, now_ms):
        if self.sends:                                      # OpenTrack: about 250 a second
            self.count += 4
            if not self.lost:
                self.noise = -self.noise                    # a tracker's values are never the same twice
            now, zero = dict(self.pose, x=self.pose.get("x", 0) + self.noise), dict(yaw=9, pitch=-5, roll=2, x=40, y=40, z=40)
            gone, self.sent = now_ms - self.sent, now_ms
            self.drift = max(0, min(1, self.drift + (gone if self.blind else -gone) / self.glides))         # OpenTrack smooths: 0.15 s there, and back
            for k in zero:
                now[k] = now.get(k, 0) + (zero[k] - now.get(k, 0)) * self.drift
            self.creep = self.creep + (0.5 - self.creep) * min(1, gone / 700) if self.lost else 0
            data = fake_tracker.heap(self.count, **now, blind=True) if self.blind else self.half(now)
            ctypes.memmove(self.memory, data, fake_tracker.SIZE)

    def connect(self):
        """OpenTrack starts."""
        self.w.memory = ctypes.addressof(self.memory)
        self.sends = True
        return self

    def stop(self):
        """OpenTrack stops. The memory stays: the game still has it open."""
        self.sends = False
        return self

    def half(self, now):
        """The face is seen: the tracker's own values are right at once, OpenTrack's a little later."""
        v = list(struct.unpack(fake_tracker.LAYOUT, fake_tracker.heap(self.count, **now)))
        if self.lost:                                       # the tracker's own values stand still, but OpenTrack's go on to them for seconds (recorded 2026-12-31)
            v[3] -= math.radians(self.creep)
        if self.drift > 0:
            v[9:15] = struct.unpack(fake_tracker.LAYOUT, fake_tracker.heap(0, **{**self.pose, "x": self.pose.get("x", 0) + self.noise}))[9:15]
        return struct.pack(fake_tracker.LAYOUT, *v)

    glides = 150                                            # ms; farther turns took it 240 (2026-12-31)
    blind, drift, sent = False, 0, 0                                 # blind: no face either, and the tracker says zero for everything, as an Eye Tracker 5 does
    creep = 0                                               # degrees
    noise, lost = 1e-4, False                               # lost: the tracker doesn't see the face, and OpenTrack repeats itself

    def head(self, yaw=0, pitch=0, roll=0, side=0, near=0, up=0):
        """side, near, up: where the body is, in cm. The face is 14 cm above and 10 cm ahead of where the neck turns, and moves with it."""
        y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
        x = side + 10 * math.sin(y) * math.cos(p) + 14 * math.sin(r) * math.cos(p)
        z = near + 10 * (math.cos(y) * math.cos(p) - 1) - 14 * math.sin(p)
        h = up + 14 * (math.cos(r) * math.cos(p) - 1)
        self.pose = dict(yaw=yaw, pitch=pitch, roll=roll, x=x, y=h + 5, z=z - 60)        # the screen is 60 cm away
        return self

    def option(self, **changed):
        for k, v in changed.items():
            self.w.options["head_look/" + k] = v
        self.w.send("on_option_change")
        return self

    def set(self, **changed):
        for k, v in changed.items():
            self.w[k] = v
        return self

    def do(self, code):
        """Runs Lua in the game. W is the pretend game."""
        self.lua.execute(code)
        return self

    def run(self, ms):
        end = self.w.now + ms
        while self.w.now < end:
            self.w.frame()
        if self.w.fatal:
            raise Failed("the game would have crashed: " + self.w.fatal)
        return self

    def frames(self, since=0):
        """What happened, one dict a frame, from this frame on (len(g.w.trace) is the number of the next one)."""
        return [dict(self.w.trace[i].items()) for i in range(since + 1, len(self.w.trace) + 1)]

    look = property(lambda self: self.w.look())
    log = property(lambda self: "\n".join(self.w.log.values()))
    aimpos = property(lambda self: self.w.aimpos)


class Failed(Exception):
    pass


def check(what, ok, *seen):
    if not ok:
        raise Failed(what + (": " + ", ".join(map(str, seen)) if seen else ""))


def turned(yaw, pitch=0, strength=2.7, most=60, soft=6, axis=0):
    """How far the view should turn, worked out here once more: the feel Follow, unless told otherwise."""
    r = math.hypot(yaw, pitch) / soft
    a = (yaw, pitch)[axis] * strength * (1 - 0.55 * math.tanh(r) / r)
    knee = 0.7 * most
    return a if a <= knee else knee + (most - knee) * (1 - math.exp((knee - a) / (most - knee)))


def near(what, value, goal, by=0.3):
    check(what, abs(value - goal) <= by, "%.3f, not %.3f" % (value, goal))


def run(tests, mutants):
    global mutant
    if len(sys.argv) > 1:
        mutant = mutants[sys.argv[1]]
        if original(mutant[0]).count(mutant[1]) != 1:
            print("the text of mutant %s isn't in %s exactly once" % (sys.argv[1], mutant[0]))
            sys.exit(3)
    bad = 0
    for t in tests:
        try:
            t()
        except Exception as e:
            bad += 1
            print("FAIL %s: %s" % (t.__name__, e if isinstance(e, Failed) else "%s: %s" % (type(e).__name__, str(e).splitlines()[0])))
            if mutant:
                break                                           # caught
    print("%d tests, %d failed" % (len(tests), bad))
    sys.exit(1 if bad else 0)
