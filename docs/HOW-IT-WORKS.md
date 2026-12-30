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
