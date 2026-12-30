"""The pretend game (pretend_game.lua) for the tests, and the checks they share.

    g = Game()                          the mod in the game, with a tracker that says "straight ahead"
    g.head(20).run(1000)                the head turns 20 degrees to the right; a second passes
    g.look.view_yaw, .gun_yaw, .shot_yaw, .tilt

A test file ends with run(TESTS, MUTANTS). With the name of a mutant as its argument it runs against
a broken copy of the scripts, and must fail: tools/mutants.py does that for all of them.
"""
import ctypes
import math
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
NAMES = ("head_look", "head_look_camera", "head_look_compat", "head_look_demo", "head_look_display", "head_look_freetrack",
         "head_look_head", "head_look_lamp", "head_look_lean", "head_look_math", "head_look_mcm")
SCRIPTS = {name: "scripts/%s.script" % name for name in NAMES}
CORE, CAMERA, COMPAT, DEMO, DISPLAY, READER, HEAD, LAMP, LEAN, MATH, OPTIONS = (SCRIPTS[n] for n in NAMES)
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
    """The mod's camera turns, read from its files the way the engine does: file -> pitch, heading, bank."""
    out = {}
    for name in make_turns.TURNS:
        v = make_turns.read(open(make_turns.path(name), "rb").read())
        assert v[:3] == [0, 0, 0], "a turn that also moves the camera"
        out["head_look\\%s.anm" % name] = (v[make_turns.PITCH], v[make_turns.HEADING], v[make_turns.BANK])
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
        self.count, self.pose, self.sends = 0, dict(yaw=0, pitch=0, roll=0), tracker
        w.tracker = self._send
        if tracker:
            self.connect()
        if setup:
            self.lua.execute(setup)
        for name, file in SCRIPTS.items():
            w.load(name, source(file))
        w.begin(self.lua.table_from(sorted(NAMES)))
        self.run(600)

    def _send(self, now):
        if self.sends:                                      # OpenTrack: about 250 a second
            self.count += 4
            ctypes.memmove(self.memory, fake_tracker.heap(self.count, **self.pose), fake_tracker.SIZE)

    def connect(self):
        """OpenTrack starts."""
        self.w.memory = ctypes.addressof(self.memory)
        self.sends = True
        return self

    def stop(self):
        """OpenTrack stops. The memory stays: the game still has it open."""
        self.sends = False
        return self

    def head(self, yaw=0, pitch=0, roll=0):
        self.pose = dict(yaw=yaw, pitch=pitch, roll=roll)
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
