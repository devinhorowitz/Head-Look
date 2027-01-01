# Changelog

## 1.0.1 — 2026-12-31

- **An arm in front of the tracker no longer leans you or zooms in.** The tracker takes it for a head that turns far in no
  time, or comes closer, and then sees nobody. With programs that go on sending that last pose, you leaned or zoomed for up to two seconds.
  Now a lean or a zoom goes back at once to what it was before the arm. A real one still stays when your face is lost for a moment.
- **Your face is found again more gently** with such programs: the view glides there, as it already did with others.

## 1.0.0 — 2026-12-31

The game now answers to all six ways a head can move: turning, nodding, tilting, to the side, up and down, and in and out.

- **Lean in to zoom.** Lean toward the screen and the view zooms in, the further the closer, also while you aim. All of it
  is as much as GAMMA's Free Zoom, and that mod's button works beside it: the stronger of the two counts. The mouse slows
  down with the zoom. The gun and its sights grow with the rest, also right in front of a wall. It stays as it is while a scope goes up and down. On by default, under **Zooming** in the options.
- **Lean back to see a little more.** It is the zoom the other way around, and much weaker: 7% more to see at most. You can
  change that, or turn it off, under **Zooming**.
- **Sit up or sink down, and your eyes in the game go along**, half as far and never more than 6 cm. The gun comes with them, and shots
  still go where you aim. It doesn't hide you: that takes a crouch. On by default, under **Sitting up and down**.
- **Smaller movements can be enough.** A lean may begin at a tilt of 2 degrees and be full at 5, for players who can move only a little.
- **Leaning takes less of a tilt.** By default it begins at 10 degrees instead of 12 and is a full lean at 20 instead of 28, which is easier
  on the neck. If you have set these yourself, yours stay. [Where the limits come from](docs/ACCESSIBILITY.md) lists the guidelines behind them.
- **Looking to the side can be turned off by itself**, as up and down already could: with the feel *My own* and a strength of 0.
- **Shift your body to step out.** It is a lean with the feet: shift your upper body to the left or right, and the player
  steps out that way, as far as you shift and at most half a meter, and stays there. Come back, and the player is back on
  the same spot, also if you have turned meanwhile. Tilting or turning your head doesn't count, so you can lean and step out
  together. A movement key always wins. **Off by default**, under **Stepping aside**.
- **The view no longer swings away when you shift or tilt far.** At the edge of what it sees, an eye tracker misreads which
  way a face looks. There the view now stays where it was, and follows again once your face is back in sight. **Hold the
  view at the edge**, under **The tracker**, says where that begins.
- **You aren't left in the open when tracking stops.** If your face is out of sight for more than one and a half seconds, or
  OpenTrack stops, the player straightens up, steps back behind the corner and the zoom goes. A shorter gap changes nothing.
  When you are seen again, all of it goes on from where your head is by then.
- **Nothing jumps when an Eye Tracker 5 loses your face**, as with a hand in front of it. The view and the player used to go
  off to one side until it saw you again.
- **A single wrong reading does nothing.** No head jumps 40 degrees in an instant, so the view, the lean, the step and the
  zoom wait up to a tenth of a second for the tracker to mean it.
- **The view glides where it used to rush.** If your head is somewhere else when the tracker finds it again, after a stutter,
  or when you press the center key, the view goes there gently within about half a second. Your own turns are as quick as ever.
- **The zoom stays through the game's menu.** It used to jump out and in again when you came back leaned in.
- **Sitting isn't standing still.** A drift of your body by less than a centimeter back and forth no longer moves the zoom
  or makes the player shuffle.
- **You see both on screen.** The small head glides left and right as you shift, comes toward you as you lean in, along
  a cross on the floor, and rises as you sit up. With Hall Effect Keys, stepping out fills A or D, as a lean by the head fills Q or E.
- **All of this counts from how you usually sit.** The mod learns that in the first second of a game, and the center key learns it anew.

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
