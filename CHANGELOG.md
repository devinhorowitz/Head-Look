# Changelog

## 0.3.1 — 2026-12-30

- **A sprint wins over a lean.** Press the sprint key while you lean and run forward: the lean gives way and you sprint. After
  the sprint the lean comes back, if your head is still tilted or Q or E is still down. It used to be the other way around: in
  a lean, the game took no notice of the sprint key. It works with a sprint key you hold and with one you tap
  (`g_sprint_toggle`), but not with lean keys that toggle, nor with **Tilt your head to lean** off. A lean key you press
  during the sprint ends it, as ever.

## 0.3.0 — 2026-12-30

Found outside the game, by thousands of games of random play and by the tests of Hall Effect Keys.

- **It tells you when no tracking data comes in**, from OpenTrack or any other program that sends it the same way: with a
  message in the game, on the gray head for as long as it lasts, and at the top of the options page, also in the main menu.
- **Your headlamp shines where you look**, as a lamp on your forehead does. A flashlight in your hand, and a light or laser
  on your gun, still point where you aim, so you have two lights to point two ways. It is on by default, under **Lights** in
  the options. While electricity in the air makes lamps flicker, the headlamp points where you aim, as before.
- **You no longer see where your arms end.** With something in your hands, the view turns less far down and to the left,
  where the open end of a sleeve could show. It slows down gently, without a stop. It is on by default, and you can set
  both limits, or turn it off, under **Your arms** in the options.
- **On the bodycam engine, the picture stands still while you raise the sights** and the gun comes to your gaze. It used to
  swing by some degrees. There the mod also goes by the engine's own word for how far you lean.
- **A tilted head no longer stops a run.** The game never runs in a lean, so while you run, your head doesn't begin one. It
  does when you stop, walk, crouch or aim, and a lean that is there goes on as you walk off. Q and E lean as ever.
- **A lean by the head ends gently.** At its end the body used to kick outward for a moment, by a few degrees.
- **Second lean keys work.** If you gave a lean another key, pressing that one against your head stopped every lean.
- **With lean keys that toggle** (`g_lookout_toggle`), your head no longer makes their lean smaller. It can't lean by itself
  there: the game doesn't let a script hold such a key.
- **From a lean key to your head without a break:** let go of Q or E while your head is tilted the same way, and you
  no longer straighten up for a moment.
- **No more flicker with older Modded Exes.** Where the game can't tell the mod how far up you aim, leaning with your head
  turned could throw the view from side to side in every frame. At a low frame rate it could also lose track of the aim.
- **No snap when you raise and lower the sights quickly** while your head comes back: the view now eases to the aim.
- **No picture upside down.** It could flip when you looked nearly straight up or down with your head turned far and
  tilted, and **Strength, tilting** set high. With older Modded Exes, the view could keep shaking after that.
- **The view no longer jumps after the game's menu or a stutter.** It used to be where your head had gone in a single frame.
  Now it turns there quickly.
- **Loading a save in the middle of a scene** in which another mod holds the view no longer leaves it held.

## 0.2.0 — 2026-12-29

The first release. Tried in GAMMA with a Tobii Eye Tracker 5.

- **Your head on screen:** a head that turns, nods and tilts as yours does, with its three axes, for videos and to see what
  the tracker sees. It works like a mirror, and is gray while no tracker sees you. Its place and size are options.
- **Head leans on the keys of Hall Effect Keys:** that mod's picture shows a lean by the head on Q or E, as deep as it goes.
- **Tilt your head to lean**, as with Q and E and as far as you tilt. It begins at 12 degrees and is a full lean at 28;
  both can be set. A lean key always counts more, and Hall Effect Keys works beside it. An option.
- **A lean no longer moves the turned view.** With the head turned, leaning used to take the view up or down by as much as
  11 degrees.
- **The gun swings to your gaze like an arm:** gently off, gently in, and longer for a longer way.
- **The gun comes to your gaze.** Raise the sights while looking aside, and the gun turns to what you look at while the
  view stays where it is. It used to be the other way around: the view was pulled back to the gun. An option.
- **Look around with the gun tilted.** With the second sights up, the gun held at an angle or a laser, the view goes on
  following the head, and the shots the gun. With the real sights it doesn't. An option.
- **A little stronger:** Follow turns the view 2.7 times as far as the head, up and down 1.65 times, and somewhat more
  around straight ahead.
- **A soft center instead of the dead zone.** Around straight ahead the view used to stand still, then come loose and be
  pulled in. Now it moves with every movement of the head, a little less near the middle, and by the same curve sideways,
  up and slanted. The slider is new and starts at its default of 6 degrees.
- **Less delay:** the smoothing gives way sooner once the head moves, and the view may turn 600 degrees a second instead of
  400.
- **The values on screen** no longer have a `\n` in the middle.
- **Grenade launchers and 3DSS for GAMMA:** while a launcher under the gun is in use, `g_aimpos` is left alone, and a value
  that another mod sets is never undone. Tested outside the game only.

## 0.1.0 — 2026-12-27

The first version, never released. Tested outside the game only.

- **The view turns with your head** and the gun stays on your aim, read from OpenTrack.
- **Shots follow the gun** while your head is turned.
- **Three feels**, Follow, Glance and Bodycam, or your own from sliders.
- **Keys** to center and to pause.
- **The values on screen** and a **pretend head**, for setting up and testing.
- English and Russian.
