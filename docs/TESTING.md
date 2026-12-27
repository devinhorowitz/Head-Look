# Testing in the game

In this order: each step rests on the one before. Write down what you see, with a copy of the log's `[Head Look]`
lines. Start with a save in a quiet, open place, a rifle and a pistol, and **no bodycam engine**.

Before the first run, write down what `g_aimpos` is: type it in the console, or look in `appdata/user.ltx`.

## Reading the values

Turn on **Show the values on screen**. Two lines:

    Head Look: OpenTrack, 33 changes a second, head R12 U3 0
    view R16 0 0, aim D4, gun x2.27, shots at the gun (borrowed)

| Part | Meaning |
|---|---|
| `OpenTrack` / `the pretend head` / `no tracker` | Where the head's pose comes from |
| `changes a second` | How often it really changes. An Eye Tracker 5 gives about 33 |
| `head`, `view` | Degrees: L/R left and right, U/D up and down, l/r tilt |
| `aim` | How far up or down the gun points. **It must not move while only the head does** |
| `gun x` | How much further the gun would move than the view without the correction |
| `shots` | `at the gun (borrowed)` while the head is turned; `as set in the game` otherwise |
| instead of `view` | Why it is at rest: `off`, `no pose`, `paused`, `menu`, `talking`, `vehicle`, `third person`, `free look`, `asked by ...` |

The log (`appdata/logs/xray_*.log`) gets the same once a second, and these lines:

- `[Head Look 0.1.0] ready: ...` shows the engine, the feel and the number of readers. **It should say 2 ways to read a head.**
- `poses from ...` and `no more poses from ...` as a tracker comes and goes.
- `![Head Look 0.1.0] switched off after an error: ...` means the mod is off until the next load. Fix that first.

## 1. It does no harm

- [ ] The game starts without a new error, and the `ready` line is in the log.
- [ ] No tracker, everything at its defaults: walking, aiming, shooting and reloading are as before.
- [ ] The options page is complete, nothing runs off the screen, in English and Russian.

## 2. The view turns (no tracker needed)

Turn on **Pretend head** and the values. It looks right, left, up and down in a round of 15 seconds.

- [ ] **The view turns the way the readout says**, right for R and up for U.
- [ ] The gun stays on the same point of the world. Aim at a post or a door handle and watch the muzzle.
- [ ] `aim` stays the same while only the head moves.
- [ ] The mouse still turns you as always, and W walks where the gun points.
- [ ] Aim steeply up, then steeply down: the turn stays smooth, and nothing flips.
- [ ] It moves evenly, without steps. If it steps, note the frame rate.
- [ ] Two lines in the readout, not one with `\n` in it.

If the gun doesn't stay: note the gun, your `fov` and `hud_fov`, and `gun x`. That number is the first suspect.

## 3. The shots

- [ ] From the hip, head turned: holes are where the gun points, not in the middle of the screen. Try a wall at
      5 and at 50 meters.
- [ ] The crosshair while the head turns: where is it, and does it jump when the turn begins and ends?
- [ ] Look ahead: `g_aimpos` is what it was. The same after opening the menu with the head turned, after dying,
      after loading a save and after quitting with the head turned.
- [ ] With `g_aimpos on` of your own: it is still on after all of these.
- [ ] Knife, grenade, bolt and detector.

## 4. Aiming down the sights

- [ ] The view goes back to the sights before the shot matters. Iron sights, a red dot, a 3D scope.
- [ ] **Left while aiming** at 30: is a scope still usable?
- [ ] Close to a wall, where the game changes the gun's field of view: does the gun drift?

## 5. When the view should rest

- [ ] Inventory, PDA, talking, a vehicle, third person, free look: it goes back smoothly, and the readout says why.
- [ ] Climbing a ladder, sleeping, a cutscene, an emission.
- [ ] Load another level: it works there too.

## 6. OpenTrack without a tracker

`python tools/fake_tracker.py` in Windows' own console, **Pretend head** off, OpenTrack closed. (First
`python tools/test_windows.py`, which tries the same without the game.)

- [ ] The readout says OpenTrack, and the view follows as in step 2.
- [ ] `--move drop`: a second's gap holds the view, three seconds let it go back.
- [ ] `--move jitter`: the view is still.

## 7. The Eye Tracker 5

In OpenTrack: input Tobii, output **freetrack 2.0 Enhanced**, Start. Its filter low at first, because both smooth.

- [ ] OpenTrack's own picture moves with your head. If not, the trouble is before the mod; close Tobii Game Hub
      and try again.
- [ ] **Left, right, up, down and tilt all go the right way.** The tilt is the least sure. If one is wrong, swap
      it in the options and write it down: the sign then has to be changed in `head_look_freetrack.script`.
- [ ] `changes a second`: about 33?
- [ ] The delay: turn your head quickly. Compare Smoothing at 0, 40 and 80.
- [ ] The center key. Then look away from the tracker and back: does the view jump?
- [ ] Play for half an hour. Eyes tired, queasy, annoyed? Follow or Glance? Which strength and dead zone?

The defaults are guesses. What feels right here should replace them.

## 8. With the bodycam mods

One at a time, then together. docs/BODYCAM.md says what to expect of each.

- [ ] Zone Bodycam: the lens while the head turns, the crosshair, the markers.
- [ ] Bodycam Collection.
- [ ] The bodycam engine: the `ready` line says `bodycam engine, camera classic` (or `reference`) and `feel bodycam`.
- [ ] There, steps 2 to 4 again. **Does the gun still point where the shots go?**
- [ ] Its Classic and its Reference mode, and its Disabled preset, where the feel should be `follow`.
