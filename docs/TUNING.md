# Tuning the smoothing

How to find the smoothing that suits your setup. You can do it yourself, or give this page to an agent.

**There are no best numbers to copy.** They depend on your tracker or webcam, the light, how far away you sit, how you sit
and how much delay you notice. So this page gives you a method, not a result.

## The idea

A tracker never reads your head perfectly. The reading shakes a little even when you hold still. Smoothing hides the
shaking, but it adds delay. Two programs smooth, one after the other:

| | Where | What it does best |
|---|---|---|
| **OpenTrack** | The filter Accela, **Rotation filtering**, **Smoothing** (degrees) | Makes turns even. Costs the most delay |
| **Head Look** | Mod Configuration, Head Look, **Smoothing (%)** | Keeps the view steady while your head is still. Gives way when you turn, so it costs little delay |

So the rule is: **turn OpenTrack down for less delay, and turn Head Look up for a steadier view.**

## Before you start

Fix the tracking first. Smoothing can't repair a bad reading, only hide it behind delay.

1. **Light:** light your face evenly from the front. Avoid a bright window or lamp behind you. In poor light, many webcams
   also send fewer pictures.
2. **Position:** sit as you do when you play. Keep the tracker or webcam fixed, in front of you, at the distance its maker
   recommends.
3. **Pictures per second:** in Head Look, turn on **Show the values on screen**. Move your head and read *changes a second*.
   An Eye Tracker 5 gives about 33. If a webcam gives far fewer than it should, fix the light or the camera settings first.
4. **OpenTrack's window:** on Windows 11, keep it uncovered while you play. In OpenTrack 2026.1.0, a covered window can make
   the tracking less even. A second monitor is a good place for it.
5. **Center:** set a **Center key**, look straight at the screen and press it.
6. **Write down your settings:** OpenTrack's rotation smoothing, and Head Look's **Feel** and **Smoothing (%)**. You need them
   to go back.

## Make the Smoothing slider work

**Head Look's Smoothing slider does nothing unless Feel is set to My own.** The other feels use their own values.

To change only the smoothing, copy the values of the feel you use now, then choose **My own**. **Automatic** means Bodycam
on a bodycam engine with its bodycam camera on, and Follow everywhere else. If you aren't sure, look in the game's log for
the line `[Head Look ...] ready`: it names the feel.

| Under "My own feel" | Follow | Glance | Bodycam |
|---|---|---|---|
| Soft center (degrees) | 6 | 0 | 8 |
| A glance begins at (degrees) | 0 | 10 | 0 |
| Strength, sideways (%) | 270 | 300 | 150 |
| Strength, up and down (%) | 165 | 150 | 100 |
| Strength, tilting (%) | 0 | 0 | 25 |
| Furthest turn, sideways (degrees) | 60 | 75 | 40 |
| Furthest turn, up and down (degrees) | 30 | 30 | 20 |
| Smoothing (%) | 40 | 40 | 65 |

These are the values of version 0.3.1. The current ones are in `FEELS` in
[head_look.script](../gamedata/scripts/head_look.script).

**My own** doesn't switch between Follow and Bodycam by itself. If you change to or from a bodycam engine, set it up again.

## The test

Do the same four things after every change, in the same place in the game, without aiming down the sights:

1. **Hold still** for ten seconds and look at something far away. Does the view shake?
2. **Turn slowly** from side to side. Does the view move evenly?
3. **Turn at a normal speed** and stop. Does the view follow at once, or does it come late?
4. **Turn quickly** and stop. Does it feel right?

## The steps

Change **one setting at a time**, then do the test.

1. **Choose a start.** Keep OpenTrack's smoothing where it is if it already feels usable. Otherwise start at 1.5 degrees with
   a webcam, or at 0.3 with an Eye Tracker 5.
2. **Lower OpenTrack's smoothing** one step: 1.5, 1.0, 0.7, 0.5, 0.3, 0.2, 0.1. Repeat until the view shakes, turns look
   jerky, or you no longer notice any delay.
3. **Fix what you see:**

   | What you see | What to do |
   |---|---|
   | The view shakes while your head is still | Raise Head Look's Smoothing by 10, up to about 90 |
   | It still shakes at 90 | Go back up one step in OpenTrack |
   | Turns look jerky | Go back up one step in OpenTrack. Head Look's Smoothing hardly helps here |
   | The view comes late | Go down one step in OpenTrack |
   | Small movements of your head show too much | Raise **Soft center** by 2. That isn't a smoothing problem |
   | The view turns too far or not far enough | Change the **Strength**, not the smoothing |

4. **Stop** when going down shakes or jerks, and going up feels late. If you can't tell two settings apart, take the steadier one.
5. **Play for half an hour**, then decide. A setting can pass the test and still tire you.

Leave OpenTrack's **Deadzone** alone. If nothing works, go back to the values you wrote down and improve the light and the
position instead.

**Tune again** when you change the tracker, the light, your seat or the distance.

## An example

One person, one recording of under three minutes, an Eye Tracker 5, the Bodycam values above, 100 frames a second. The numbers
were calculated from the recording, not measured in the game. **They show which way each setting works. Don't copy them.**

| OpenTrack | Head Look | Delay at a normal turn | Shaking at rest | Roughness of turns |
|---|---|---|---|---|
| 0.3 | 65% | 44 ms | 0.052° | 42 |
| 0.1 | 65% | 32 ms | 0.076° | 55 |
| 0.1 | 80% | 34 ms | 0.063° | 54 |
| 0.1 | 90% | 34 ms | 0.057° | 54 |
| 0.2 | 90% | 40 ms | 0.047° | 47 |

- The delay is only what the two filters add. The tracker, the game and the screen add their own.
- OpenTrack from 0.3 to 0.1 took away 12 ms, but the view shook more and turns got rougher.
- Head Look from 65% to 90% took away most of the added shaking for about 2 ms. Turns stayed as rough.
- 0.2 with 90% was the middle way: quicker than the first row and steadier at rest, but with rougher turns.

A webcam probably shakes more than this, so you may end at a higher OpenTrack value. That hasn't been measured here.

## For an agent

You can change the settings, but only the player can see and feel the result. Work through this page with them.

1. **Ask first:** which tracker, which game or modpack, a bodycam engine or not, and what bothers them: delay, shaking or
   jerky turns.
2. **Read before you change.** Note both smoothings and the feel, and show them to the player. Don't assume the defaults.
3. **Change OpenTrack in its own window:** the button beside the filter, **Rotation filtering**, **Smoothing**, then OK. Don't
   edit its profile file while it runs: it may not read your change, and may write over it.
4. **Change Head Look in the game's options**, or in MCM's file `axr_options.ltx` **with the game closed**. The lines begin with
   `head_look/`, for example `head_look/feel = own` and `head_look/smooth = 80`. In GAMMA, look for the file in the mod
   "G.A.M.M.A. MCM values". Copy the file first, and change only the `head_look/` lines you need.
5. **When you switch the feel to `own`, set all eight values from the table**, not just the smoothing. Old values may still be
   in the file, and would change how far the view turns.
6. **Change one thing, then ask the player to do the test.** Ask what they saw at each of the four points.
7. **To go back,** put back the noted values one by one. Don't copy the old file over the new one: other settings may have
   changed since.
8. **At the end, report** the old and new values, what the player said, and what wasn't tried in the game.
9. **Keep it to this player.** One setup is no reason to change the mod's defaults or to recommend the numbers to others.

## Tell others

Found settings that work? A [tracker report](https://github.com/devinhorowitz/Head-Look/issues/new?template=tracker.yml) helps
people with the same tracker. Name the tracker, the light, the distance and both smoothings.
