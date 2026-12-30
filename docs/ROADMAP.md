# What could come next

In this order, and only once the list in [Testing](TESTING.md) is through.

1. **Fix what the testing shows**, and set the defaults by feel.
2. **Bodycam, joined up.** On the bodycam engine, one dead zone for the gun and the head, instead of two that add up.
   Its settings can be read with `bodycam.get_float`.
3. **Leaning with the head: Devin's wish, 2026-12-29.** Tilt your head and the character leans, as with Q and E. Better than
   moving the camera ourselves, because the body leans too and the engine keeps the head out of walls. Read in the engine
   at `5bfd2f8` and not run:
   - `level.hold_action(bind_to_dik(key_bindings.kL_LOOKOUT))` in every frame leans as the held key does, unless the toggle
     setting `g_lookout_toggle` is on or free look is (`ActorInput.cpp`).
   - `db.actor:set_actor_lookout_coef(share)` sets how far, so the lean can follow the tilt. It has to be given back like
     `g_aimpos`, or Q and E lean less.
   - `cam_Lookout` in `ActorCameras.cpp` stops the lean at a wall.
   - **Beside Hall Effect Keys** (Devin's own mod, 0.2.0 read), which sets the same coefficient by how deep Q or E is: **a key
     pressed by hand wins.** At its press, give the coefficient back at once, before the first hold, because the other mod
     takes what it finds as the full lean and restores it later. While a key is down, set nothing. Taking over after it: hold
     first, then read the coefficient, because a hold that no finger makes (`key_state`) has the other mod restore it.
     Neither mod has to change for that. A test should run its real `hall_keys.script` beside ours, or a small copy of its rule.
   - Needs a dead zone of its own, since a head tilts a little whenever it turns, and `roll_strength` at 0 beside it.
   - **First:** a full lean tilts the game's own camera by about 11 degrees, and `strengths()` takes it for level. See whether
     the gun stays on the aim with Q or E held and the head turned, and teach the pretend game that tilt.
4. **The headlamp follows the head.** `Torch.cpp` takes the aim, so this needs a change to the engine.
5. **A version inside the engine**, if the scripts turn out not to be smooth or exact enough. It would read the pose right
   before a frame is drawn, draw the gun without the five turns, and shoot along the barrel without `g_aimpos`. Work
   from the `dev` branch of xray-monolith. **Ask Devin before opening a pull request there.**
6. **Trackers without OpenTrack.** One more reader each. A script can't listen to the network, so that way is closed.

## Looking with the eyes

The Eye Tracker 5 also knows where the eyes are, and OpenTrack doesn't pass that on. Tobii's library would, but its
license asks for written permission for a published game mod. So: **nothing from Tobii comes into this repository**,
no library, no header, no sample, and nobody accepts its terms for Devin. Asking Tobii is Devin's decision.

## Before it goes public

Making this repository public, publishing a release and telling other mods' authors are Devin's decisions too. By then:

- the list in Testing is through, and the README says what it was tried with;
- a picture or a short video;
- the name is settled. *Head Look* is the working name.
