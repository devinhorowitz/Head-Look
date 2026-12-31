"""The headlamp shines where the player looks: this mod's light instead of the game's, never both and never none."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import CORE, COMPAT, LAMP, Game, check, near, run  # noqa: E402

MUTANTS = {
    "the lamp stays with the gun": (CORE, "s.lamp and there", "false"),
    "without a tracker too": (CORE, "s.lamp and there", "s.lamp"),
    "the option does nothing": (CORE, "s.lamp and there", "there"),
    "two beams": (LAMP, "    torch:update_torch()\n", ""),
    "the game's beam comes back": (LAMP, "    torch:set_color_animator(own, false, 0, 0, 0)\n", ""),
    "hidden from an unknown state": (LAMP, "    torch:enable_torch(true)                                            -- it", "    -- it"),
    "never looked at again": (LAMP, "now - hidden_at > AGAIN", "false"),
    "the flicker is lost": (COMPAT, 'return find("level_environment", "get_light_flicker") and level_environment.get_light_flicker() or false', "return false"),
    "a lamp that is off shines": (LAMP, "torch and torch:torch_enabled()", "torch"),
    "in third person too": (LAMP, "level.get_active_cam() == 0", "true"),
    "the other lamp's light": (LAMP, "id ~= hidden", "false"),
    "everybody's lamp, not the player's": (LAMP, 'section .. "_actor"', 'section .. "_nobody"'),
    "degrees for radians": (LAMP, "math.rad(number(", "(number("),
    "stays after death": (CORE, "head_look_lamp.let_go(db.actor) head_look_zoom.give_back()", "head_look_zoom.give_back()"),
    "stays on the last level": (CORE, "    head_look_lamp.let_go()\n", ""),
    "an error in the lamp stops the view": (CORE, "local ok, err = pcall(head_look_lamp.follow, ...)", "local ok, err = true, head_look_lamp.follow(...)"),
}
# GAMMA's own numbers (G2X Tactical Light), and what another lamp might have
INI = {"device_torch.light_section": "torch_definition", "other_torch.light_section": "other"}
for name, more in (("torch_definition", dict(range_r2=27.5, spot_angle=77)), ("torch_definition_actor", dict(range_r2=55, spot_angle=110)),
                   ("other", dict(range_r2=12, spot_angle=40))):
    for k, v in dict(dict(type=2, color_r2="0.79,0.79,0.79,0.9", color_animator="empty", spot_texture="internal\\internal_light_torch_r2",
                          volumetric=False, omni_type=1, omni_range_r2=0.75, omni_color_r2="0.5, 0.45, 0.45, 0.1"), **more).items():
        INI["%s.%s" % (name, k)] = v


def game(on=True, tracker=True, **options):
    g = Game(options=options, tracker=tracker, setup="W.make_torch()")
    for k, v in INI.items():
        g.w.ini[k] = v
    if on:
        switch(g, True)
    return g.run(300)


def switch(g, on):
    g.do("W.torch:enable_torch(%s)" % str(on).lower())
    return g


def one(g, what, mine=True):
    b = g.w.beam()
    check(what + ": one beam, %s" % ("ours" if mine else "the game's"), (b.own, b.mine) == ((0, 1) if mine else (1, 0)), b.own, b.mine)
    check("and the game knows the lamp is on", g.w.lit)
    return b


def shines_where_you_look():
    g = game().head(25, 8).run(1500)
    b = one(g, "head turned")
    check("the view is turned", g.look.view_yaw > 30)
    near("the beam goes there", b.yaw, g.look.view_yaw, 0.05)
    near("and up", b.pitch, g.look.view_pitch, 0.05)
    near("the gun doesn't", g.look.gun_yaw, 0, 0.05)
    g.head(0).run(3000)
    near("straight ahead", one(g, "head straight").yaw, 0, 0.05)
    g.set(yaw=70).run(100)
    near("the mouse turns it as well", g.w.beam().yaw, 70, 0.05)


def the_same_light():
    g = game().head(20).run(500)
    spot, omni = [x for x in g.w.lights.values() if x.type == 2][0], [x for x in g.w.lights.values() if x.type == 1][0]
    near("the player's range", spot.range, 55, 0)
    near("and cone", spot.cone, 1.9199, 0.001)
    check("shadows, for the beam only", spot.shadow and not omni.shadow)
    check("the picture", spot.texture == "internal\\internal_light_torch_r2", spot.texture)
    near("the color", spot.color.r, 0.79, 1e-6)
    near("the glow around the player", omni.range, 0.75, 0)
    near("in its color", omni.color.g, 0.45, 1e-6)
    check("nothing wrong", "!" not in g.log, g.log)
    g.do("W.torch_id = 78 W.make_torch('other_torch') W.torch:enable_torch(true)").run(200)
    one(g, "another lamp")
    near("has its own light", [x for x in g.w.lights.values() if x.type == 2 and x.enabled][0].range, 12, 0)


def off_and_on():
    g = game(on=False).head(20).run(500)
    b = g.w.beam()
    check("off: dark", (b.own, b.mine) == (0, 0), b.own, b.mine)
    switch(g, True).run(50)
    one(g, "on")
    switch(g, False).run(50)
    check("off again", g.w.beam().mine == 0 and not g.w.lit)
    switch(g, True).run(50)
    one(g, "and on")
    g.w.shines = True                                       # another mod's doing
    g.run(1500)
    one(g, "put right soon")
    g.w.torch = None
    g.run(50)
    check("taken off: dark", g.w.beam().mine == 0)


def when_it_is_the_games():
    one(game(tracker=False), "no tracker", False)
    one(game(lamp=False).head(20).run(500), "not wanted", False)
    one(game(on=True).option(on=False).run(500), "Head Look off", False)
    g = game().head(20).run(500)
    one(g, "at first")
    g.stop().run(3000)
    one(g, "the tracker stops", False)
    g.connect().run(500)
    one(g, "and is back")
    g.set(cam=1).run(100)
    one(g, "third person", False)
    g.set(cam=0).run(100)
    one(g, "first person")
    g.set(flicker=True).run(50)
    g.do("W.torch:set_color_animator('light_flicker', true, 40, 0.5, 0)").run(2000)
    one(g, "electricity in the air", False)
    check("its flicker goes on", g.w.anim[1] == "light_flicker" and g.w.anim[2])
    g.set(flicker=False).run(100)
    one(g, "over")
    g.w.die()
    one(g, "dead", False)
    g = game().head(20).run(500)
    g.w.leave()
    check("another level: dark until then", g.w.beam().mine == 0)


def two_lights():
    """A flashlight in the hand, and by the same way a light on the gun, hang on the gun as it is drawn. Nothing here touches them."""
    g = game()
    g.do("""
        local mine = function() error("the light in the hand was touched") end
        local hand = setmetatable({ section = function() return "device_flashlight" end, id = function() return 5 end },
            { __index = function(_, k) if k:find("torch") or k:find("animator") then return mine end end })
        db.actor.active_detector = function() return hand end
    """)
    g.option(arms=False).head(25).run(1500)
    head, gun = one(g, "a light in the hand too").yaw, g.look.gun_yaw
    check("the head's light goes with the head", head > 30, head)
    near("the hand's stays with the aim", gun, 0, 0.05)
    g.set(yaw=-40).run(100)
    near("the mouse moves the hand's", g.look.gun_yaw, -40, 0.05)
    near("and the angle between them stays", g.w.beam().yaw - g.look.gun_yaw, head - gun, 0.1)
    check("without an error", "!" not in g.log, g.log)


def goes_wrong():
    g = game(on=False).head(20).run(500)
    g.do("script_light = function() error('no lights here') end")
    switch(g, True).run(800)
    one(g, "an engine without such lights", False)
    check("said once", g.log.count("no lights here") == 1, g.log)
    check("the view still turns", g.look.view_yaw > 30, g.look.view_yaw)
    g = Game(setup="W.make_torch() W.torch.update_torch = nil W.torch:enable_torch(true)").head(20).run(800)
    one(g, "an older engine", False)
    check("without a word", "!" not in g.log, g.log)


run([shines_where_you_look, the_same_light, off_and_on, when_it_is_the_games, two_lights, goes_wrong], MUTANTS)
