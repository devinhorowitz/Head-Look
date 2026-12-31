-- A pretend game for the tests: the camera, the gun and the shots by the rules of the Modded Exes' own
-- source (xray-monolith 5bfd2f8, December 26, 2026), and just enough of the rest to run the mod's real
-- scripts on. pretend_game.py loads it. Which file each rule is from is said where it is.

local sin, cos, tan, sqrt, asin, atan2, rad, deg = math.sin, math.cos, math.tan, math.sqrt, math.asin, math.atan2, math.rad, math.deg

W = {
    now = 5000, dt = 16, started = false, dead = false,
    yaw = 0, pitch = 0,                                     -- where the mouse has the player aim, in degrees
    fov = 75, hud_fov_aim_factor = 0, scope = nil, mouse_sens = 0.25, hud_fov = 0.45, zoom = false, zoom_type = 0, menu = false, main_menu = false, talking = false, vehicle = false, cam = 0, freelook = 0,
    item = "wpn_ak74", ini = {}, options = {}, log = {}, strings = {}, console = {}, commands = {}, says = {},
    aimpos = false, aimpos_zoom = true, launcher = false, files = {}, bob = 0, engine = "monolith", lag = 0,
    sway = 0, wall = 90, lean = 0, lean_coef = 1, held = {}, moving = 0,   -- lean: the body's, degrees to the right; held: keys under a finger
    sprint = false, sprint_wish = false, sprint_toggle = true, tired = false,   -- mcSprint in mstate_real and mstate_wishful; g_sprint_toggle
    walk_accel = 17, step_wish = {}, step = {}, walk_key = 0, walk_toggle = false,       -- the strafe keys and the walk key: held since the last time, and in mstate_real; kACCEL's key, 0 for none
    x = 100, z = -50, vx = 0, vz = 0, walls = {}, inertia = 60, ahead = 50, nearwall = 1, nearwall_trace = 0,           -- where the player is, in m, and how fast; walls.right: x can't get past it, and so on
    wish = {}, real = {}, toggle = false,                   -- to the left and to the right: mstate_wishful, mstate_real; g_lookout_toggle
    width = 2560, height = 1440, windows = {}, panels = {}, pictures = {},
    behind = { yaw = 0, pitch = 0 }, queue = {},            -- the bodycam engine: how far the view trails the aim; turns asked for
    effectors = {}, waiting = {}, trace = {}, memory = nil, no_kernel = false,
}

---------------------------------------------------------------- vectors; X-Ray's are left-handed

local function add(a, k, b) return { a[1] + k * b[1], a[2] + k * b[2], a[3] + k * b[3] } end
local function dot(a, b) return a[1] * b[1] + a[2] * b[2] + a[3] * b[3] end
local function cross(a, b) return { a[2] * b[3] - a[3] * b[2], a[3] * b[1] - a[1] * b[3], a[1] * b[2] - a[2] * b[1] } end
local function unit(a) local l = sqrt(dot(a, a)) return { a[1] / l, a[2] / l, a[3] / l } end

-- _matrix::setXYZi, as rows i, j, k
local function turn_of(x, y, z)
    local h, p, b = -y, -x, -z
    local ch, cp, cb, sh, sp, sb = cos(h), cos(p), cos(b), sin(h), sin(p), sin(b)
    return { { ch * cb - sp * sh * sb, -cp * sb, sp * ch * sb + sh * cb }, { sp * sh * cb + ch * sb, cp * cb, sh * sb - sp * ch * cb },
        { -cp * sh, sp, cp * ch } }
end

---------------------------------------------------------------- the camera: CameraManager.cpp, ActorEffector.cpp

-- CAnimatorCamEffector::ProcessCam
local function process(e, c)
    local m = turn_of(e.turn[1], e.turn[2], e.turn[3])
    if e.power ~= 1 then
        for r = 1, 3 do for col = 1, 3 do m[r][col] = r == col and 1 or m[r][col] * e.power end end
    end
    local i, j, k = cross(c.n, c.d), c.n, c.d
    local function row(r) return add(add({ m[r][1] * i[1], m[r][1] * i[2], m[r][1] * i[3] }, m[r][2], j), m[r][3], k) end
    local x, y, z = e.turn[4] or 0, e.turn[5] or 0, e.turn[6] or 0
    c.p = add(add(add(c.p, x * e.power, i), y * e.power, j), z * e.power, k)
    c.d, c.n = row(3), row(2)
end

local function normalize(c)
    c.d, c.n = unit(c.d), unit(c.n)
    c.r = cross(c.n, c.d)
    c.n = cross(c.d, c.r)
end

local function base()                                       -- the first-person camera, where the mouse has it
    local y, p = rad(W.yaw), rad(W.pitch)
    local d, n = { sin(y) * cos(p), sin(p), cos(y) * cos(p) }, { -sin(y) * sin(p), cos(p), -cos(y) * sin(p) }
    local roll = rad(W.lean / 4 + (W.engine == "bodycam" and 0 or W.sway))                            -- CActor::cam_Update: a quarter of the body's lean, around the aim
    return { p = { 0, 0, 0 }, d = d, n = add({ n[1] * cos(roll), n[2] * cos(roll), n[3] * cos(roll) }, sin(roll), cross(n, d)) }
end

-- Runs the effectors; what a hud-affecting one adds goes to the gun's camera too (ProcessCameraEffector)
function W.camera()
    for _, q in ipairs(W.queue) do W.yaw, W.pitch = W.yaw + deg(q[1]), W.pitch - deg(q[2]) end
    W.queue = {}
    W.behind = { yaw = W.behind.yaw * 0.75, pitch = W.behind.pitch * 0.75 }
    W.under = base()                                        -- what "camera_base" tells: no effectors, nothing on top
    local view, gun = base(), base()
    for _, e in ipairs(W.effectors) do
        local d, n, p = view.d, view.n, view.p
        process(e, view)
        if e.hud then gun.d, gun.n = add(add(gun.d, 1, view.d), -1, d), add(add(gun.n, 1, view.n), -1, n) gun.p = add(add(gun.p, 1, view.p), -1, p) end
    end
    normalize(view)
    normalize(gun)
    if W.engine == "bodycam" and (W.lag ~= 0 or W.sway ~= 0 or W.behind.yaw ~= 0 or W.behind.pitch ~= 0) then   -- ComposeView in bodycam_camera_rig.cpp: its own turn, on top
        process({ turn = { rad(W.behind.pitch), rad(W.lag - W.behind.yaw), 0 }, power = 1 }, view)
        local r = cross(view.n, view.d)
        view.n = add({ view.n[1] * cos(rad(W.sway)), view.n[2] * cos(rad(W.sway)), view.n[3] * cos(rad(W.sway)) }, sin(rad(W.sway)), r)
        normalize(view)
    end
    W.ease_gun()
    W.view, W.gun, W.seen_fov = view, gun, W.scope or W.fov      -- a scope has a field of view of its own (CActor::currentFOV)
    -- UpdateDeffered: new ones come in now, each before the rest, and replace one with the same number
    for _, e in ipairs(W.waiting) do
        for i, old in ipairs(W.effectors) do
            if old.id == e.id then table.remove(W.effectors, i) break end
        end
        table.insert(W.effectors, 1, e)
    end
    W.waiting = {}
end

local function yaw_pitch(d) return deg(atan2(d[1], d[3])), deg(asin(math.max(-1, math.min(1, d[2])))) end

-- hud_to_world_dir in device.h: where something the gun's camera draws is seen in the world
local function drawn(d)
    local v = { r = unit(W.view.r), n = unit(W.view.n), d = W.view.d }      -- build_camera_dir makes them whole again
    local x, y, z = dot(d, v.r), dot(d, v.n), dot(d, v.d)
    local ratio = tan(rad(W.seen_fov) / 2) / tan(rad(W.gun_fov()) / 2)
    return unit(add(add({ v.d[1] * z, v.d[2] * z, v.d[3] * z }, x * ratio, v.r), y * ratio, v.n))
end

function W.gun_goal()                                       -- CHudItem::GetBaseHudFov, CWeapon::GetTargetHudFov
    local item = W.item or ""
    local own = W.ini[item .. ".hud_fov"]
    local base = (own and own ~= 0 and own or W.hud_fov) + (W.ini[item .. ".hud_fov_addition_modifier"] or 0)
    if W.nearwall == 1 then                                 -- CHudItem::GetTargetHudFov: larger near a wall, by a fixed number
        local function number(key, usual) return W.ini[item .. "." .. key] or usual end
        local from, to = number("nearwall_dist_min", 0.2), number("nearwall_dist_max", 1)
        base = base - number("nearwall_target_hud_fov", 0.27) * (1 - (math.max(from, math.min(to, W.ahead)) - from) / (to - from))
    end
    if W.zoom and W.hud_fov_aim_factor > 0 then base = base * W.hud_fov_aim_factor * (W.ini[item .. ".hud_fov_aim_factor"] or 1) end
    return base * 83
end
-- CHudItem::OnFrame: it goes there by a share of the way each frame, for a gun that has just been taken out as well as for others
local held, hud_now
function W.gun_fov() return hud_now or W.gun_goal() end
function W.ease_gun()
    local goal = W.gun_goal()
    if held ~= W.item or not hud_now then held, hud_now = W.item, goal end
    hud_now = hud_now + (goal - hud_now) * math.min(1, (W.ini[(W.item or "") .. ".nearwall_speed_mod"] or 10) * W.dt / 1000)
end

-- What a test looks at: angles from straight ahead (0, 0), right and up positive
function W.look()
    local v, r = W.view, {}
    r.view_yaw, r.view_pitch = yaw_pitch(v.d)
    r.gun_yaw, r.gun_pitch = yaw_pitch(drawn(W.gun.d))      -- where the gun seems to point, on the screen
    -- where a shot goes: along the gun with g_aimpos, else at the middle of the screen (CHudItem::Ray). With the
    -- sights up g_aimpos_zoom says so instead (CHUDManager::AimposActive)
    local along = W.aimpos
    if W.zoom then along = W.aimpos_zoom end
    if along then r.shot_yaw, r.shot_pitch = r.gun_yaw, r.gun_pitch else r.shot_yaw, r.shot_pitch = r.view_yaw, r.view_pitch end
    local level = unit(cross({ 0, 1, 0 }, v.d))             -- how far the horizon is off level
    r.tilt = deg(math.atan2(-dot(v.n, level), dot(v.n, cross(v.d, level)))) * -1
    r.turns = #W.effectors
    return r
end

---------------------------------------------------------------- one frame

local callbacks = {}
local function send(name, ...)
    for _, f in ipairs(callbacks[name] or {}) do f(...) end
end
W.send = send

-- The engine updates the player first and hands on the keys that are down after that, at the same time_global()
-- (CGamePersistent is in seqFrame before CInput). With mt_schedulerRT 1 it is the other way around: keys_first.
local function hold_keys() for dik in pairs(W.held) do W.hold(dik) end end
function W.frame()
    W.now = W.now + W.dt
    if W.main_menu then return end                          -- the game stands still behind its menu
    axr_main.weapon_is_zoomed = W.zoom
    if W.tracker then W.tracker(W.now) end
    if W.keys_first then hold_keys() end
    -- CActor::shedule_Update: the body goes by the state there was (g_Orientate), and only then do the keys held since
    -- the last time make the next one (g_cl_ValidateMState), so a lean lasts a step longer than its key. Then they
    -- are forgotten, and then the scripts have their turn
    -- g_cl_CheckControls comes before both: no sprint out of a lean, and the wish for one is lost if a lean is wished for too
    local bits = function(n) return math.floor(W.moving / n) % 2 == 1 end
    -- m_fWalkAccel counts at the moment the player is moved; two against each other are none
    W.step, W.step_wish = W.step_wish, {}
    if W.step[4] and W.step[8] then W.step[4], W.step[8] = nil, nil end
    local side = W.step[4] and -1 or W.step[8] and 1 or 0
    W.stepped = side * W.walk_accel * ((W.step[32] or bits(32) or bits(16) or W.real[1] or W.real[2] or W.zoom) and 1 or 2.1)
    -- m_fWalkAccel / 10 is the speed in m/s (measured: 0.85 at half of it, 2026-12-31), and it takes a moment to begin and to end
    local ahead = W.step[1] and not W.step[2] and 1 or W.step[2] and not W.step[1] and -1 or 0
    local fast_as = W.walk_accel / 10 * ((side ~= 0 and ahead ~= 0) and 0.7071 or 1) * ((W.step[32] or bits(32) or bits(16) or W.real[1] or W.real[2] or W.zoom) and 1 or 2.1)
    local s, c, soon = sin(rad(W.yaw)), cos(rad(W.yaw)), 1 - math.exp(-W.dt / W.inertia)
    W.vx = W.vx + ((side * c + ahead * s) * fast_as - W.vx) * soon
    W.vz = W.vz + ((ahead * c - side * s) * fast_as - W.vz) * soon
    local x, z = W.x + W.vx * W.dt / 1000, W.z + W.vz * W.dt / 1000
    if W.walls.right and x > W.walls.right then x, W.vx = W.walls.right, 0 end
    if W.walls.left and x < W.walls.left then x, W.vx = W.walls.left, 0 end
    local w = W.walls.slant                                     -- { nx, nz, d }: nobody gets past nx * x + nz * z = d, but slides along it
    if w and w[1] * x + w[2] * z > w[3] then
        local over, into = w[1] * x + w[2] * z - w[3], math.max(0, w[1] * W.vx + w[2] * W.vz)
        x, z, W.vx, W.vz = x - w[1] * over, z - w[2] * over, W.vx - w[1] * into, W.vz - w[2] * into
    end
    W.x, W.z = x, z
    local fast = not (W.wish[1] or W.wish[2] or W.zoom or bits(32))
    W.sprint = W.sprint_wish and fast and bits(1) and not (bits(16) or W.real[1] or W.real[2] or W.tired)
    if not (fast and bits(1)) or bits(16) then W.sprint_wish = false end
    local to = (W.real[2] and 45 or 0) - (W.real[1] and 45 or 0)
    to = math.max(-W.wall, math.min(W.wall, to * W.lean_coef))
    W.lean = W.lean < to and math.min(to, W.lean + 90 * W.dt / 1000) or math.max(to, W.lean - 90 * W.dt / 1000)
    if (W.wish[1] and W.wish[2]) or (W.real[1] and W.real[2]) or not (W.wish[1] or W.wish[2]) then
        W.real = {}
    else
        W.real = { W.real[1] or W.wish[1], W.real[2] or W.wish[2] }
    end
    if not W.toggle then W.wish = {} end
    if not W.sprint_toggle then W.sprint_wish = false end
    if not W.started then
        W.started = true
        send("actor_on_first_update")
    end
    if not W.dead then send("actor_on_update") end
    if not W.keys_first then hold_keys() end
    W.camera()
    W.update_torch()
    if W.dead then return end
    local t = W.look()
    t.t, t.aimpos, t.aim_yaw, t.lean, t.step, t.fov, t.sens, t.x, t.z, t.gun_fov = W.now, W.aimpos, W.yaw, W.lean, W.stepped, W.seen_fov, W.mouse_sens, W.x, W.z, W.gun_fov()
    t.up, t.off = W.view.p[2], sqrt(W.view.p[1] ^ 2 + W.view.p[3] ^ 2)
    t.gun_off = sqrt((W.view.p[1] - W.gun.p[1]) ^ 2 + (W.view.p[2] - W.gun.p[2]) ^ 2 + (W.view.p[3] - W.gun.p[3]) ^ 2)
    W.trace[#W.trace + 1] = t
end

local SIDES = { [16] = 1, [18] = 2, [200] = 1, [201] = 2 }       -- Q and E, and a second key for each
local SHIFT = 42
local MOVES = { [17] = 1, [31] = 2, [30] = 4, [32] = 8, [203] = 4, [205] = 8 }     -- W, S, A and D, and a second key for the last two
function W.press(dik)                                       -- CLevel::IR_OnKeyboardPress: the scripts first, then the player
    send("on_key_press", dik)
    if dik == SHIFT and W.sprint_toggle then W.sprint_wish = not W.sprint_wish end
end
function W.hold(dik)                                        -- CLevel::IR_OnKeyboardHold: level_input.script asks, and then the scripts hear of it
    local flags = { ret_value = true }
    send("on_before_key_hold", dik, dik_to_bind(dik), false, flags)
    if not flags.ret_value then return end
    send("on_key_hold", dik)
    if SIDES[dik] and not W.toggle then W.wish[SIDES[dik]] = true end           -- CActor::IR_OnKeyboardHold
    if dik == SHIFT and not W.sprint_toggle then W.sprint_wish = true end
    if MOVES[dik] then W.step_wish[MOVES[dik]] = true end
    if dik == W.walk_key then W.step_wish[32] = true end
end
function W.finger(dik, down)
    W.held[dik] = down or nil
    if down and W.toggle and SIDES[dik] then                 -- CActor::IR_OnKeyboardPress
        local side = SIDES[dik]
        W.wish = { [side] = not W.wish[side] or nil }
    end
    if down then W.press(dik) else send("on_key_release", dik) end
end
function W.open_menu(yes)
    W.main_menu = yes
    send(yes and "main_menu_on_init" or "main_menu_on_quit")
end
function W.leave()                                          -- another level: a new camera
    send("actor_on_net_destroy")
    W.effectors, W.waiting, W.started, W.wish, W.real, W.step, W.step_wish, W.walk_accel = {}, {}, false, {}, {}, {}, {}, 17
end
function W.die()
    send("actor_on_before_death", 0, { ret_value = true })
    W.dead = true
end

---------------------------------------------------------------- what scripts see

function time_global() return W.now end
function printf(fmt, ...)
    local args, i = { ... }, 0
    for n = 1, select("#", ...) do assert(type(args[n]) ~= "table", "a table in the log") end
    W.log[#W.log + 1] = (fmt:gsub("%%s", function() i = i + 1 return tostring(args[i]) end))
end
function RegisterScriptCallback(name, f)
    callbacks[name] = callbacks[name] or {}
    table.insert(callbacks[name], f)
end
function get_console()
    return { get_integer = function(_, name)
        if name == "g_nearwall" then return W.nearwall end
        if name == "g_nearwall_trace" then return W.nearwall_trace end
        return 0                                            -- unknown ones
    end }
end
function get_console_cmd(kind, name)
    if kind == 1 and name == "g_aimpos" then return W.aimpos end
    if kind == 1 and name == "g_lookout_toggle" then return W.toggle end
    if kind == 1 and name == "g_sprint_toggle" then return W.sprint_toggle end
    if kind == 1 and name == "g_aimpos_zoom" then return W.aimpos_zoom end
    if kind == 1 and name == "g_walk_toggle" then return W.walk_toggle end
    if kind == 2 and (name == "hud_fov" or name == "hud_fov_aim_factor" or name == "fov" or name == "mouse_sens") then return W[name] end
    error("unknown console variable " .. tostring(name))
end
-- as a script does that goes past _g.script: get_console():execute()
function W.console_set(name, to)
    to = tonumber(to)
    assert(to and to == to and (name ~= "fov" or to >= 5 and to <= 180) and (name ~= "mouse_sens" or to > 0.001 and to <= 0.6) and (name ~= "hud_fov" or to >= 0.1 and to <= 1), name .. " " .. tostring(to))
    W[name] = to
end
function exec_console_cmd(cmd)
    local number, value = cmd:match("^(%S+) ([%d%.]+)$")
    if number == "hud_fov_aim_factor" and W.no_aim_factor then W.refused = (W.refused or 0) + 1 return end
    if number == "fov" or number == "mouse_sens" or number == "hud_fov" or number == "hud_fov_aim_factor" then
        W.console_set(number, value)
        W.sets = (W.sets or 0) + 1
        W.send("on_console_execute", number, value)
        return
    end
    local name, to = cmd:match("^(g_aimpos%a*_?z?o?o?m?) (o%a+)$")
    assert(name == "g_aimpos" or name == "g_aimpos_zoom", "unknown command " .. cmd)
    assert(to == "on" or to == "off", cmd)
    W[name == "g_aimpos" and "aimpos" or "aimpos_zoom"] = to == "on"
    W.commands[#W.commands + 1] = cmd
    W.send("on_console_execute", name, to)            -- _g.script tells every script, the one that asked too
end
local function find(id)
    for _, e in ipairs(W.effectors) do if e.id == id then return e end end
end
key_bindings = { kL_LOOKOUT = 1, kR_LOOKOUT = 2, kSPRINT_TOGGLE = 3, kFWD = 4, kBACK = 5, kL_STRAFE = 6, kR_STRAFE = 7, kACCEL = 8 }
function bind_to_dik(action) return ({ 16, 18, 42, 17, 31, 30, 32, W.walk_key })[action] end      -- the first key only
local ACTIONS = { [1] = 4, [2] = 5, [4] = 6, [8] = 7 }
function dik_to_bind(dik) return SIDES[dik] or dik == 42 and 3 or ACTIONS[MOVES[dik]] or dik ~= 0 and dik == W.walk_key and 8 or 0 end
function key_state(dik) return W.held[dik] and 1 or 0 end                       -- a finger, not a script
local function step_bits()                                  -- those that tests haven't set themselves
    local n = 0
    local crawls = W.vx ^ 2 + W.vz ^ 2 < 0.04               -- g_cl_ValidateMState: below 0.2 m/s there is no direction
    for bit in pairs(W.step) do if not (crawls and bit < 16) and math.floor(W.moving / bit) % 2 == 0 then n = n + bit end end
    return n
end
level = {
    get_target_dist = function() return W.ahead end,
    hold_action = function(dik)
        assert(SIDES[dik] or MOVES[dik] or dik ~= 0 and dik == W.walk_key, "a key that does nothing")
        W.hold(dik)
    end,
    press_action = function(dik)
        assert(dik == SHIFT, "a key no script should press")
        W.press(dik)
    end,
    actor_moving_state = function() return W.moving + step_bits() + (W.sprint and 4096 or 0) + (W.real[1] and 8192 or 0) + (W.real[2] and 16384 or 0) end,
    -- level_script.cpp:893. A power of 0 isn't set, so it stays 1.
    add_cam_effector = function(file, id, cyclic, callback, fov, hud, power)
        local turn = W.files[file]
        if not turn then W.fatal = "Can't find motion file '" .. file .. "'." error("FATAL: " .. W.fatal) end
        assert(cyclic == true and callback == "" and fov == 0 and type(hud) == "boolean", "not a turn that stays")
        W.waiting[#W.waiting + 1] = { id = id, turn = turn, hud = hud, power = power ~= 0 and power or 1 }
        W.added = (W.added or 0) + 1
    end,
    remove_cam_effector = function(id)
        for i, e in ipairs(W.effectors) do if e.id == id then table.remove(W.effectors, i) return end end
    end,
    set_cam_effector_factor = function(id, power)
        assert(power == power and math.abs(power) < 1e6, "strength " .. tostring(power))
        local e = find(id)
        if e then e.power = power end
    end,
    check_cam_effector = function(id) return find(id) ~= nil end,
    get_active_cam = function() return W.cam end,
    actor_freelook_state = function() return W.freelook end,
}
function getFS()
    return { exist = function(_, where, file)
        assert(where == "$game_anims$", where)
        return W.files[file] and {} or nil
    end }
end
function system_ini()
    return {
        line_exist = function(_, section, key) return W.ini[section .. "." .. key] ~= nil end,
        r_float = function(_, section, key) return assert(W.ini[section .. "." .. key], "FATAL: no line " .. key) end,
        r_string = function(_, section, key) return tostring(assert(W.ini[section .. "." .. key], "FATAL: no line " .. key)) end,
        r_bool = function(_, section, key) assert(W.ini[section .. "." .. key] ~= nil, "FATAL: no line " .. key) return W.ini[section .. "." .. key] end,
        section_exist = function(_, section) for k in pairs(W.ini) do if k:sub(1, #section + 1) == section .. "." then return true end end return false end,
    }
end
function device()
    local v = W.view or base()
    local d, n = v.d, v.n
    return { cam_pos = { x = 10 + v.p[1], y = 2 + v.p[2], z = -5 + v.p[3] }, cam_dir = { x = d[1], y = d[2], z = d[3] }, cam_top = { x = n[1], y = n[2], z = n[3] }, fov = W.seen_fov or W.fov, time_delta = W.dt, width = W.width, height = W.height }
end
axr_main = { weapon_is_zoomed = false }
actor_menu = {
    set_msg = function(kind, text, seconds) assert(kind == 1 and type(text) == "string" and seconds > 0)
        -- its field has no complex_mode, so CUILines shows a line break as it is written (seen in GAMMA, 2026-12-29)
        assert(not text:find("\\n", 1, true) and not text:find("\n", 1, true), "a line break in a message")
        W.says[#W.says + 1] = text end,
    is_hud_free = function() return not W.menu end,
}

-- The interface: ui/UIWindow_script.cpp and ui/UIStatic_script.cpp. W.panels are on screen; what is drawn, and
-- where, W.drawn() tells by the rules of CUIStatic::DrawTexture and CUIStaticItem::RenderInternal(angle).
local function vector_like(names)
    return function()
        return { set = function(self, ...) for i, n in ipairs(names) do self[n] = assert(tonumber((select(i, ...)))) assert(self[n] == self[n]) end return self end }
    end
end
vector2, Frect = vector_like({ "x", "y" }), vector_like({ "x1", "y1", "x2", "y2" })
function GetARGB(a, r, g, b)
    for _, v in ipairs({ a, r, g, b }) do assert(v >= 0 and v <= 255 and v % 1 == 0, "color " .. tostring(v)) end
    return { a, r, g, b }
end
local window = {
    SetAutoDelete = function(self, yes) self.auto = yes end,
    SetWndPos = function(self, at) self.x, self.y = at.x, at.y end,
    SetWndSize = function(self, to) assert(to.x >= 0 and to.y >= 0) self.w, self.h = to.x, to.y end,
    AttachChild = function(self, child) assert(child.auto, "a window nobody deletes") self.children[#self.children + 1] = child end,
    Show = function(self, yes) assert(type(yes) == "boolean") self.hidden = not yes end,
    Enable = function(self, yes) self.enabled = yes end,
}
local static = {
    InitTexture = function(self, name) assert(W.pictures[name], "no texture " .. name) self.texture = name end,
    SetTextureRect = function(self, r) assert(self.texture, "InitTexture forgets it") self.rect = r end,
    SetStretchTexture = function(self, yes) self.stretch = yes end,
    SetTextureColor = function(self, c) self.color = c end,
    EnableHeading = function(self, yes) self.turned = yes end,
    SetHeading = function(self, a) assert(a == a) self.heading = a end,
}
local text = {}
for _, name in ipairs({ "SetFont", "SetTextColor", "SetTextComplexMode", "SetTextAlignment", "SetVTextAlignment", "SetText" }) do
    text[name] = function(self, v) assert(v ~= nil) self["_" .. name] = v end
end
local function kind_of(own)
    for k, v in pairs(window) do own[k] = v end
    return function()
        W.windows[#W.windows + 1] = setmetatable({ children = {} }, { __index = own })
        return W.windows[#W.windows]
    end
end
CUIScriptWnd, CUIStatic, CUITextWnd = kind_of({}), kind_of(static), kind_of(text)
function GetFontLetterica18Russian() return "18" end
function get_hud()
    return {
        AddDialogToRender = function(_, p) assert(not W.panels[p]) W.panels[p] = true end,
        RemoveDialogToRender = function(_, p) assert(W.panels[p]) W.panels[p] = nil end,
    }
end
function W.drawn()                                          -- the corners in pixels, from the back to the front
    local out = {}
    for p in pairs(W.panels) do
        for _, c in ipairs(p.hidden and {} or p.children) do
            if not c.hidden and c.texture then
                local kx, a, corners = (W.height / W.width) / (768 / 1024), c.turned and c.heading or 0, {}
                for i, q in ipairs({ { 0, 0 }, { c.w, 0 }, { c.w, c.h }, { 0, c.h } }) do
                    local x, y = q[1] - c.w / 2, q[2] - c.h / 2
                    corners[i] = { (c.x + c.w / 2 + (x * cos(a) + y * sin(a)) * kx) * W.width / 1024, (c.y + c.h / 2 + y * cos(a) - x * sin(a)) * W.height / 768 }
                end
                out[#out + 1] = { texture = c.texture:match("[^\\]+$"), color = c.color, corners = corners }
            elseif not c.hidden then
                out[#out + 1] = { text = c._SetText, x = (c.x + c.w / 2) * W.width / 1024, y = (c.y + c.h / 2) * W.height / 768, color = c._SetTextColor }
            end
        end
    end
    return out
end
game = { translate_string = function(id) return W.strings[id] or id end }
db = { actor = {
    position = function() return { x = W.x, y = 0, z = W.z } end,
    get_actor_walk_accel = function() return W.walk_accel end,
    set_actor_walk_accel = function(_, to) assert(to == to and to >= 0 and to <= 17, "walk accel " .. tostring(to)) W.walk_accel = to end,
    get_actor_run_coef = function() return 2.1 end,
    get_actor_lookout_coef = function() return W.lean_coef end,
    set_actor_lookout_coef = function(_, to) assert(to == to and to >= 0 and to <= 1, "coef " .. tostring(to)) W.lean_coef = to end,
    alive = function() return not W.dead end,
    is_talking = function() return W.talking end,
    get_attached_vehicle = function() return W.vehicle and {} or nil end,
    -- script_game_object2.cpp: the first-person camera's own angles in radians, right and down positive
    -- (CCameraFirstEye::Update). It takes them as they are; only the mouse is held to the limits.
    get_actor_direction = function() return { x = rad(W.yaw), y = -rad(W.pitch), z = 0 } end,
    set_actor_direction = function(_, y, p, r)
        assert(y == y and p == p and r == 0 and math.abs(p) < 1.5, "a direction the mouse couldn't reach")
        -- measured on the bodycam engine, 2026-12-30: the aim is there at once, the view 8 to 16 frames later
        if W.engine == "bodycam" then W.behind = { yaw = W.behind.yaw + deg(y) - W.yaw, pitch = W.behind.pitch - deg(p) - W.pitch } end
        W.yaw, W.pitch = deg(y), -deg(p)
    end,
    active_item = function() return W.item and {
        cast_Weapon = function() return { GetZoomType = function() return W.zoom_type end, IsScopeAttached = function() return W.scoped or false end } end,
        section = function() return W.item end,
        is_weapon = function() return true end,
        weapon_is_grenadelauncher = function() return W.launcher ~= false end,          -- one is attached
        cast_WeaponMagazinedWGrenade = function() return { GetGrenadeLauncherMode = function() return W.launcher == "up" end } end,
    } or nil end,
    active_detector = function() return nil end,
    item_in_slot = function(_, slot) return slot == 10 and W.torch or nil end,
} }

-- The headlamp, by Torch.cpp. on: what the game goes by (torch_enabled); shines: whether its light is there (lightRenderState)
W.shines, W.lit, W.anim, W.lights = false, false, { "empty", false, 0, 0 }, {}
function W.make_torch(section)                              -- each has a light of its own, and is off when it is put on
    W.lit, W.shines, W.anim = false, false, { "empty", false, 0, 0 }
    W.torch = {
        section = function() return section or "device_torch" end,
        id = function() return W.torch_id or 77 end,
        torch_enabled = function() return W.lit end,
        enable_torch = function(_, yes) W.switched = (W.switched or 0) + 1 W.lit, W.shines = yes, yes end,      -- Switch
        set_color_animator = function(_, name, flicker, chance, delay, fps)
            assert(type(name) == "string" and type(flicker) == "boolean" and fps == 0, "this would change the animation for every lamp")
            W.anim = { name, flicker, chance, delay }
        end,
        reset_color_animator = function() W.anim = { "empty", false, 0, 0 } end,
        update_torch = function() W.update_torch() end,
    }
end
function W.update_torch()                                   -- CTorch::Update, which also runs once a frame by itself
    if W.lit and W.anim[2] and W.anim[4] <= 0 and W.anim[3] >= 100 then W.shines = not W.shines end
end
level_environment = { get_light_flicker = function() return W.flicker or false end }
function vector() return { set = function(self, x, y, z) self.x, self.y, self.z = x, y, z assert(x == x and y == y and z == z) return self end } end
function fcolor() return { set = function(self, r, g, b, a) self.r, self.g, self.b, self.a = r, g, b, a return self end } end
-- script_light_script.cpp: only these can be set
local LIGHT = { color = true, texture = true, enabled = true, type = true, range = true, shadow = true, lanim = true, lanim_brightness = true,
    volumetric = true, volumetric_quality = true, volumetric_distance = true, volumetric_intensity = true, hud_mode = true, player_light = true }
function script_light()
    local set = { type = 1, shadow = false, range = 10, enabled = true, lanim_brightness = 1 }
    local calls = {
        set_position = function(_, p) set.position = { p.x, p.y, p.z } end,
        set_direction = function(_, d, right) set.direction, set.right = { d.x, d.y, d.z }, { right.x, right.y, right.z } end,
        set_cone = function(_, a) assert(a > 0 and a < 3.2, "radians") set.cone = a end,
    }
    W.lights[#W.lights + 1] = set
    return setmetatable({}, { __index = function(_, k) return calls[k] or set[k] end,
        __newindex = function(_, k, v) assert(LIGHT[k], "a light has no " .. tostring(k)) set[k] = v end })
end
function W.beam()                                           -- the headlamp's beams: the game's own, and this mod's; and where that points
    local own, mine, yaw, pitch = W.lit and W.shines and 1 or 0, 0, nil, nil
    for _, l in ipairs(W.lights) do
        if l.enabled and l.type == 2 then
            mine = mine + 1
            yaw, pitch = deg(atan2(l.direction[1], l.direction[3])), deg(asin(math.max(-1, math.min(1, l.direction[2]))))
        end
    end
    return { own = own, mine = mine, yaw = yaw, pitch = pitch }
end

-- The bodycam engines' tables (bodycam_script.cpp, first_person_transform.cpp)
function W.make_bodycam(mode, camera)
    W.engine = "bodycam"
    bodycam = {
        get_active_motion_mode = function() return mode end,
        get_bool = function(name, fallback) if name == "camera_decoupling_enable" then return camera end return fallback end,
    }
    first_person = {
        pose = function() return { forward = { x = 0, y = 0, z = 1 }, up = { x = 0, y = 1, z = 0 } } end,
        get_pose = function(name, slot, bone, pose)
            assert((name == "camera_aim" or name == "camera_base") and slot == -1 and bone == "")
            local c = W.under
            if name == "camera_aim" then pose.forward.y = sin(rad(W.pitch)) return true end
            if not c then return false end
            pose.forward.x, pose.forward.y, pose.forward.z = c.d[1], c.d[2], c.d[3]
            pose.up.x, pose.up.y, pose.up.z = c.n[1], c.n[2], c.n[3]
            return true
        end,
    }
    -- in radians, right and down positive; how many wait, or 0 if it is refused. The camera takes them in this frame,
    -- so the aim and the view move together
    level.queue_actor_camera_delta = function(yaw, pitch)
        assert(yaw == yaw and pitch == pitch)
        if W.dead or W.vehicle or W.cam ~= 0 or W.freelook ~= 0 or W.full then return 0 end
        W.queue[#W.queue + 1] = { yaw, pitch }
        return #W.queue
    end
end

---------------------------------------------------------------- Windows: kernel32, with real memory behind it

local ffi = require("ffi")
local real_load = ffi.load
W.opened, W.closed, W.looks = 0, 0, 0
ffi.load = function(name)
    if name ~= "kernel32" then return real_load(name) end
    if W.no_kernel then error("no kernel32") end
    return {
        head_look_open = function(access, inherit, file)
            assert(access == 4 and inherit == 0 and file == "FT_SharedMem")
            W.looks = W.looks + 1
            if not W.memory then return nil end
            W.opened = W.opened + 1
            return ffi.cast("void*", 1234)
        end,
        head_look_map = function(file, access, high, low, size)
            assert(access == 4 and high == 0 and low == 0 and size == 108, "size " .. tostring(size))
            return ffi.cast("void*", ffi.cast("uintptr_t", W.memory))
        end,
        head_look_sleep = function(ms)                      -- the tracker goes on meanwhile, the game's clock doesn't
            assert(ms > 0 and ms <= 20)
            W.slept = (W.slept or 0) + ms
            if W.tracker then W.tracker(W.now) end
        end,
        head_look_unmap = function() W.closed = W.closed + 1 return 1 end,
        head_look_close = function() return 1 end,
    }
end

---------------------------------------------------------------- the mod's scripts, as the game loads them

local source = {}
function W.load(name, code)
    source[name] = code
end
local function run(name)
    local env = setmetatable({}, { __index = _G })
    rawset(_G, name, env)
    local f = assert(loadstring(source[name], "@" .. name))
    setfenv(f, env)
    f()
    return env
end
setmetatable(_G, { __index = function(_, name) if source[name] and not rawget(_G, name) then return run(name) end end })
ui_mcm = { get = function(path) return W.options[path] end }
function W.begin(names)
    for _, name in ipairs(names) do
        local env = rawget(_G, name) or run(name)
        if rawget(env, "on_game_start") then env.on_game_start() end
    end
end
