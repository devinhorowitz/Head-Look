# How it works

File names with a folder in front are the engine's: [xray-monolith](https://github.com/themrdemonized/xray-monolith)
at `5bfd2f8` (2026-12-26), under `src/`.

## The scripts

| Script | Job |
|---|---|
| `head_look.script` | Decides when, how far and how fast the view turns. Settings, keys, beginning and end |
| `head_look_math.script` | The numbers only: soft center, smoothing, the five strengths. No game calls |
| `head_look_camera.script` | The five turns in the camera, and the borrowed `g_aimpos` |
| `head_look_lean.script` | The game's own lean, by the tilt of the head |
| `head_look_freetrack.script` | The reader for OpenTrack |
| `head_look_demo.script` | The reader for the pretend head |
| `head_look_compat.script` | All that depends on another mod or engine |
| `head_look_display.script` | The values on screen and in the log |
| `head_look_head.script` | The head on screen: 142 triangles, each made of two turned rectangles |
| `head_look_mcm.script` | The options page |

A tracker of another kind is one more reader: a table with `name` and `poll(pose, now)`, handed to
`head_look.add_reader`. The top of `head_look.script` describes it.

Other mods can ask for the game's own view with `head_look.suspend("their name", true)`, and end that with
`false`. `head_look.state()` tells them what the view does. `head_look_lean.wish()` tells how much of a lean the head
asks for, from -1 (left) to 1, also while a finger is on a lean key; 0 when it may not lean. Hall Effect Keys uses it.

## Why not the game's free look

The first plan was to steer free look, which already parts the view from the gun. The engine's code speaks
against it: free look ends when the player aims or fires, takes the mouse, brings the aim back level, and the
bodycam engines switch their camera off while it runs (docs/BODYCAM.md). So the mod turns the view itself.

## The turn

- `level.add_cam_effector` lays an animation over the camera. Ours (`anims/head_look/*.anm`, written by
  `tools/make_turns.py`) never move: each is one constant turn of 0.1 radians.
- `level.set_cam_effector_factor` sets how strong an animation is, and can do so in every frame.
  `CAnimatorCamEffector::ProcessCam` (`xrGame/ActorEffector.cpp`) multiplies the turn's matrix by the strength and sets its
  diagonal back to 1, so the strength is the slope of the turn: `strength = tan(angle) / sin(0.1)`.
- A strength of 0 when adding means 1, and exactly 1 is worked out another way, so the script uses neither.
- New animations go in front of the older ones (`xrEngine/CameraManager.cpp`), one frame after the call. So they
  are added last first, and only used once all are there.

## Why five

The gun is drawn by a camera with a narrower field of view. An animation that turns only the view would leave
the gun in the middle of the screen. One that turns both cameras moves the gun, but too far, by
`tan(view / 2) / tan(gun / 2)`, about 2.3 with GAMMA's usual settings. So two of the turns move both cameras by just
as much as puts the gun at the aim, and the other three move only the view, by the rest. The result: the view is
where the head wants it, and the gun is drawn where the player aims.

The Modded Exes tell where the player aims (`get_actor_direction`), and so do the bodycam engines
(`first_person.get_pose`). In an engine that doesn't, the script takes its last turn back off the view a script can
see (`aim_from_view`). That leaves the camera underneath, and with it the aim and the lean, exactly.

## The shots

The game shoots at the middle of the screen, or along the barrel with `g_aimpos on` (3D Ballistics). With the head
turned, the middle is where the player looks. So the script turns `g_aimpos` on while the head is turned more
than 0.5 degrees with a gun in hand. It gives it back when the head is straight, when the main menu opens (the
game writes `user.ltx` from there), at death, at the end of a level and after an error. A player's own `on` is
never touched.

## Two lights

A headlamp belongs to the head. A flashlight in the hand and a light or laser on the gun belong to the hands, and the engine
draws and points those with the gun, which this mod keeps on the aim. Nothing has to be done for them.

The headlamp is different: `CTorch::Update` in `Torch.cpp` points it where the mouse aims, and no script can change that. So
`head_look_lamp.script` shines a light of its own (`script_light`) along the view, with the settings of the lamp that is
worn: range, cone, color, picture, and the player's own section (`_actor`) if a mod has one. It hides the lamp's own light
meanwhile. The engine can do that for a lamp that flickers: `set_color_animator` with a chance of 100 in 100 and no delay turns
the light over in the next update, and `update_torch` is one. The lamp itself stays on, so its battery drains, enemies see it,
and other mods find it as it was. Every second it is hidden again, in case something has put its light back.

The lamp is the game's again without a pose from the head, in third person, while `level_environment` lets lamps flicker, with
the option off, and after an error here. The engine draws a small glow at the lamp too, which the player can't see in first
person; this mod has none.

## Where the arms end

The game's arms are made for a view that looks ahead. They stop just outside it, and a turn to the left and down shows the open
end of a sleeve. `above_arms` in `head_look_math.script` keeps the view out of there while something is in the hands.

The numbers come from GAMMA's own files, worked out on 2026-12-30: 186 arm models, each in the idle pose of 226 different
gun setups (3,560 guns share them), drawn as the engine does it at a field of view of 80 and `hud_fov` 0.65 on a 16:9 screen.
For each, how far down can the view turn before a point of the open end comes onto the screen? For the shortest of the usual
arms with a typical gun (half the guns allow more, half less):

| Turned to | 50 left | 40 left | 30 left | 20 left | 10 left | ahead | 20 right | 40 right |
|---|---|---|---|---|---|---|---|---|
| Degrees down | 2 | 6 | 8 | 12 | 16 | 18 | 24 | 32 |

That is nearly a straight line, so the limit is one: 18 degrees down ahead, nothing at 50 to the left. Of all pairs of a usual
arm and a gun, 67% could show an end on the left before, and 19% can with the limit. So it isn't a promise:

- Seventeen models were left out, because with many guns they show their ends without any turn: five Metro suits, seven
  trenchcoats, three novice suits, `duty_pantsir` and `merc_ace_seva`. In another 25 no open end was found.
- Guns held close or low show an end earlier. A limit for all of them would leave no view to the left at all.
- Only idle poses were measured, not reloading or sprinting, and what the gun itself hides wasn't counted.
- Another field of view, `hud_fov` or screen shape moves the ends. That is what the two sliders are for.

## OpenTrack's memory

`FT_SharedMem`, 108 bytes: `FTHeap` in OpenTrack's `freetrackclient/fttypes.h`, filled by
`proto-ft/ftnoir_protocol_ft.cpp` (read at `09932d1`, 2026-12-24).

- Angles are in radians, with left and down positive. The comments in `fttypes.h` say up, but the code negates the
  pitch, and OpenTrack's outputs for FlightGear and SimConnect show that up is positive before that.
- The count goes up about 250 times a second even if the tracker sends nothing new. It shows only that
  OpenTrack runs, so the readout counts how often the pose itself changes.
- So the warning about missing data means that no program fills the memory. A tracker that is unplugged or sees no face
  while OpenTrack runs isn't noticed. The options page can't use the game's clock, which stands still behind it: it waits up
  to a tenth of a second for the count to move (`reader.sends`).
- A gap under 1.5 seconds holds the view; a longer one lets it go back.

## If something goes wrong

Any error in the mod switches it off for the session, takes the turns out of the camera, gives `g_aimpos` back and
writes one line to the log. A reader that fails is dropped alone.
