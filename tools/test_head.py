"""The head on screen (head_look_head.script), and a lean by the head in the picture of Hall Effect Keys."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_pictures  # noqa: E402
from pretend_game import COMPAT, CORE, HEAD, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "turns the wrong way": (HEAD, "return x * cy + z * sy, y, z * cy - x * sy", "return x * cy - z * sy, y, z * cy + x * sy"),
    "a speck on the nose": (HEAD, "(l / unit - 0.15) / 0.2", "1"),
    "nods the wrong way": (HEAD, "y, z = y * cp + z * sp, z * cp - y * sp", "y, z = y * cp - z * sp, z * cp + y * sp"),
    "tilts the wrong way": (HEAD, "x, y = x * cr + y * sr, y * cr - x * sr", "x, y = x * cr - y * sr, y * cr + x * sr"),
    "the back of the head in front": (HEAD, "return a.depth < b.depth", "return a.depth > b.depth"),
    "the inside of the head": (HEAD, "(c.x - a.x) > 0 then", "(c.x - a.x) < 0 then"),
    "half of each triangle": (HEAD, "w = l - f + LAP / 2", "w = LAP"),
    "seams between the triangles": (HEAD, "local LAP = 0.4", "local LAP = 0"),
    "too wide on a wide screen": (HEAD, "across = (height * 1024) / (width * 768)", "across = 1"),
    "stays in front of a menu": (HEAD, "        panel:Show(free)\n", ""),
    "stays when the game is left": (HEAD, '    RegisterScriptCallback("actor_on_net_destroy", hide)\n', ""),
    "stays after death": (HEAD, '    RegisterScriptCallback("actor_on_before_death", hide)\n', ""),
    "stays where it was": (CORE, "    head_look_head.hide()                                               -- it comes back where it now belongs\n", ""),
    "as bright without a tracker": (HEAD, "there and SKIN or LOST", "SKIN"),
    "an error in the picture stops the view": (CORE, "local ok, err = pcall(head_look_head.draw, ...)", "local ok, err = true, head_look_head.draw(...)"),
    "tries again and again": (CORE, "    no_head = true\n", ""),
    "the option does nothing": (CORE, "if s.head and s.on then", "if s.on then"),
    "Q for a lean to the right": (COMPAT, "max(0, -lean) * full, max(0, lean) * full", "max(0, lean) * full, max(0, -lean) * full"),
    "past the mark": (COMPAT, "local full = type(s) == \"table\" and tonumber(s.full) or 1", "local full = 1"),
    "the other keys are lost": (COMPAT, "return mine[part]", "return 0"),
}


def seen(g):
    """What is on screen: the pictures and the letters by name."""
    items = list(g.w.drawn().values())
    return [i for i in items if i["texture"]], {i["text"]: (i["x"], i["y"]) for i in items if i["text"]}


def corners(item):
    return [tuple(c.values()) for c in item["corners"].values()]


def disc(g):
    p = corners(next(i for i in seen(g)[0] if i["texture"] == "disc"))
    return min(x for x, _ in p), min(y for _, y in p), max(x for x, _ in p), max(y for _, y in p)


def covers(item, x, y):
    (x0, y0), (x1, y1), _, (x3, y3) = corners(item)
    ax, ay, bx, by, u, v = x1 - x0, y1 - y0, x3 - x0, y3 - y0, x - x0, y - y0
    det = ax * by - ay * bx
    if abs(det) < 1e-9:
        return 0
    s, t = (u * by - v * bx) / det, (v * ax - u * ay) / det
    return max(0, min(1, make_pictures.SHAPES[item["texture"]](4 + 56 * s, 4 + 56 * t))) if 0 <= s < 1 and 0 <= t < 1 else 0


def like_a_mirror():
    """The arrows go where the head goes: Y comes out of the face, Z out of the crown."""
    for size in ((2560, 1440), (1024, 768), (3440, 1440)):
        def at(**head):
            g = Game(options={"lean": False}, setup="W.width, W.height = %d, %d" % size).head(**head).run(2500)
            x0, y0, x1, y1 = disc(g)
            near("round on any screen", (x1 - x0) / (y1 - y0), 1, 0.001)
            letters = seen(g)[1]
            return {k: ((x - (x0 + x1) / 2) / (y1 - y0), ((y0 + y1) / 2 - y) / (y1 - y0)) for k, (x, y) in letters.items()}
        rest = at()
        check("at rest", abs(rest["Z"][0]) < 0.01 and rest["Z"][1] > 0.3 and rest["X"][0] > 0.3 and "Y" not in rest, rest)
        for way in (1, -1):
            check("turned", at(yaw=30 * way)["Y"][0] * way > 0.2, way)
            check("nodding", at(pitch=30 * way)["Y"][1] * way > 0.1, way)
            z, x = at(roll=30 * way)["Z"], at(roll=30 * way)["X"]
            near("tilted by as much as the head", math.degrees(math.atan2(z[0], z[1])), 30 * way, 1.5)
            near("all of it", math.degrees(math.atan2(-x[1], x[0])), 30 * way, 1.5)
    g = Game(options={"lean": False, "invert_yaw": True}).head(yaw=30).run(2500)
    check("swapped as the view is", seen(g)[1]["Y"][0] < (disc(g)[0] + disc(g)[2]) / 2)


def whole():
    """No gap in the face, no side of it from within, and the nose in front of the cheek."""
    for head in ((0, 0, 0), (35, 0, 0), (-30, 20, 15), (10, -25, -30)):
        g = Game(options={"lean": False}).head(*head).run(2500)
        x0, y0, x1, y1 = disc(g)
        cx, cy, unit = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 190 * 50
        parts = [i for i in seen(g)[0] if i["texture"] in ("left", "right")]
        for i in range(-20, 21):
            for j in range(-20, 21):
                x, y = cx + i / 20 * 0.45 * unit + 0.13, cy + j / 20 * 0.45 * unit + 0.17
                left = 1
                for p in parts:
                    left *= 1 - covers(p, x, y)
                check("a hole in the head", left < 0.1, head, i, j, left)
    # at rest the arrow out of the face is not seen, turned it is
    def nose(yaw):
        g = Game(options={"lean": False}).head(yaw).run(2500)
        return sum(i["texture"] == "white" and list(i["color"].values())[0] > 100 for i in seen(g)[0])
    check("four arrows at rest, and six when turned", (nose(0), nose(30)) == (4, 6), nose(0), nose(30))
    # looking down, the chin hides the neck, which is darker
    g = Game(options={"lean": False}).head(pitch=-25).run(2500)
    x0, y0, x1, y1 = disc(g)
    unit = (y1 - y0) / 190 * 50
    x, y = (x0 + x1) / 2 + 0.05 * unit, (y0 + y1) / 2 + 1.05 * unit
    there = [list(i["color"].values())[1] for i in seen(g)[0] if i["texture"] in ("left", "right") and covers(i, x, y) > 0.9]
    check("the chin is in front of the neck", len(there) > 1 and there[-1] > 110 > there[0], there)


def comes_and_goes():
    g = Game().run(500)
    count = len(g.w.windows)
    check("it is there", len(seen(g)[0]) > 100)
    for i in range(20):
        g.head(20 - 2 * i, i, i).run(200)
    check("nothing piles up", len(g.w.windows) == count, len(g.w.windows), count)
    check("not in front of a menu", not seen(g.set(menu=True).run(100))[0])
    check("back again", len(seen(g.set(menu=False).run(100))[0]) > 100)

    def light(g):
        return max(list(i["color"].values())[1] for i in seen(g)[0] if i["texture"] == "left")
    bright = light(g)
    check("gray without a tracker", light(g.stop().run(4000)) < 0.7 * bright)
    check("gone with the option", not seen(g.option(head=False).run(100))[0])
    g = Game(options={"head_x": 0, "head_y": 0}).run(200)
    near("in the corner", disc(g)[0], 0, 0.5)
    near("the upper one", disc(g)[1], 0, 0.5)
    g.option(head_x=100, head_y=100, head_size=200).run(200)
    x0, y0, x1, y1 = disc(g)
    near("in the other one", x1, 2560, 0.5)
    near("the lower one", y1, 1440, 0.5)
    near("and twice as large", y1 - y0, 2 * 190 * 1440 / 768, 1)
    g.w.die()
    check("gone on death", not list(g.w.panels.keys()))
    g = Game().run(200)
    g.w.send("actor_on_net_destroy")
    check("gone before another game is loaded: it would crash", not list(g.w.panels.keys()))


def an_error_stays_there():
    g = Game(setup="CUIStatic = nil").head(20).run(1500)
    near("the view goes on", g.look.view_yaw, turned(20))
    check("said once", g.log.count("the head isn't shown after an error") == 1, g.log)


HALL = """
    hall = {}
    hall_keys_display = { draw = function(depths, down, frame, goes, s, found, values)
        hall.left, hall.right, hall.forward, hall.line = depths.lean_left, depths.lean_right, depths.forward, values
    end }
    RegisterScriptCallback("actor_on_update", function()
        hall_keys_display.draw({ lean_left = 0, lean_right = 0, forward = 0.4 }, {}, 1, 2.5, { full = 0.85 }, true, "text")
    end)
"""


def leans_on_the_keys():
    """Hall Effect Keys shows how far the head leans, as if Q or E were down that far."""
    g = Game(setup=HALL).run(500)
    hall = g.lua.globals().hall
    check("upright: as that mod has it", (hall.left, hall.right, hall.forward, hall.line) == (0, 0, 0.4, "text"), hall.left, hall.right, hall.forward, hall.line)
    share = (20 - 9.6) / (28 - 9.6)
    for way, on, off in ((1, "right", "left"), (-1, "left", "right")):
        g.head(roll=20 * way).run(1500)
        near("half way", hall[on], share * 0.85, 0.02)
        check("only that key", hall[off] == 0 and hall.forward == 0.4 and hall.line == "text", hall[off], hall.forward)
        g.head(roll=35 * way).run(1500)
        near("a full lean is at the mark", hall[on], 0.85, 0.001)
    g.head().run(1500)
    check("and back", hall.left == 0 and hall.right == 0)


run([like_a_mirror, whole, comes_and_goes, an_error_stays_there, leans_on_the_keys], MUTANTS)
