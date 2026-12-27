# What could come next

In this order, and only once the list in [Testing](TESTING.md) is through.

1. **Fix what the testing shows**, and set the defaults by feel.
2. **Bodycam, joined up.** On the bodycam engine, one dead zone for the gun and the head, instead of two that add up.
   Its settings can be read with `bodycam.get_float`.
3. **Leaning with the head.** The camera's animations can also move it, and their strength works on that too. The reader
   already has `x`, `y` and `z`, but their directions are unchecked. It needs a ray to the side, so that the head stays
   out of walls: the STALKER 2 mod learned that the hard way.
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
