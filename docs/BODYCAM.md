# Bodycam mods

What the popular bodycam mods do with the camera and the gun, and what that means for Head Look. Read in
December 2026. Numbers of downloads and votes are from the pages as search engines had them then, so they are
older than they look. Of these, only the bodycam engine was run with Head Look so far, by a test script
and by Devin for ten minutes, both on 2026-12-30.

## What it changed in Head Look

1. **No free look.** The bodycam engine resets its own camera while free look is on. Head Look lays its turn over the
   camera instead, and the engine puts its bodycam movement on top of that, so both add up.
2. **A calmer feel for them.** Their view already moves up to 9 degrees against the gun. The Bodycam feel turns
   less, more smoothly, and tilts a little. It is chosen by itself when their camera is on.
3. **Their aim is used where they tell it.** With two things moving the view, working the aim back is no longer
   exact, but the engine has a call for it.
4. **The gun comes to the gaze through their queue.** Set directly, the player's direction makes their view trail.
5. **The gun must stay usable.** People like the look of bodycam and dislike not being able to aim. So shots follow
   the gun, the view returns to the sights, and the horizon stays level unless the player wants a tilt.
6. **Gaps, pause and center.** The STALKER 2 mod with head tracking has all three, because its players needed them.

## For Anomaly

| | What it is | Moves the view? | License |
|---|---|---|---|
| [xray-monolith-bodycam](https://github.com/asuparabekon/xray-monolith-bodycam) 0.4.2 (asuparabekon) | An engine: a fork of the Modded Exes, DX11 only | **Yes** | The engine's, non-commercial |
| [Slop-Ray](https://github.com/smoke-0n-the-water/stalker-dlss-fg-bodycam-pip) 0.8.0-dev (smoke-0n-the-water) | An engine built on the one above, with new scopes and upscaling | **Yes**, the same way | As above |
| [Zone Bodycam](https://github.com/DamageZedd/Zone-Bodycam) 1.5.0 (DamageZedd) | Scripts and shaders: lens, overlay, markers | No | None given; "Proprietary" on ModDB |
| Bodycam Collection 1.0.1 (Zanuda1337), on ModDB | Picture effects, markers, other gun positions | No | Public domain |
| [Bodycam like effect](https://www.moddb.com/mods/stalker-anomaly/addons/shader-based-bodycam-like-effect-mod) (name5go), 2024 | Shaders and camera shake | Shake only | "Proprietary" on ModDB |

Nothing of theirs is in this repository. What is written here was read in their code and pages.

### The bodycam engine

- **Two ways to move**, `bodycam_motion_mode`: 0 Classic and 1 Reference.
- **Classic, "Camera Decoupling"** (`bodycam_camera_decoupling_enable`): the gun moves first and the view follows once
  the aim leaves a dead zone, 1.5 degrees from the hip, and at most 9 degrees behind. Or the view follows all the
  time (`camera_continuous_follow_enable`). Added to it: a camera on the footsteps, inertia, and arms that reach.
- **Presets:** Default, Balanced, Disabled, No ADS, Red Orchestra, Red Orchestra (ADS only).
- **Beside Head Look:** `bodycam_camera_rig.cpp`, `ComposeView`, applies its movement on top of the effector camera, which
  is where Head Look's turn is. In Reference mode the effectors run as well.
- **In free look** `cam_BodycamVisualUpdate` stops early and resets the camera.
- **For scripts:** a table `bodycam` (`get_active_motion_mode`, `get_bool`, `get_float`) and `first_person.get_pose`, both of
  which Head Look uses. `level.queue_actor_camera_delta` and `queue_actor_mouse_look` turn the player's aim, so they are no
  use for looking. For bringing the gun to the gaze, the first one is just right.
- **Measured in the game** (0.4.2 with a version just before Head Look 0.3.0, 2026-12-30, by a test script in the STALKER project):
  - `set_actor_direction` turns the aim in the next frame, but the view only after 8 to 16 frames. So the picture swung by up
    to 4.6 degrees while the sights went up with the head 12 degrees to the right, and by 8.3 with it 10 to the left and 6 up.
  - Through `queue_actor_camera_delta`, aim and view are both there in the next frame, and the picture moved 0.8 at most.
    It takes radians, right and down positive, and returns 0 if it refuses.
  - On the Modded Exes, `set_actor_direction` turns both in the next frame, and the picture moved 0.4 at most.
  - `camera_base` in `first_person.get_pose` has the engine's own lean and nothing else: 11.25 degrees while a lean key was
    held, while the view, with the bodycam movements on it, showed 9.1 to 12.5.
- *Bodycam like effect* has a script that is also called `bodycam`. Head Look tells the two apart by their functions.

### Zone Bodycam

- The lens lags behind when the view turns. It takes the turn from `device().cam_dir`, so turning the head moves the
  lens too, as a real camera on the head would. That should look right, but nobody has seen it.
- Its author says it doesn't part the camera from the gun, and players asked for guns that move more freely.
- Players reported a crosshair that stays on; the author's answer is to turn on 3D ballistics. Head Look borrows
  that same setting, so **look at the crosshair when testing the two together**.
- 1,714 downloads a month after it came out, 7.5 of 10 from 18 votes.

### Bodycam Collection

- Recommends asuparabekon's engine, so people will have both.
- It moves guns on the screen. Head Look reads the gun's field of view, not its place, so that should not matter.
- 1,041 downloads, 9 of 10 from 9 votes. Comments speak of a wave of bodycam mods.

## For STALKER 2: Slop yCam

NIG0s' mod on Nexus (number 2746) already joins a bodycam camera with head and eye tracking, by Tobii or
OpenTrack, as add-ons. It had 296 endorsements and 761 posts, so there are people who want this. Its terms allow
no conversion or reuse, so nothing was taken from it but what its page teaches:

- short gaps in the tracking hold the view;
- a pause key and a reset key are a must;
- comfort settings and a level horizon matter;
- leaning with the head reached into walls at high values, because nothing stopped it.

## What people say about bodycam

- For it: it looks real, it is good to film, and guns feel heavy.
- Against it: ["The problem with bodycam shooters"](https://pcgamer.com/games/fps/the-problem-with-bodycam-shooters) (PC Gamer) comes down
  to not being able to aim properly.

## Not read

The videos that people share (YouTube couldn't be read), Discord and Reddit.
