# For Claude Code

A head tracking add-on for S.T.A.L.K.E.R. Anomaly and GAMMA. Devin has a **Tobii Eye Tracker 5** and wants to look
around with it, ideally together with the bodycam mods. It has been tried in GAMMA since 2026-12-29: looking, aiming and
leaning work. Of the bodycam mods, only the engine of Bodycam 0.4.2 has been tried, for ten minutes. Your job is to try the rest, fix it and tune it.

## Start here

1. Pull, then `python tools/build.py` (needs Python 3 and `pip install lupa`). Every test should pass. On Windows
   `test_windows.py` also tries the real shared memory; it passed on Devin's Windows 11 on 2026-12-29. Close OpenTrack first.
2. Close the game and Mod Organizer, then `python tools/build.py --install "<Mod Organizer's mods folder>"`. In Mod
   Organizer, refresh, turn on **Head Look** and put it low in the list.
3. Go through [docs/TESTING.md](docs/TESTING.md) from the top, with Devin at the game. **Step 2, the pretend head, comes
   before OpenTrack**: it shows whether the view turns and the gun stays, without a tracker that could be to blame.
4. Tick the boxes as you go, and note under them what you saw.

## What is sure and what isn't

| | |
|---|---|
| **Checked by running it** | The turning math against numbers from the engine's own matrix code. The settings, keys and states in a pretend game. OpenTrack's memory layout, and reading it through real Windows calls, under Wine and on Windows 11 (with `fake_tracker.py`, not OpenTrack itself) |
| **Read in the engine's code, not run** | That the turns can be set in every frame, that the gun follows only two of them, that `g_aimpos` sends shots along the barrel, that the bodycam engine adds its movement on top |
| **Guesses** | The feels and all defaults. The direction of the tilt. How the crosshair, scopes and guns close to a wall behave. How much delay there is |

## Known risks

- **`g_aimpos` is borrowed.** The crosshair may change its look while the head is turned. If the game crashes in that
  moment, the setting is lost only if the game had saved its settings just then, which it does from its menu.
- **Scopes**, above all 3D ones, if some of the turn is left while aiming (off by default).
- **The gun's field of view** may differ from what `gun_fov` works out: with some guns, in some modpacks, near walls with `g_nearwall_trace 1`.
  Then the gun drifts from the aim while the head turns. Compare with `CHudItem::GetBaseHudFov` in the engine.
- **The height moves the camera itself** by up to 6 cm (`head_look_rise.script`). Read in the engine's code and tried in the pretend game. If a
  sight is off or something near clips while sitting up, look there first.
- **Two smoothings**, OpenTrack's and ours, add up to delay.
- **A turn over about 40 degrees** takes the gun off the screen. That is right, but may feel odd.

## Where things are

- [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md): the scripts, the turn, and why it isn't free look. Read it before you change
  `head_look_camera.script` or `head_look_math.script`.
- [docs/BODYCAM.md](docs/BODYCAM.md): what the bodycam mods do, with sources.
- [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md): the published guidelines behind the ends of the sliders. Read it before you change one.
- [docs/ROADMAP.md](docs/ROADMAP.md): what could come next.
- [docs/BEAM.md](docs/BEAM.md): a plan for looking with the eyes, through Beam Eye Tracker. Not built, and not to be built
  before Devin says so.
- `tools/pretend_game.lua` is the game as the tests see it, `tools/fake_tracker.py` a pretend OpenTrack.
- `python tools/mutants.py` breaks the mod in over 130 ways and sees whether the tests notice. Run it after
  changing tests or the core.
- `python tools/test_random.py 1000 5000` plays a thousand random games, from number 5000 on, and checks every frame. The
  build plays the first eighty. A problem names its game, so it can be played again.
- `.github/workflows/tests.yml` runs all of this on GitHub after every push, with random games that are new each time.
- `tools/engine/numbers.json` comes from the engine's own code; `engine_check.cpp` and `make_numbers.py` beside it say how.
- `gamedata/anims/head_look/*.anm` are written by `tools/make_turns.py`. Don't edit them by hand.

## Rules

- When the game shows that the pretend game is wrong, fix the pretend game first, so that the test fails, then the mod.
- An error of ours must never reach the game: callbacks go through `guarded`.
- `gamedata/configs/text` is in windows-1251. Keep both languages in step.
- Whatever depends on another mod belongs in `head_look_compat.script`.
- Write our own code. The bodycam mods' licenses don't allow copying, apart from Bodycam Collection.
- **Nothing from Tobii in here**: no library, header or sample. docs/ROADMAP.md says why.
- **Nothing from Eyeware's Beam SDK in here** either: no library, header, sample or wrapper. docs/BEAM.md says why.
- **Ask Devin first** before making this repository public, publishing a release, writing to other authors or Tobii, or
  opening pull requests or issues in other people's repositories.
- A change that players notice goes into CHANGELOG.md, and `VERSION` in `head_look.script` has to be there.
