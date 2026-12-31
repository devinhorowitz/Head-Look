"""The head on screen (head_look_head.script), and a lean by the head in the picture of Hall Effect Keys."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_pictures  # noqa: E402
from pretend_game import COMPAT, CORE, HEAD, Game, check, near, run, turned  # noqa: E402

MUTANTS = {
    "turns the wrong way": (HEAD, "return x * cy + z * sy + at_x, y + at_y, z * cy - x * sy", "return x * cy - z * sy + at_x, y + at_y, z * cy + x * sy"),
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
    "glides the wrong way": (HEAD, "z * sy + at_x, y + at_y,", "z * sy - at_x, y + at_y,"),
    "goes away when you lean in": (HEAD, "z * cy - x * sy + at_z", "z * cy - x * sy - at_z"),
    "glides out of its place": (HEAD, "return most * x / sqrt(1 + x * x)", "return most * x"),
    "the light moves with it": (HEAD, "x, y, z = x - at_x, y - at_y, z - at_z ", ""),
    "sinks when it should rise": (HEAD, "y + at_y,", "y - at_y,"),
    "the arrow in front of the head": (HEAD, ">= 2 * at_z", ">= 0"),
    "A for a step to the right": (COMPAT, "max(0, -step) * full, max(0, step) * full", "max(0, step) * full, max(0, -step) * full"),
    "a lean stays on the keys": (COMPAT, "= depths, nil, nil, nil, nil", "= depths, with.lean_left, with.lean_right, with.left, with.right"),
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


def glides():
    """Shift to the right, and the head goes to the right of the screen; lean in, and it comes toward the player."""
    def at(**head):
        g = Game(options={"lean": False, "zoom": False}).head(**head).run(2500)
        x0, y0, x1, y1 = disc(g)
        letters, unit = seen(g)[1], (y1 - y0) / 190 * 50
        spots = [corners(i) for i in seen(g)[0] if i["texture"] == "disc"][1:]
        check("one spot on the floor", len(spots) == 1, len(spots))
        x, y = [sum(c[i] for c in spots[0]) / 4 for i in (0, 1)]
        parts = [c for i in seen(g)[0] if i["texture"] in ("left", "right") for c in corners(i)]
        inside = all(0 <= c[0] <= 2560 and 0 <= c[1] <= 1440 for c in parts)
        return {"z": (letters["Z"][0] - (x0 + x1) / 2) / unit, "high": ((y0 + y1) / 2 - letters["Z"][1]) / unit,
                "spot": ((x - (x0 + x1) / 2) / unit, (y - (y0 + y1) / 2) / unit), "inside": inside}
    rest = at()
    near("in the middle", rest["z"], 0, 0.01)
    for way in (1, -1):
        seen_at = [at(side=cm * way)["z"] * way for cm in (3, 8, 16, 60)]
        check("the further the further", all(b > a + 0.05 for a, b in zip([0] + seen_at, seen_at)), seen_at)
        check("but it stays in its place", seen_at[3] < 1.15 and seen_at[1] > 0.6, seen_at)
        near("the spot under it", at(side=8 * way)["spot"][0], at(side=8 * way)["z"], 0.05)
        near("a turn isn't a shift", at(yaw=30 * way)["spot"][0], 0, 0.01)
    into = [at(near=cm) for cm in (-15, 0, 5, 10, 18, 40)]
    check("larger, the nearer", all(b["high"] > a["high"] + 0.03 for a, b in zip(into, into[1:])), [i["high"] for i in into])
    check("and forward along the floor", all(b["spot"][1] > a["spot"][1] + 0.03 for a, b in zip(into, into[1:])), [i["spot"] for i in into])
    check("a third larger at most, nearly", 1.2 < into[4]["high"] / rest["high"] < 1.4, into[4]["high"] / rest["high"])

    high = [at(up=cm)["high"] for cm in (-30, -6, -2, 0, 2, 6, 30)]
    check("the higher the higher", all(b > a + 0.01 for a, b in zip(high, high[1:])), high)
    check("but not far", high[6] - high[0] < 0.75, high)
    near("the spot stays on the floor", at(up=8)["spot"][1], rest["spot"][1], 0.01)

    def drawn(cm):
        """How bright the head is, and how many arrows are behind it."""
        g = Game(options={"lean": False, "zoom": False}).head(30, near=cm).run(2500)
        items = [(i["texture"], tuple(i["color"].values())) for i in seen(g)[0]]
        skin = [n for n, (_, c) in enumerate(items) if c[3] - c[1] > 7]
        return sum(items[n][1][1] for n in skin) / len(skin), sum(t == "white" and c[0] > 100 for t, c in items[:skin[0]])
    near("the light stays where it is", drawn(18)[0], drawn(0)[0], 6)
    check("and the same arrows are behind it", drawn(18)[1] == drawn(0)[1] == drawn(-15)[1] > 0, drawn(18), drawn(0), drawn(-15))
    check("always on the screen", all(at(side=s, near=n, up=u)["inside"] for s in (-40, 40) for n in (-20, 40) for u in (-30, 30)))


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
        hall.a, hall.d = depths.left, depths.right
    end }
    RegisterScriptCallback("actor_on_update", function()
        hall_keys_display.draw({ lean_left = 0, lean_right = 0, forward = 0.4, left = 0.1, right = 0.2 }, {}, 1, 2.5, { full = 0.85 }, true, "text")
    end)
"""


def leans_on_the_keys():
    """Hall Effect Keys shows how far the head leans, as if Q or E were down that far."""
    g = Game(options={"lean_start": 12, "lean_full": 28}, setup=HALL).run(500)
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


def steps_on_the_keys():
    """And how far out the body has the player stand, as if A or D were down that far."""
    g = Game(options={"step": True}, setup=HALL).run(500)
    hall = g.lua.globals().hall
    check("still: as that mod has it", (hall.a, hall.d) == (0.1, 0.2), hall.a, hall.d)
    for way, on, off in ((1, "d", "a"), (-1, "a", "d")):
        seen_at = []
        for cm in (8, 12, 25):
            g.head(side=cm * way).run(1500)
            seen_at.append(hall[on])
            check("only that key", hall[off] == 0 and (hall.left, hall.right, hall.forward) == (0, 0, 0.4), hall[off], hall.left, hall.right)
        check("the farther the more", 0.1 < seen_at[0] < seen_at[1] < seen_at[2], seen_at)
        near("the longest step is at the mark", seen_at[2], 0.85, 0.001)
        g.run(3000)
        near("for as long as the player stands there", hall[on], 0.85, 0.001)
    g.head(roll=35, side=-25).run(1500)
    check("both at once", hall.a > 0.8 and hall.right > 0.8 and hall.d == 0 and hall.left == 0, hall.a, hall.right)
    g.head(roll=35).run(1500)
    check("the lean alone", (hall.a, hall.d) == (0.1, 0.2) and hall.right > 0.8, hall.a, hall.d)
    g.head().run(1500)
    check("and back", (hall.a, hall.d, hall.left, hall.right) == (0.1, 0.2, 0, 0))


run([like_a_mirror, glides, whole, comes_and_goes, an_error_stays_there, leans_on_the_keys, steps_on_the_keys], MUTANTS)
