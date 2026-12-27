# Head Look

Turn your head and the view turns, while the gun stays on your aim. For S.T.A.L.K.E.R. Anomaly and GAMMA.

**Version 0.1.0, not yet tried in the game.** It has been tested only outside it; [Testing](docs/TESTING.md)
is the list of what to try, in order.

## What it does

- **Look around with your head**, also while you walk, aim from the hip or shoot. The mouse still aims.
- **Shots go where the gun points**, not where you look.
- **The view comes back to the sights** when you aim down them. A slider leaves some of the turn.
- **Three feels:** *Follow* turns the view all the time, *Glance* only once your head is turned a good way,
  and *Bodycam* is calmer, for the bodycam engines. The mod picks between Follow and Bodycam by itself.
- **Without a tracker** the game plays as before.

## What you need

- The [Modded Exes](https://github.com/themrdemonized/xray-monolith) and
  [MCM](https://www.moddb.com/mods/stalker-anomaly/addons/anomaly-mod-configuration-menu). GAMMA has both.
- [OpenTrack](https://github.com/opentrack/opentrack), free, and a tracker that it can read. The mod is made with
  the Tobii Eye Tracker 5 in mind; TrackIR or a webcam should do as well.

## Installing

1. Install the ZIP in Mod Organizer like any other mod, and turn it on.
2. In OpenTrack, choose your tracker as the input and **freetrack 2.0 Enhanced** as the output, and press Start.
3. Start the game. The options are under Mod Configuration, Head Look.

To see it without a tracker, turn on **Pretend head** in the options.

## Good to know

- **It is your head that turns the view, not your eyes.** The Eye Tracker 5 sees both, but Tobii's terms ask
  for its permission before a published mod may use the eyes.
- **Set a center key** and press it while you look straight at the screen if ahead isn't quite ahead.
- **The game's free look** works as before. While you use it, your head doesn't turn the view.
- **While your head is turned**, the mod turns on `g_aimpos`, one of the 3D Ballistics settings, so that shots
  follow the gun, and puts it back when you look ahead. If you play with it on, nothing changes. It is an option.
- **If you turn far**, the gun leaves the screen, because it stays where you aim.
- **What you pick up or talk to** is what you look at. The headlamp stays with your aim.

## How it works

OpenTrack puts your head's position into a piece of memory, and a script reads it there. Five small camera turns
lie over the game's camera, and the script sets their strength for every frame. No DLL, no changed game file,
nothing from Tobii. [How it works](docs/HOW-IT-WORKS.md) has the details, and [Bodycam mods](docs/BODYCAM.md) how
it gets along with those.

## License

[MIT](LICENSE)
