# Head Look

Look around with your head and lean by tilting it, while the gun stays on your aim. For S.T.A.L.K.E.R. Anomaly and GAMMA.

**Version 0.2.0.** Tried in GAMMA with a Tobii Eye Tracker 5 through OpenTrack. Other trackers haven't been tried yet, so
please say how yours does.

[![The demo video: leaning right around a post](docs/media/video.jpg)](https://github.com/devinhorowitz/Head-Look/releases/download/v0.2.0/head-look-0.2.0-demo.mp4)

**[The demo video](https://github.com/devinhorowitz/Head-Look/releases/download/v0.2.0/head-look-0.2.0-demo.mp4)** is three minutes of play, uncut, with each feature named as it happens (193 MB).

| Time | What you see |
|---|---|
| 0:05 | Lean left, then right, by tilting the head |
| 0:58 | Look around while the gun keeps its aim |
| 1:17 | Peek out of a doorway: a small tilt, then a bigger one |
| 1:31 | Lean right while walking |
| 1:49 | Lean left as far as the head tilts |
| 2:22 | Aim where you look: the gun comes to the gaze |
| 2:34 | Look left, right and up |
| 2:57 | Look around with the gun tilted |

## What it does

**Look around with your head**, also while you walk or shoot. The mouse still aims, and shots go where the gun points,
not where you look.

**Aim where you look.** Raise the sights while you look aside, and the gun swings to what you're looking at.

**Lean by tilting your head.** The further you tilt, the further you lean. Q and E work as before, and always win.

**Keep looking around with the gun tilted.** With the second sights up, the view goes on following your head.

**See your head on screen.** The small head moves as yours does, like in a mirror. It's there for videos, and to see
what your tracker sees. One switch hides it.

The keys in the video are another mod, [Hall Effect Keys](https://github.com/devinhorowitz/Hall-Effect-Keys). Head Look
doesn't need it. With both, a lean by the head shows on Q and E.

## What you need

- The [Modded Exes](https://github.com/themrdemonized/xray-monolith) and
  [MCM](https://www.moddb.com/mods/stalker-anomaly/addons/anomaly-mod-configuration-menu). GAMMA has both.
- [OpenTrack](https://github.com/opentrack/opentrack), free, and a tracker that it can read.

| Tracker | Tried in the game |
|---|---|
| Tobii Eye Tracker 5 | yes, version 0.2.0 |

TrackIR, a phone or a webcam should do as well, as long as OpenTrack reads them. Please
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
- **Something goes the wrong way?** Swap it at the end of the options.
- **You lean without meaning to?** Raise **A lean begins at**. It is 12 degrees, and a full lean is 28.
- **Three feels:** *Follow* turns the view all the time, *Glance* only once your head is turned a good way, and *Bodycam*
  is calmer, for the bodycam engines. The mod picks between Follow and Bodycam by itself, or you set your own.

## Good to know

- **It is your head that turns the view, not your eyes**, with an eye tracker too.
- **Without a tracker** the game plays as before.
- **If you turn far**, the gun leaves the screen, because it stays where you aim.
- **What you pick up or talk to** is what you look at. The headlamp stays with your aim.
- **The game's free look** works as before. While you use it, your head doesn't turn the view.
- **While your head is turned**, the mod turns on `g_aimpos`, one of the 3D Ballistics settings, so that shots
  follow the gun, and puts it back when you look ahead. If you play with it on, nothing changes. It is an option.
- **Not tried in the game yet:** grenade launchers under the gun, and the bodycam mods and engines. The mod is made to get along
  with them, but so far that is only tested outside the game.

## How it works

OpenTrack puts your head's position into a piece of memory, and a script reads it there. Five small camera turns
lie over the game's camera, and the script sets their strength for every frame. No DLL, no changed game file, and nothing from
Tobii: this mod is not made or endorsed by them. [How it works](docs/HOW-IT-WORKS.md) has the details, and
[Bodycam mods](docs/BODYCAM.md) how it is meant to get along with those.

## License

[MIT](LICENSE)
