# Looking with the eyes, through Beam Eye Tracker

A plan, written on 2026-12-30 from Beam's public pages and documentation. **Nothing of it is built or decided, and no
build starts without Devin's word, nor without Eyeware's written consent** (see Rules). Nothing here was run, neither
in the game nor against Beam. The SDK wasn't downloaded, so its header and its samples weren't read.

[Beam Eye Tracker](https://beam.eyeware.tech/) is a paid program by Eyeware that follows the head and the eyes with an
ordinary webcam or a phone. Its SDK lets a game read where the player looks. The idea: the head goes on coming from
OpenTrack as it does now, from any tracker, and the eyes come from Beam, for players who run it.

## Rules

Beam's SDK comes under Eyeware's [Beam SDK Licensing Terms](https://beam.eyeware.tech/sdk-license), and Beam itself
under its [Terms of Use](https://beam.eyeware.tech/license.html). Read them before you work on this. The table says only
how this repository keeps to them, and which section each rule comes from.

| Rule here | Section |
|---|---|
| **Nothing of Eyeware's comes into this repository or its downloads**: no library, header, sample or wrapper | 3.2(b): without Eyeware's written consent, the SDK and Beam's software may not be put on the Internet or passed on to others |
| **Nobody accepts the terms for somebody else.** Downloading, accessing or using the SDK accepts them, so everyone does that themselves | 1.2 |
| Beam, and the account for it, are everyone's own as well | 1.4, 3.2(c) |
| Wherever the feature is described, it says that the eye tracking is Eyeware's Beam | 3.2(a) |
| The gaze stays inside Head Look: no call hands it to other scripts | 3.2(f) |
| The gaze is never written to the log or to a file, and never sent anywhere. The option is off until the player turns it on, its text says what is read, and a mark is on screen while it is read | 4.2 |
| The option's text says that Beam is not a medical device | 3.4 |
| **Nothing taken from the SDK's files comes into this repository**, not even retyped: no struct layout, no constant's number. The script would need both, so it can't be published without Eyeware's written consent | 5.3: any information about the SDK is confidential |
| Without Beam, or without its library, the mod works as before: Eyeware may change or end the SDK at any time | 9 |

**Eyeware's written consent comes first, before anything is built.** The script has to declare the SDK's structs and
constants, and in this public repository that would disclose them. The consent has to cover those declarations, the
players' use of the library, and the library itself if a release is to carry it. Asking Eyeware is Devin's decision, as
asking Tobii is ([Roadmap](ROADMAP.md)).

Two things in the terms are Devin's to judge. 1.1 says the SDK "may include user documentation" that is online, so
reading that documentation may already count as accessing the SDK. And 2 gives the license for one's own applications;
whether a player who copies the library into a mod is covered isn't said.

`tools/build.py` already refuses a mod with a `.dll` or an `.exe` in it.

## How a game reads Beam

From the SDK's [documentation](https://docs.beam.eyeware.tech/), version 2.3.0 of 2026-11-18.

- The Beam program does all the tracking. A game loads a small client library and asks it for the newest state.
- On Windows that library is `beam_eye_tracker_client.dll`, 64-bit only. `beam_eye_tracker_client_MT.dll` is the same
  without the need for the Visual C++ runtime.
- Since SDK 2.2.0 the library is only a loader: it finds the real code in the player's Beam installation, checks it and
  loads it. It needs Beam 2.6.3 or newer.
- The interface is plain C: make a handle with a name and the game window's rectangle, ask, read, give the handle back.
- For a game's own loop the documentation recommends asking without waiting: a wait of 0 ms says at once whether
  something new came.
- New data comes as often as the webcam sends pictures, "15-120Hz typically". Beam's smoothed camera is made to be asked
  once for every frame the game draws.
- A game may ask Beam to start itself and the webcam. That call takes between a tenth of a second and ten seconds.
- How the library talks to the program isn't said. The SDK's notices list ZeroMQ, Protocol Buffers and libsodium.

| What comes | Meaning | In |
|---|---|---|
| Gaze in the game's window | Where the player looks | 0 to 1 across and down, and beyond when looking past the edge |
| Gaze on the desktop | The same, over all screens | Pixels |
| The head | A rotation matrix and a position | Meters |
| The camera, by the eyes | How far Beam would turn a game's view for the eyes alone | Radians and meters |
| The camera, by the head | The same for the head alone | Radians and meters |
| Eight regions | Whether the player looks at an edge or a corner of the window | Not read |
| Confidence, with each of them | Lost, low, medium or high | Beam says it "is not a direct indicator of how accurate the tracking is" |

Each part has a time of its own, in seconds. A null time marks data to throw away.

## How it fits Head Look

A reader for Beam would look like `head_look_freetrack.script`: C types declared through LuaJIT's `ffi`, a library
loaded, a table handed to Head Look. It needs no change to the engine.

- **64-bit on both sides**: the game, and the SDK's library for Windows.
- **The game's LuaJIT is 2.0.4** (`tools/lua_jit.py`). Two of the SDK's calls take or give a struct by value. LuaJIT
  runs such calls without compiling them, which doesn't matter at one call a frame.
- **Ask, don't be called.** LuaJIT's callbacks are slow, and Beam would call from threads of its own.
- **A crash inside a library can't be caught.** `pcall` and `guarded` stop Lua's errors, not a fault in native code. So
  the library is loaded only once the player has turned the option on.
- **Beam needs the game window's rectangle**, in pixels of the desktop, to say where in the window the player looks. Its
  sample sends it again every three seconds. A script can ask Windows for it through `ffi`.
- **The constants' numbers and the structs' exact layout** have to come from the SDK's header. The online reference
  names every call and field, but the numbers weren't found in it. That is why the consent comes first: see Rules.

### Where the library would come from

| From | For whom | But |
|---|---|---|
| The SDK, from Eyeware's site | Everyone, if the terms allow it: see Rules | Each player accepts the SDK's terms and copies a file by hand |
| OpenTrack, whose input for Beam is built with the SDK | Players with a 64-bit OpenTrack that has it | In OpenTrack's code since December 2026, for 64-bit only. The newest release, 2026.1.0 of December 2025, is older. Its Windows downloads are named win32, but the copy Devin uses is 64-bit |
| Beam's own installation | Not known | Beam brings the real code. Whether the loader is there too wasn't found out |
| Head Look's download | Everyone | Only with Eyeware's written consent: see Rules |

## Without any code

Beam may be able to drive Head Look as it is. This wasn't tried.

- Beam's [game connection](https://beam.eyeware.tech/game-connection/) "combines head and eye tracking into one game
  camera signal", and its Compatibility driver "Uses the established OpenTrack/FreeTrack 2.0 interface". That is the
  interface `head_look_freetrack.script` reads. Whether it is the very same memory wasn't found out.
- OpenTrack's input "Eyeware Beam" has, in its code of December 2026, a "Beam game camera" with one weight for the head
  and one for the eyes, beside the "Raw head pose".

Either way the eyes add to the turn of the view, mixed by Beam. No point on the screen comes with it, so the gun can't
come to where the eyes look. And the webcam does the head as well: one program at a time fills that memory, so another
tracker can't do the head meanwhile.

It is the cheapest way to find out how a webcam's gaze feels, before anything is built.

## How good it is

| | Beam with a webcam | Tobii Eye Tracker 5 |
|---|---|---|
| Sees with | An ordinary webcam, in the room's light | Its own infrared sensor and lights |
| How exact the gaze is | 1.5 degrees in "Ideal conditions", less toward the screen's edges and on large screens | No number on Tobii's page |
| How often | As often as the webcam, mostly 30 or 60 times a second | Pictures 133 times a second, tracking 33 |
| Screen | Up to 30 inches | 15 to 27 inches, or 30 at 21:9 |
| Distance | 30 to 80 cm | Not on the page |

1.5 degrees are about 1.7 cm on a screen 65 cm away, and that is the best case. So the first features should be ones
that forgive a few centimeters.

Beam asks for a webcam of 480p at least, calls 720p enough and 1080p at 60 pictures a second "more than fine", prefers a
field of view under 90 degrees, and wants automatic framing off.

One tracker for the head and Beam for the eyes, both at once, wasn't tried. They use different devices. Beam's support
page says to close other head tracking programs when the tracking goes wrong, which may be about two programs filling
the same memory. For this plan Beam's own driver would be off, and OpenTrack alone would fill it.

## What to build, in which order

Each forgives a wrong gaze less than the one before.

| | What | Needs |
|---|---|---|
| 1 | **A dot and the values on screen**, to set it up and to see how good the gaze is | The reader |
| 2 | **The eyes lead the view**: looking aside turns the view a little further | Beam's camera by the eyes, added to the head's turn |
| 3 | **The gun comes to where the eyes look.** Today it comes to the middle of the turned view | The gaze in the window, and the field of view |
| 4 | **A HUD that fades until it is looked at** | The regions, and work on the HUD |
| 5 | **Picking up or marking what is looked at** | A ray from the gaze's point: the Modded Exes' `ray_pick`, or a change to the engine. Not looked into |

## The plan, step by step

For whoever builds it, once Eyeware has agreed in writing and Devin says so. It takes Beam, set up and running, and
the SDK unpacked in a folder outside this repository.

1. **Outside the game first.** A small Lua file, run by LuaJIT 2.0 on Windows, loads the library by its full path, makes
   a handle, asks for ten seconds, prints the gaze and gives the handle back. The declarations are written by hand, from
   the header, under names that begin with `head_look_`, as in `head_look_freetrack.script`. The file stays outside this
   repository, as the SDK does. If this doesn't work, nothing below does.
2. **`head_look_beam.script`**, with those declarations, as far as the consent allows them here. It loads the library
   only while the option is on, makes the handle at the first update, asks once a frame with a wait of 0, and gives
   the handle back on `actor_on_net_destroy`. Every call is inside `pcall`. After one failure the reader is out for
   the session, with one line in the log.
3. **The window's rectangle.** From Windows through `ffi`, in pixels of the desktop: at the start, every three seconds,
   and after the resolution has changed.
4. **A gaze is not a head's pose.** `head_look.add_gaze_reader` beside `add_reader`: a table with `name` and
   `poll(gaze, now)`. A gaze older than 250 ms, or one that Beam calls lost, is no gaze, and what rests on it eases out
   as the head's turn does.
5. **Beam is never started unasked.** The call that starts it can take seconds. It belongs behind an option of its own,
   and never in the update.
6. **The pretend game learns it.** A pretend Beam library for `tools/pretend_game.lua`, so that `tools/build.py`,
   `tools/mutants.py` and the random games pass on machines without Beam, GitHub's among them. It has the same structs
   in it, so the same consent.
7. **Show it.** The dot and the values on screen, and a small mark that is there for as long as the gaze is read. The
   readout's `show()` in `head_look_display.script` writes its line to the log as well, once a second. The gaze must not
   be in that line: it gets one of its own, for the screen only, and a test that no gaze reaches the log.
8. **The eyes lead the view.** In `shaped()`: Beam's camera by the eyes, in degrees, times a strength of its own, before
   the limits. It gets a smoothing of its own, and none of it is left while aiming. `head_look.state()` tells other
   scripts the turn of the view, so it has to leave the eyes' part out.
9. **The gun comes to where the eyes look.** In `bring_gun()`: toward the gaze's point while the gaze is fresh and
   Beam calls its confidence medium or high, and as today otherwise. Today the picture stands still, because the gun
   comes to its middle. A gaze to the side of the middle means that **the picture has to move** until that point is in
   the middle, and the eyes move with it. So the gaze's point is taken once, when the sights go up, and turned into a
   direction in the world; asked again on the way, the gun would run after the eyes. `bring_gun()` keeps `used`
   between 0 and the view's turn, which no longer holds then. How far and how fast the picture may move is a matter of
   feel.
10. **The option and its texts**, in both languages, off by default. The text says what is read, that it stays in the
    game, that the tracking is Eyeware's Beam, and that Beam is not a medical device.
11. **The papers.** "Looking with the eyes" in [the roadmap](ROADMAP.md), a part of its own in [Testing](TESTING.md),
    Beam's driver setting in the README, and `CHANGELOG.md`.

The calls it takes, as the online C reference names them; check each against the header: `EW_BET_API_Create`,
`EW_BET_API_Destroy`, `EW_BET_API_UpdateViewportGeometry`, `EW_BET_API_WaitForNewTrackingStateSet`,
`EW_BET_API_CreateAndFillLatestTrackingStateSet`, `EW_BET_API_GetUserState`, `EW_BET_API_DestroyTrackingStateSet` and
`EW_BET_API_GetTrackingDataReceptionStatus`. The smoothed camera takes
`EW_BET_API_SampleAndFillSmoothSimGameCameraState` and `EW_BET_API_ComputeSmoothSimGameCameraTransformParameters`.

**Done when** the values follow the eyes; the game plays as before with Beam closed, with the library missing and with
the option off; and `git ls-files` shows nothing of Eyeware's.

## Not found out

- Anything in the game. No part of this was run, and there was no Beam to run it against.
- The header: the structs' exact layout and the constants' numbers.
- Whether Beam's Compatibility driver fills the very memory Head Look reads.
- Whether the SDK still gives data while Beam's own driver is off.
- Whether Beam's installation has the loader library in it.
- When OpenTrack releases its input for SDK 2.x, and whether as a 64-bit program.
- Whether Eyeware would agree. Nobody has asked.
- The load on the processor of a head tracker and Beam beside the game, and whether a tracker's infrared light disturbs
  a webcam's picture.
- How exact the Eye Tracker 5's gaze is, in numbers.
- What `ray_pick` can do for the last feature.

## Read for this

On 2026-12-30. The licensing terms were read in full. Most of the SDK's documentation was read as summaries, so its
short quotes here are less sure than the sections of the terms. Checked again the same day against the terms,
OpenTrack's code and releases, and this mod's scripts; not against the SDK's documentation.

- Eyeware: the [Beam SDK Licensing Terms](https://beam.eyeware.tech/sdk-license), the
  [developers' page](https://beam.eyeware.tech/developers/), the [game connection](https://beam.eyeware.tech/game-connection/),
  the [webcams](https://beam.eyeware.tech/webcams/) and the [support page](https://beam.eyeware.tech/support/).
- The SDK's [documentation](https://docs.beam.eyeware.tech/): overview, installation, general API concepts, the C
  reference, real-time tracking, in-game camera control, the game engine sample, the changelog and the notices.
- OpenTrack's [input for Beam](https://github.com/opentrack/opentrack/tree/248cbd8a9c041895ea834ee99ccb2dd8aaabcacf/tracker-eyeware-beam).
- Tobii's [specifications for the Eye Tracker 5](https://help.tobii.com/hc/en-us/articles/360012483818-Specifications-for-Eye-Tracker-5).
- LuaJIT's [FFI semantics](https://luajit.org/ext_ffi_semantics.html).
