# Head Look

Look around with your head, lean by tilting it, and move in your chair to zoom or step out of cover, while the gun stays on your aim. For S.T.A.L.K.E.R. Anomaly and GAMMA.

**This isn't VR.** There is no headset: you play on your normal screen, with your mouse and keyboard. A small tracker on
your desk, or just a webcam, sees how you turn, tilt and move your head, and the game follows. It adds to how you already play.

**Version 1.0.0.** Tried in GAMMA with a Tobii Eye Tracker 5 and with a webcam, both through OpenTrack. If you have another
tracker, please say how it does.

https://github.com/user-attachments/assets/0305ff5b-b743-48dd-9ed4-dd3c5a09caae

Look first, tilt to lean, two lights, inspect. A script moves the head and the aim here; for real play, see
[the longer video](#see-it). Music: Red Forest, from the G.A.M.M.A. soundtrack.

[What it does](#what-it-does) · [See it](#see-it) · [Installing](#installing) · [Setting it up](#setting-it-up) · [Limited movement](#if-your-hands-or-arms-are-limited)

## What it does

**Look around with your head**, also while you walk or shoot. The mouse still aims, and shots go where the gun points,
not where you look.

**Aim where you look.** Raise the sights while you look aside, and the gun swings to what you're looking at.

**Lean by tilting your head.** The further you tilt, the further you lean. Q and E work as before, and win over your head. A sprint wins over any lean.

**Lean in to zoom, lean back to see more.** Move toward the screen and the view comes closer, with the gun and its sights. Lean back
in your chair and it widens a little. It works with iron sights and scopes too.

**Sit up or sink down**, and your eyes in the game go up or down by a few centimeters.

**Step out of cover with your body.** Shift to the side and the player takes half a step that way. Come back, and you are behind the
same corner again. It goes together with a lean. This one is off until you turn it on.

**Keep looking around with the gun tilted.** With the second sights up, the view goes on following your head.

**See your head on screen.** The small head turns, tilts and moves as yours does, like in a mirror. It's there for videos, and to see
what your tracker sees. One switch hides it.

The keys in the video are another mod, [Hall Effect Keys](https://github.com/devinhorowitz/Hall-Effect-Keys). Head Look
doesn't need it. With both, a lean by the head shows on Q and E.

## See it

Three minutes of play, uncut, in nine parts. Each feature is named as it happens. The whole video in one file, and sharper, is [here](https://github.com/devinhorowitz/Head-Look/releases/download/v0.2.0/head-look-0.2.0-demo.mp4) (193 MB).

**1. Lean left, then right, by tilting your head**

https://github.com/user-attachments/assets/4750a181-0b51-4769-ae73-10ebbf3df8b0

**2. Lean right around a corner**

https://github.com/user-attachments/assets/5a6ad735-dcbb-4be6-8df4-78ae104d752e

**3. Look around while the gun keeps its aim**

https://github.com/user-attachments/assets/37d289f8-b7ed-40f9-91eb-5b9687ddd6c4

**4. Peek out of a doorway, then lean right while walking**

https://github.com/user-attachments/assets/6371591a-52d6-4344-a6bb-9ebabd107c9f

**5. Lean left, as far as you tilt**

https://github.com/user-attachments/assets/5e3953b7-65a7-40a4-9730-b98481e6ad7c

**6. Look around with a scoped rifle**

https://github.com/user-attachments/assets/0e1a1ccf-be41-4770-937a-3304a01b3291

**7. Aim where you look: the gun comes to your gaze**

https://github.com/user-attachments/assets/93cfc45f-5a29-44a6-8b72-ca76abf25069

**8. Look left, right and up, also while you handle the gun**

https://github.com/user-attachments/assets/247d6791-9456-43d9-a5d8-aaf47e1c35f6

**9. Look around with the gun tilted**

https://github.com/user-attachments/assets/09c3ff3e-feb5-41ce-b3eb-3f0643cf3943

## What you need

- The [Modded Exes](https://github.com/themrdemonized/xray-monolith) and
  [MCM](https://www.moddb.com/mods/stalker-anomaly/addons/anomaly-mod-configuration-menu). GAMMA has both.
- [OpenTrack](https://github.com/opentrack/opentrack), free, and a tracker that it can read.

| Tracker | Tried in the game |
|---|---|
| Tobii Eye Tracker 5 | yes, version 0.3.1 and test versions of 1.0.0 |
| Webcam: Eternico ET206, 60 pictures a second | yes, version 0.2.0, reported by a player |
| Webcam: Angetube 862Pro, with LookPilot Facecam | yes, version 0.2.0, reported by a player |

Other webcams, TrackIR or a phone should do as well, as long as OpenTrack reads them. Please
[send a tracker report](https://github.com/devinhorowitz/Head-Look/issues/new?template=tracker.yml), whatever the result.

## Installing

1. Download the ZIP of the [latest release](https://github.com/devinhorowitz/Head-Look/releases/latest), install it in Mod
   Organizer like any other mod, and turn it on.
2. In OpenTrack, choose your tracker as the input and **freetrack 2.0 Enhanced** as the output, and press Start.
3. Start the game and load a save. Sit as you normally do and look straight at the screen.

The options are under Mod Configuration, Head Look, in English and Russian. No tracker at hand? Turn on **Pretend head** there.

## Setting it up

- **Set a center key** and press it whenever straight ahead isn't quite straight ahead.
- **It feels slow?** OpenTrack smooths the movement too, and that adds up. With the Eye Tracker 5, turning OpenTrack's
  rotation smoothing down from 1.5 to 0.3 degrees took the delay it adds from about 120 to about 20 milliseconds.
- **It shakes, or it still feels slow?** [Tuning the smoothing](docs/TUNING.md) shows step by step how to find what suits
  your tracker, light and seat.
- **Something goes the wrong way?** Swap it at the end of the options.
- **You lean without meaning to?** Raise **A lean begins at**. It is 10 degrees, and a full lean is 20.
- **The view zooms while you just sit there?** Press the center key: it also tells the mod how you sit now.
- **Three feels:** *Follow* turns the view all the time, *Glance* only once your head is turned a good way, and *Bodycam*
  is calmer, for the bodycam engines. The mod picks between Follow and Bodycam by itself, or you set your own.

## If your hands or arms are limited

Looking around, leaning, zooming and stepping out of cover normally take a mouse, keys and fingers. Here your head and upper body
do them, with nothing new to press or to memorize. You can turn each one off by itself.

- **Small movements can be enough.** Choose the feel *My own* and raise the strengths. With the sliders at their most sensitive,
  turning your head 10 degrees turns the view by about 50, a tilt of 5 degrees is a full lean, and 5 cm toward the screen is all
  of the zoom. The options say where each one begins and ends.
- **If your head shakes**, raise **Smoothing** and **A lean begins at**. That softens a tremor, but doesn't remove it: in a test
  with a made-up one, less than half of the shaking was left at best.
- **Spare your neck.** Many small tilts add up over an evening. Q and E lean too, also without holding them if you turn on
  **Toggle Leaning Mode** in the game's control options (tilting your head then no longer leans). A break helps, and if something hurts, stop and turn
  that movement off. [What is known about it](docs/ACCESSIBILITY.md#over-an-evening) is less than we would like.
- **It doesn't replace everything.** Walking, aiming, shooting and the menus still need a mouse and keyboard, or whatever you use in
  their place.

[Limits, and where they come from](docs/ACCESSIBILITY.md) compares the options with published guidelines for games, headsets and posture.
These numbers are from tests outside the game, and nobody who plays this way has tried it yet. If you do,
[please say what works and what doesn't](https://github.com/devinhorowitz/Head-Look/issues).

## Good to know

- **It is your head that turns the view, not your eyes**, with an eye tracker too.
- **It doesn't work with VR headsets**, and nobody has tried it with the game's VR mods.
- **Without a tracker** the game plays as before. From 0.3.0 on, it tells you when no tracking data comes in, in the game
  and at the top of the options.
- **If you turn far**, the gun leaves the screen, because it stays where you aim.
- **You look less far down and to the left** with something in your hands (from 0.3.0 on), because the game's arms end there.
  If your field of view hides that anyway, allow more under **Your arms** in the options, or turn it off.
- **While you run**, tilting your head doesn't lean you (from 0.3.0 on), because the game would slow you to a walk. Q and E still do.
- **A sprint wins over a lean** (from 0.3.1 on), by your head or by Q and E. After it, the lean comes back if you still hold it.
- **What you pick up or talk to** is what you look at.
- **Your headlamp shines where you look** (from 0.3.0 on). A flashlight in your hand, and a light or laser on your gun, point
  where you aim. So you can light two places at once. It is an option.
- **The game's free look** works as before. While you use it, your head doesn't turn the view.
- **While your head is turned**, the mod turns on `g_aimpos`, one of the 3D Ballistics settings, so that shots
  follow the gun, and puts it back when you look ahead. If you play with it on, nothing changes. It is an option.
- **Not tried in the game yet:** grenade launchers under the gun, lasers, and most bodycam mods. The engine of Bodycam 0.4.2 has had
  one short session of play. The mod is made to get along with all of them.

## How it works

OpenTrack puts your head's position into a piece of memory, and a script reads it there. Five small camera turns
and two small shifts lie over the game's camera, and the script sets their strength for every frame. No DLL, no changed game file, and nothing from
Tobii: this mod is not made or endorsed by them. [How it works](docs/HOW-IT-WORKS.md) has the details, and
[Bodycam mods](docs/BODYCAM.md) how it is meant to get along with those.

## License

[MIT](LICENSE)
