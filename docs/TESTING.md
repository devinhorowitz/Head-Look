# Testing in the game

In this order: each step rests on the one before. Write down what you see, with a copy of the log's `[Head Look]`
lines. Start with a save in a quiet, open place, a rifle and a pistol, and **no bodycam engine**.

Before the first run, write down what `g_aimpos` is: type it in the console, or look in `appdata/user.ltx`.

**Devin's PC, 2026-12-29, before the first run** (from `user.ltx`, the log and Mod Organizer):

- `g_aimpos on`, so the mod has nothing to borrow: `shots` should say `as set in the game` even with the head turned.
- `fov 80`, `hud_fov 0.65`: `gun x` should be about 1.65 for a gun without a `hud_fov` of its own.
- Modded Exes 2026.12.21. The profile `G.A.M.M.A` has the bodycam mods off: use it for steps 1 to 7. The profile
  `Bodycam` has them on, for step 8.

## Reading the values

Turn on **Show the values on screen**. One line, in two halves:

    Head Look: OpenTrack, 33 changes a second, head R12 U3 0 | view R16 0 0, aim D4, gun x2.27, shots at the gun (borrowed)

| Part | Meaning |
|---|---|
| `OpenTrack` / `the pretend head` / `no tracker` | Where the head's pose comes from |
| `changes a second` | How often it really changes. An Eye Tracker 5 gives about 33 |
| `head`, `view` | Degrees: L/R left and right, U/D up and down, l/r tilt |
| `aim` | How far up or down the gun points. **It must not move while only the head does** |
| `gun x` | How much further the gun would move than the view without the correction. It depends on `fov`, `hud_fov` and the gun: 2.27 is for 75 and 0.45 |
| `shots` | `at the gun (borrowed)` while the head is turned and `g_aimpos` was off; `as set in the game` otherwise, also if it was on already |
| instead of `view` | `at rest` when there is nothing to turn, or why it may not: `off`, `no pose`, `paused`, `menu`, `talking`, `vehicle`, `third person`, `free look`, `asked by ...` |

The log (`appdata/logs/xray_*.log`) gets the same once a second, and these lines:

- `[Head Look 0.3.1] ready: ...` shows the engine, the feel and the number of readers. **It should say 2 ways to read a head.**
- `poses from ...` and `no more poses from ...` as a tracker comes and goes.
- `![Head Look 0.3.1] switched off after an error: ...` means the mod is off until the next load. Fix that first.

## 1. It does no harm

- [ ] The game starts without a new error, and the `ready` line is in the log.
- [ ] No tracker, everything at its defaults: walking, aiming, shooting and reloading are as before.
- [ ] With OpenTrack closed: after 5 seconds a message says that no tracking data comes in, the head on screen is gray and
  says so too, and the options page has a red line at the top. With OpenTrack started, the line is green and the rest is gone.
- [ ] The options page is complete, nothing runs off the screen, in English and Russian.

## 2. The view turns (no tracker needed)

Turn on **Pretend head** and the values. It looks right, left, up and down in a round of 15 seconds.

- [x] **The view turns the way the readout says**, right for R and up for U.
      Devin, 2026-12-29: all the right way.
- [x] The gun stays on the same point of the world. Aim at a post or a door handle and watch the muzzle.
- [x] `aim` stays the same while only the head moves.
      Devin, 2026-12-29: the view turns and the gun stays. In the log over 67 seconds, `view` reached R38 and L38 as
      worked out beforehand, `aim` held at U3 to U4 through several rounds, `gun x1.65`, no errors.
- [ ] The mouse still turns you as always, and W walks where the gun points.
- [x] Look aside and raise the sights: the view stands still and the gun comes to it. Lower them and turn your head back:
      the view stays on the target.
      Devin, 2026-12-29: works; the swing was made gentler afterwards, and a recording shows it with a scope.
- [ ] The same with the second sights (`aiming with the gun tilted` in the readout): the view goes on following the head,
      and shots land where the gun points.
- [ ] Hold Q, then E, while the head is turned: the gun stays on the aim, and the view doesn't go up or down.
- [ ] Tilt your head left and right: the player leans that way, further the more you tilt, and a wall stops it. Sitting,
      turning and looking down don't lean. Then Q and E lean as far as ever, lightly pressed ones less.
- [x] The head on screen turns, nods and tilts as you do, to the same side, without gaps or flicker, and goes away with a
      menu. Watch the frame rate with it on and off.
      Devin, 2026-12-29: it matches, and a recording shows no gaps. The frame rate wasn't compared.
- [x] With Hall Effect Keys: tilt your head, and Q or E fills up in its picture, to the upper mark at a full lean.
      Devin, 2026-12-29: in a recording, on both sides.
- [ ] Turn your head while the main menu is open, then close it: the view turns there quickly, without a jump. (0.3.0)
- [x] Lean with your head, walk forward and press the sprint key: you straighten up and sprint. Stop the sprint with your head
      still tilted: the lean is back. The same with Q held, and with a sprint key that is held (`g_sprint_toggle off`). (0.3.1)
      Tried 2026-12-30 with the sprint key that toggles: works well. The held one is only tested outside the game.
- [ ] Look round a corner, leaning and turned, and raise the sights: the gun goes to what you look at.
- [x] Aim steeply up, then steeply down: the turn stays smooth, and nothing flips. (2026-12-30)
- [x] It moves evenly, without steps. If it steps, note the frame rate.
- [x] The readout is one line with ` | ` in the middle, and no `\n`. (2026-12-29: it had a `\n`, because the game's
      message field can't break a line. Fixed.)

If the gun doesn't stay: note the gun, your `fov` and `hud_fov`, and `gun x`. That number is the first suspect.

- [x] **The arms.** With a gun in hand, look left and down: no open end of a sleeve shows, and the view slows down gently.
      (2026-12-30: right, nothing unrendered to be seen. The video has a pistol.)
- [ ] The same with a rifle and with another outfit. Empty hands: the view goes further, without a jerk as the gun comes out.
- [x] **The headlamp.** In the dark, with the headlamp on, turn your head: its light goes where you look, and there is one beam,
      not two. (2026-12-30: it does. In the video the beam stays in the middle of the view while the gun is off to either side,
      and it doesn't flicker when the lamp's own light is hidden again.)
- [x] It is as bright and wide as with the option off. (2026-12-30, measured in pictures of a wall 29 m away.)
- [x] With a flashlight in the hand, and with a light or laser on the gun: those stay with the gun, so you light two places.
      (2026-12-30, by a test script with a pretend head: with the view turned 32 degrees, the flashlight's beam was still within a
      degree of the aim, and the headlamp's went with the view. The light built into a BRN-180 stayed on the aim too. The same on
      Bodycam 0.4.2, with 16 degrees. No laser was tried.)
- [x] Switch the headlamp off and on, and look from outside: never two beams, never none. While lamps flicker, it flickers as ever.
      (2026-12-30, by the same script. The flickering was switched on by hand, without an emission.)
- [ ] Turn OpenTrack off and on, load a save with the lamp on, and the lamp in a real emission.

## 3. The shots

If your own `g_aimpos` is on, the borrowing is never tried. So go through this step twice: with it on, then with
`g_aimpos off` typed in the console. Put your own setting back at the end. With 3DSS for GAMMA, **don't open the main menu in
between**: `ubgl_no_3db.script` puts its saved `g_aimpos` back each time. While the head is turned, the console says `on`,
because the mod has borrowed it.

- [x] From the hip, head turned: holes are where the gun points, not in the middle of the screen. Try a wall at
      5 and at 50 meters.
      Devin, 2026-12-29, with `g_aimpos on`: at the gun. With it off, too: the log shows it
      borrowed while the view was turned and given back each time.
- [ ] A grenade launcher under the gun, head turned: `shots as set in the game`, and `g_aimpos` is what it was afterwards.
- [x] The crosshair while the head turns: where is it, and does it jump when the turn begins and ends?
      Devin, 2026-12-29: nothing seemed off.
- [ ] Look ahead: `g_aimpos` is what it was. The same after opening the menu with the head turned, after dying,
      after loading a save and after quitting with the head turned.
- [ ] With `g_aimpos on` of your own: it is still on after all of these.
- [ ] Knife, grenade, bolt and detector.

## 4. Aiming down the sights

- [x] The view goes back to the sights before the shot matters. Iron sights, a red dot, a 3D scope.
      Devin, 2026-12-29: quickly, with a scope or sights.
- [ ] **Left while aiming** at 30: is a scope still usable?
- [x] Close to a wall, where the game changes the gun's field of view: does the gun drift?
      Devin, 2026-12-29: nothing seemed off.

## 5. When the view should rest

- [ ] Inventory, PDA, talking, a vehicle, third person, free look: it goes back smoothly, and the readout says why.
      2026-12-29: nothing seemed off. The log shows `menu`; the others are not in it yet.
- [ ] Climbing a ladder, sleeping, a cutscene, an emission.
- [ ] Load another level: it works there too.

## 6. OpenTrack without a tracker

`python tools/fake_tracker.py` in Windows' own console, **Pretend head** off, OpenTrack closed. (First
`python tools/test_windows.py`, which tries the same without the game.)

- [ ] The readout says OpenTrack, and the view follows as in step 2.
- [ ] `--move drop`: a second's gap holds the view, three seconds let it go back.
- [ ] `--move jitter`: the view is still.

## 7. The Eye Tracker 5

A webcam works too: a player reported on 2026-12-30 that an Eternico ET206 at 60 pictures a second did "without a hitch".

In OpenTrack: input Tobii, output **freetrack 2.0 Enhanced**, Start. Its filter low at first, because both smooth: with Devin's
Eye Tracker 5, OpenTrack's usual 1.5 degrees of rotation smoothing added about 120 ms and 0.3 added about 20.

- [x] OpenTrack's own picture moves with your head. If not, the trouble is before the mod; close Tobii Game Hub
      and try again.
      Devin, 2026-12-29: yes.
- [x] **Left, right, up, down and tilt all go the right way.** The tilt is the least sure. If one is wrong, swap
      it in the options and write it down: the sign then has to be changed in `head_look_freetrack.script`.
      Devin, 2026-12-29: all right, after turning on a mirror setting.
- [x] `changes a second`: about 33?
      Devin, 2026-12-29: a reading every 31 ms or so.
- [ ] The delay: turn your head quickly. Compare Smoothing at 0, 40 and 80.
- [ ] The center key. Then look away from the tracker and back: does the view jump?
- [ ] Play for half an hour. Eyes tired, queasy, annoyed? Follow or Glance? Which strength and soft center?

The defaults are guesses. What feels right here should replace them.

## 8. With the bodycam mods

One at a time, then together. docs/BODYCAM.md says what to expect of each.

- [ ] Zone Bodycam: the lens while the head turns, the crosshair, the markers.
- [ ] Bodycam Collection.
- [x] The bodycam engine: the `ready` line says `bodycam engine, camera classic` (or `reference`) and `feel bodycam`.
      Devin played ten minutes on Bodycam 0.4.2 with 0.3.1 on 2026-12-30: works as expected. The bodycam effect and Head Look
      together felt a bit strong, so Bodycam's own mouse smoothing went from 33.4 to 45 ms. Nothing changed in Head Look.
- [ ] There, raise the sights while you look aside: the picture stands still. (2026-12-30, in a run by a test script: it swung
      by up to 8 degrees, and by less than one with the engine's queue. The mod uses that now; this version hasn't run yet.)
- [ ] There, steps 2 to 4 again. **Does the gun still point where the shots go?**
- [ ] Its Classic and its Reference mode, and its Disabled preset, where the feel should be `follow`.
