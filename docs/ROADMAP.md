# What could come next

In this order, and only once the list in [Testing](TESTING.md) is through.

1. **Fix what the testing shows**, and set the defaults by feel.
2. **Bodycam, joined up.** On the bodycam engine, one dead zone for the gun and the head, instead of two that add up.
   Its settings can be read with `bodycam.get_float`.
3. **Leaning with the head:** done, `head_look_lean.script`. Left: play it, and set where it begins and ends by that.
4. **The headlamp follows the head:** done, `head_look_lamp.script`, without a change to the engine, and tried in the game.
5. **Leaning in to zoom and shifting to step:** built (1.0.0), `head_look_zoom.script` and `head_look_step.script`. Left: play it.
   Only the engine could steer a little while the player walks forward: a script has eight directions.
6. **A version inside the engine**, if the scripts turn out not to be smooth or exact enough. It would read the pose right
   before a frame is drawn, draw the gun without the five turns, and shoot along the barrel without `g_aimpos`. Work
   from the `dev` branch of xray-monolith. **Ask Devin before opening a pull request there.**
7. **Trackers without OpenTrack.** One more reader each. A script can't listen to the network, so that way is closed.

## Looking with the eyes

The Eye Tracker 5 also knows where the eyes are, and OpenTrack doesn't pass that on. Tobii's library would, but its
license asks for written permission for a published game mod. So: **nothing from Tobii comes into this repository**,
no library, no header, no sample, and nobody accepts its terms for Devin. Asking Tobii is Devin's decision.

## Before it goes public

Making this repository public, publishing a release and telling other mods' authors are Devin's decisions too. By then:

- the list in Testing is through, and the README says what it was tried with;
- a picture or a short video: done, an uncut video with the release;
- the name is settled. *Head Look* is the working name.
