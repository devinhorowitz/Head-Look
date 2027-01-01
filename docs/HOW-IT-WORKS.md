# How it works

File names with a folder in front are the engine's: [xray-monolith](https://github.com/themrdemonized/xray-monolith)
at `5bfd2f8` (2026-12-26), under `src/`.

## The scripts

| Script | Job |
|---|---|
| `head_look.script` | Decides when, how far and how fast the view turns. Settings, keys, beginning and end |
| `head_look_math.script` | The numbers only: soft center, smoothing, the five strengths. No game calls |
| `head_look_camera.script` | The five turns and two shifts in the camera, and the borrowed `g_aimpos` |
| `head_look_lean.script` | The game's own lean, by the tilt of the head |
| `head_look_body.script` | Where the upper body is, from where the face is |
| `head_look_rise.script` | Sitting up and down moves the player's eyes a little |
| `head_look_zoom.script` | Leaning in zooms, leaning back widens a little: the game's `fov` and `mouse_sens`, borrowed |
| `head_look_edge.script` | Holds the view where the tracker misreads the face |
| `head_look_step.script` | Half a step to the side and back, by a shift of the upper body |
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

## Where the body is

A tracker tells where the face is, and the face moves when the head only turns: the neck is under it and behind it. So
`head_look_math.torso` takes that part off. The lengths, 14 cm up and 10 cm ahead, are from five minutes with an Eye Tracker 5
(2026-12-31): fitted to it, a turn of the head moved the face as if it were 10 cm ahead of the neck, and a tilt as if it were 14 cm
above it. Together they explained 83% of the movement to the side.

The place comes from the tracker's own values (`RawX`, `RawY` and `RawZ` in the shared memory), not from what OpenTrack makes of
them. In that recording OpenTrack's were stretched about 2.4 times and counted from a place 20 cm and more away.

Over the same five minutes at the desk, not playing, the body drifted up to 5 cm to the side and mostly 8 cm toward the screen. That is
why a zoom begins at 8 cm. Played through the mod's code, the recording never made a step, and 3% of it had some zoom.

An Eye Tracker 5 that sees no face sends zero for all of its own values, while OpenTrack's numbers glide off to its idea of
zero, in a recording a turn of 9 degrees and 75 cm away. So after the first real values, zeros mean that nobody is seen:
the pose stays the last good one, also for 0.2 seconds after the face is back, because OpenTrack's smoothing needs 0.15 to
return. Up to 2026-12-31 the zeros counted as a program that doesn't fill them in, and a hand over the tracker threw the
player to the side. With other trackers OpenTrack may go on sending the last pose. A tracker's own values are never the same
twice, so 0.3 seconds without a change mean the same. After 1.5 seconds unseen
(`UNSEEN_FOR`) the lean and the zoom end and the player steps back, so nobody is left in the open. How the player sits is
kept for 30 seconds: after that they may have got up, and it is learned anew.

A hand on its way to the tracker is a face to it until the end. In a recording of 2026-12-31 it turned the head by 70
degrees within half a second, or brought it 14 cm closer within 0.15 seconds, and that was the last pose there was. Quick real peeks that
ended in a lost face turned it by up to 41 degrees. So when the tracker has said nothing for 0.1 seconds and the last moments moved
by more than 55 degrees or 11 cm, a lean, a zoom, a step and the height go back to what they were 0.7 seconds earlier, if that is less
(`head_look_edge.before`). The view stays. Its age is counted by the tracker's own values, because OpenTrack's go on
creeping for seconds.

Nobody sits still either: the body drifts by a centimeter or so all the time. So the place is pulled along with 1 cm of slack
(`SLACK` in `head_look_body.script`), and a zoom on its edge no longer breathes. A step waits for 12 cm of difference.

## The height

Two more files, `rise.anm` and `ahead.anm`, hold no turn but a way of 0.1 m, along the camera's own up and along its view.
`ProcessCam` scales that by the strength as well. The camera's up tilts back as the player looks up, so for a way straight up in the
world the two get the cosine and the sine of the aim's height (`lift`). They come before the turns, and they move the gun's
camera too, so the gun stays where it is on the screen. Shots start at the moved camera (`CHudItem::Ray`). While the player leans, the
camera's up is tilted, so a small part goes sideways: 1 cm at most.

The camera is 28 cm under the top of the player's space (`CActor::CameraHeight`: 0.87 of its height, less 5 cm), so 6 cm up don't reach a
ceiling. The way down ends far above the floor, even in a crouch.

In six recordings (2026-12-31) a tilt lowered the face as the 14 cm above say, but a nod hardly did, so only the first is taken off.
There is no slack here: slack would leave the eyes up to 1 cm off after sitting back, and small movements may show.

## The zoom

`level.add_cam_effector` can set a field of view, but then it also takes the camera to a fixed place. So the zoom uses
the console's `fov`, as Free Zoom does, and `mouse_sens` with it, because the engine doesn't slow the mouse for a smaller `fov`.

Other scripts read `fov`, change it for a moment and put back what they read: the kick of GAMMA's shots does, and talking.
If they read the zoomed number, it would stay. So from the first zoom on, `get_console_cmd` and `exec_console_cmd` go through
`head_look_zoom.script`: while the two are borrowed, everybody else sees and sets them as they are without the zoom. A script that
asks the console itself is noticed in the next frame, and what it sets counts as the player's.

The two are given back at the same moments as `g_aimpos`, above all before the main menu opens.

A scope changes nothing about it. The scopes of 3DSS for GAMMA magnify in their lens and mostly leave the game's field of
view alone (`scope_zoom_factor = 0`); others have one of their own, which `CActor::currentFOV` takes instead of `fov`. Up to
2026-12-31 the zoom was taken back while a 3D scope was up, as Free Zoom does, and so the view went back and forth each time.
One thing is left: the engine works out the weakest zoom of some scopes from `fov` as they are raised.

Leaning back goes the same way, below zero: `fov` grows to 107% at most. While Free Zoom's button is down it does nothing.

The gun has a field of view of its own, so with `fov` alone everything grew but the gun, as if through a free pair of
binoculars (Devin, 2026-12-31). So `hud_fov` is changed as well, by the same enlargement: the tangents of half the two fields
of view keep their ratio, and the gun stays on the aim. Some guns, over 150 sections in GAMMA's files, have a `hud_fov` of
their own (`CHudItem::GetBaseHudFov`), which no script can reach. For them `hud_fov_aim_factor` does it, which counts only
while the sights are up (`CWeapon::GetTargetHudFov`); from the hip they keep their size. The engine moves the gun's field of
view there by a tenth of a second or so, and `head_look_zoom.gun_fov` goes along, for the turn of the head.

Near a wall the engine draws the gun larger by itself (`g_nearwall 1`, the default): up to 0.27 off its field of view, from one
meter on, by the distance to what is in the middle of the screen. On top of a zoom that was 3.9 times the size where the
picture grew 1.8 times (worked out, not measured). `level.get_target_dist` tells the same distance, so `near_wall` works it
out, the zoom enlarges what is left, and the gun stays on the aim there with the head turned. With `g_nearwall_trace 1` the
distance is another one that no script can see, and nothing is made up for.

## The step

A lean with the feet: the shift of the body is a place, not a speed. `head_look_step.script` keeps the spot where the player
stands without it and how far out they should be, in the world and not by the view, so the way back leads behind the same
corner after a turn too. In each frame it holds the movement keys that lead there best (the engine knows eight directions,
`CActor::g_cl_CheckControls`) and sets the speed of a walk with `set_actor_walk_accel` for that frame, slower toward the end.
Where the walk key (`kACCEL`) has a key, it is held too, and the step is quiet. After 0.2 seconds without getting closer,
or of sliding aside, there is a wall. That is as far as it goes, and it isn't tried again until the body has been back or the
player has turned.

The keys are let go once, and the player glides the rest. The step is over when they stand still, usually a little short of
the corner, by up to 3 cm. The corner stays where it was, also if a wall or a quick turn back out ended the step early. Only
what moves the player from where they rest moves the corner too. Up to 2026-12-31 the place where a step ended became the
new corner: twenty peeks in a row led 12 cm out of cover, and quick ones up to 8 cm each.

While a finger is on a movement key, or something else moves the player, the shift there is counts as stepped out. So nobody
is pulled back to where they came from. The center key makes the spot the one where the player stands.

## The edge of what the tracker sees

Devin, 2026-12-31: with a far shift and tilt the view suddenly looked far away. Six minutes of what the Eye Tracker 5 sent
(`tools/record_head.py`), by how far off its middle the face was, to the left:

| Degrees off the middle | Turn it reported (median) | Distance it reported |
|---|---|---|
| 14 to 17 | 15 to 17 to the right | 65 cm |
| 18 to 19 | 12 to 8 | 67 to 71 cm |
| 19 to 20 | 2 | 77 cm |
| 20 to 21 | 5 to the left | 81 cm |

To the right it is the same the other way around, by a second recording: 5 at 16 degrees, 11 at 17, 19 at 18, 26 at 19.

It says so only once it has lost the face altogether (see above), and before that nothing jumps from one pose to the next, so a filter for jumps would find
nothing. But the place of the face tells. `head_look_edge.script` believes ever less of each change in the turn from 16 to 18
degrees on, and nothing beyond; the same from 32 to 42 degrees of tilt, where the turn wanders by 14 degrees. What is left
out is made up for in the middle, within about a second. `sane` in the same file is for a single wrong reading, which no
recording has shown yet: a pose that no head could have reached since the last one waits until it could have.
Played back through the mod, the worst swing went from 34 degrees to about 5. Up and down nothing was measured.

Closer to the screen the same angle is fewer centimeters: 17 cm at 60 cm, 11 cm at 40 cm. Whoever sits beside the tracker's
middle has less room on that side.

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
- **A glide instead of a rush.** The head can be somewhere else than a moment ago without anybody having seen it go there: no
  new values for a tenth of a second, a stutter (100 ms or more, and three times the frame before), the center key, another
  reader. The view would go there at 600 degrees a second. So `begin_glide` in head_look.script keeps the
  difference and lets it fade within 0.25 seconds and 0.01 more per degree. What the head does meanwhile counts in full at
  once. After a reading that `sane` had doubted it takes 0.4 of that, because it may have been a very quick turn.
  The lean goes by the head without the glide, or the player would peek out once more on return.
- After its zeros an Eye Tracker 5 is right at once, but OpenTrack's own numbers glide there: 0.24 seconds for a head that had
  turned 60 degrees away meanwhile (recorded 2026-12-31). So the reader waits until they are calm, 0.2 to 0.5 seconds.
- The menu gets the player's own numbers back from the zoom, but the zoom remembers how far in it was (`lend_back`).

## If something goes wrong

Any error in the mod switches it off for the session, takes the turns out of the camera, gives `g_aimpos` back and
writes one line to the log. A reader that fails is dropped alone.
