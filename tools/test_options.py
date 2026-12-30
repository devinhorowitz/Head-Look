"""The options page and the texts: complete in both languages, and safe at any setting."""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CORE, DISPLAY, OPTIONS, SCRIPTS, TEXTS, Game, check, near, run, source, strings, turned  # noqa: E402

MUTANTS = {
    "a default outside its slider": (OPTIONS, 'slider("smooth", 0, 100)', 'slider("smooth", 50, 100)'),
    "an option without a row": (OPTIONS, '        check("shots"),\n', ""),
    "two rows for one option": (OPTIONS, '        check("demo"),\n', '        check("demo"),\n        check("on"),\n'),
    "a feel that isn't on the list": (OPTIONS, '{ "glance", "head_look_glance" }', '{ "glances", "head_look_glance" }'),
    "a feel without a value": (CORE, "roll_strength = 25, yaw_most = 40, ", "yaw_most = 40, "),
    "no English text": (TEXTS["eng"], 'id="ui_mcm_head_look_smooth"', 'id="ui_mcm_head_look_smoth"'),
    "no Russian text": (TEXTS["rus"], 'id="ui_mcm_lst_head_look_own"', 'id="ui_mcm_lst_head_look_ow"'),
    "an empty text": (TEXTS["rus"], "<text>Своё</text>", "<text></text>"),
    "needs MCM": (CORE, "if ui_mcm and ui_mcm.get then v", "do v"),
    "new options need a restart": (CORE, 'RegisterScriptCallback("on_option_change", guarded(on_options, true))', ""),
    "the sliders count for every feel": (CORE, "    for id, v in pairs(FEELS[n.feels] or {}) do n[id] = v end\n", ""),
    "off is on": (CORE, 'local why = not s.on and "off" or not there and "no pose" or why_not(actor)', 'local why = why_not(actor)'),
    "on screen all the time": (CORE, "if s.show then head", "if true then head"),
    "a line break in the readout": (DISPLAY, 'head .. " | " .. turn, 0.3', 'head .. "\\\\n" .. turn, 0.3'),
    "in the log every frame": (DISPLAY, "if second then", "if true then"),
}


def page():
    g = Game()
    p = g.lua.globals().head_look_mcm.on_mcm_load()
    return g, p, [dict(r.items()) for r in p.gr.values()]


def rows_and_defaults():
    g, p, rows = page()
    core = g.lua.globals().head_look
    defaults = dict(core.DEFAULTS.items())
    rows = [r for r in rows if "def" in r]
    check("the page is the mod's", p.id == "head_look")
    check("one row for each option", sorted(r["id"] for r in rows) == sorted(defaults), sorted(r["id"] for r in rows))
    for r in rows:
        check(r["id"] + ": the script's default", r["def"] == defaults[r["id"]])
        if r["type"] == "track":
            check(r["id"] + ": inside the slider", r["min"] <= r["def"] <= r["max"] and r["step"] == 1, r["min"], r["def"], r["max"])
    listed = {e[1] for r in rows if r["id"] == "feel" for e in r["content"].values()}
    check("every feel is on the list", listed == {"auto", "own", *core.FEELS.keys()}, listed)
    ranges = {r["id"]: (r["min"], r["max"]) for r in rows if r["type"] == "track"}
    for name, feel in core.FEELS.items():
        check(name + " says everything", set(feel.keys()) == set(ranges) - {"aim_strength", "arms_down", "arms_left", "lean_start", "lean_full", "head_size", "head_x", "head_y"}, set(feel.keys()) ^ set(ranges))
        for k, v in feel.items():
            check("%s: %s is one the slider has" % (name, k), ranges[k][0] <= v <= ranges[k][1], v)


def texts():
    """Every text a page or a script asks for is there in both languages, and nothing is left over."""
    _, p, rows = page()
    need, may = {p.text}, set()
    for r in rows:
        if r.get("text"):
            need.add(r["text"])
        if r.get("hint"):
            need.add("ui_mcm_" + r["hint"])
            may.add("ui_mcm_" + r["hint"] + "_desc")
        if r.get("content"):
            need |= {"ui_mcm_lst_" + e[2] for e in r["content"].values()}
    need |= set(re.findall(r'"(st_head_look_\w+)"', "".join(source(f) for f in SCRIPTS.values())))
    for lang in TEXTS:
        have = strings(lang)
        check(lang + ": all there", need <= set(have), sorted(need - set(have)))
        check(lang + ": nothing left over", set(have) <= need | may, sorted(set(have) - need - may))
        check(lang + ": none is empty", all((t or "").strip() for t in have.values()), [i for i, t in have.items() if not (t or "").strip()])
    eng, rus = strings("eng"), strings("rus")
    check("the same texts in both", set(eng) == set(rus), sorted(set(eng) ^ set(rus)))
    check("the Russian file is Russian", sum(bool(re.search("[а-я]", t)) for t in rus.values()) >= len(rus) - 2)


def without_mcm():
    g = Game(setup="ui_mcm = nil").head(20).run(1500)
    near("the script's own defaults", g.look.view_yaw, turned(20))
    check("no error", "!" not in g.log, g.log)


def takes_them_at_once():
    g = Game().head(20).run(1500)
    g.option(feel="own", yaw_strength=100).run(1000)
    near("the sliders", g.look.view_yaw, turned(20, 0, 1))
    g.option(feel="follow").run(1000)
    near("only with the own feel", g.look.view_yaw, turned(20))
    g.option(on=False).run(2500)
    check("off", g.look.view_yaw == 0 and g.look.turns == 0, g.look.view_yaw)


def on_screen():
    g = Game().head(20).run(3000)
    check("nothing unless asked for", len(g.w.says) == 0 and "changes a second" not in g.log)
    g = Game(options={"show": True}).head(20, -10).run(3000)
    want = r"Head Look: OpenTrack, \d+ changes a second, head R20 D10 0 \| view R46 D14 0, aim 0, gun x2\.27, shots at the gun \(borrowed\)"
    check("the values", re.fullmatch(want, g.w.says[len(g.w.says)]), g.w.says[len(g.w.says)])
    check("once a second in the log", 3 <= g.log.count("changes a second") <= 4, g.log.count("changes a second"))
    g = Game(options={"show": True}, tracker=False).run(1000)
    check("why nothing moves", g.w.says[len(g.w.says)] == "Head Look: no tracker | no pose", g.w.says[len(g.w.says)])
    g = Game(options={"show": True}).set(menu=True).run(1000)
    check("or what holds it", g.w.says[len(g.w.says)].endswith(" | menu"), g.w.says[len(g.w.says)])


def any_setting():
    """Random settings and a restless head: never an error, a crash or a gun off its aim."""
    random.seed(11)
    _, _, rows = page()
    for _ in range(60):
        o = {}
        for r in rows:
            if r.get("type") == "track":
                o[r["id"]] = random.choice((r["min"], r["max"], random.randint(r["min"], r["max"])))
            elif r.get("type") == "check":
                o[r["id"]] = random.random() < 0.5
        g = Game(options={**o, "on": True, "feel": "own"})
        for _ in range(6):
            g.head(random.uniform(-90, 90), random.uniform(-60, 60), random.uniform(-40, 40))
            g.set(pitch=random.uniform(-70, 70), zoom=random.random() < 0.3, menu=random.random() < 0.2).run(random.randint(16, 700))
        check("no error", "!" not in g.log, g.log, o)
        g.run(200)
        side, up = (g.look.gun_yaw - g.w.yaw + 180) % 360 - 180, g.look.gun_pitch - g.w.pitch      # raised sights turn the player
        check("the gun is at the aim", abs(side) < 0.2 and abs(up) < 0.2, side, up, o)


run([rows_and_defaults, texts, without_mcm, takes_them_at_once, on_screen, any_setting], MUTANTS)
