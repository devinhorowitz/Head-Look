# Limits, and where they come from

What published guidelines say about head movement, controls and comfort, and what that means for the options.
Read on 2026-12-31. No guideline covers a mod like this one: a head that moves the view on an ordinary screen. Most give no numbers.
This isn't a certificate, and nobody with limited movement has tried version 1.0 yet.

## Numbers, and what they changed

| What is published | What it means here |
|---|---|
| A sensitivity can be lowered and raised by at least half of its default ([Xbox Accessibility Guideline 107][x107]) | The strengths, and where a lean, the zoom and a step begin and end, all reach that far. `test_options.py` checks it |
| A head tilted by more than 10 degrees to the side is awkward to hold (EN 1005-4, a standard for work at machines, in [the free table of the German accident insurers' institute][dguv]) | A lean begins at **10** degrees by default. It was 12 |
| Everyday tasks tilt the neck by 9 to 21 degrees ([study of 60 healthy adults][adl]) | A full lean needs **20** degrees by default. It was 28. The slider ends at 35; it was 45 |
| A head turned by more than 45 degrees is awkward ([the same table][dguv]); [Microsoft's advice for headsets][ms] has the same number. The neck's muscles work little up to 30 degrees and much harder from 40 ([15 people in a headset][emg]) | A head turned 30 degrees reaches nearly all of the view's turn |
| Looking up is harder on the neck than looking down, above all beyond 20 degrees or up and to the side ([the same people][emg]) | A nod of 20 degrees is most of the view's way up. All of it takes nearly 30. **Up and down** has its own strength, so less can be enough |
| Turning the view 2.5 times as far as the head was about the most that players in a headset found useful ([study][gain]) | By default a head turned 20 degrees turns the view by 46, or 2.3 times. The slider goes further, for those who can move only a little |

A lean doesn't begin lower than 10 because a head drifts. In Devin's recordings, tilts that looked unintended mostly stayed below 9 degrees.

## Over an evening

A posture that is fine once can be too much when it is repeated or held. What we found, and what we didn't:

- **Repeating and holding count.** [REBA][reba], a widely used score for work postures, adds a point for small movements repeated more than 4 times a
  minute and for a posture held longer than a minute. A bent or twisted neck adds one as well. The German institute counts a
  posture as held after 4 seconds.
- **Playing with this mod gets there.** In Devin's test sessions the head tilted past 10 degrees 5 to 12 times a minute, mostly for one or two seconds
  and once for 20. Those were tests of leaning, so an evening of play probably has fewer.
- **Moving the head isn't harmful by itself.** Healthy young adults do it all day, and half of those movements are 13 degrees or more when turning and
  10 or more when tilting ([study in *Spine*][spine]). A [three-year study of 1334 workers][work] found no clear link between turning the neck and neck pain.
  Sitting nearly all day did have one.
- **Long sessions matter.** In [a review of 16 studies of gamers][play], more than 3 hours a day seemed to go with more trouble in muscles and joints.
- **Nobody has set a safe number of head movements for a game.** We found none in ergonomics, orthopedics or chiropractic, and no
  break that is proven to be right.

So a lean takes less of a tilt than it did, Q and E always work beside it, and every movement can be made smaller or turned off. **If your neck hurts, stop**,
and turn off what caused it. This page isn't medical advice: with a neck injury or illness, ask a doctor or physical therapist first.

## Rules without numbers

| What is asked | Here |
|---|---|
| Motion can be turned off, and something else does the same ([WCAG 2.5.4][wcag], [Xbox 107][x107]) | Each kind of movement can be turned off by itself, looking to the side too, with a strength of 0. The mouse looks, Q and E lean, A and D step. For the zoom it takes GAMMA's Free Zoom |
| A player can set straight ahead anew ([W3C, XR Accessibility User Requirements][xaur]) | The center key |
| Directions can be reversed ([Xbox 107][x107]) | One switch for each of the six |
| Ready-made choices, from gentle to free ([Meta][meta]) | The feels |
| The camera doesn't move without the player, or suddenly ([Meta][meta], [Microsoft][ms]) | The view glides when the tracker finds the face again, and holds still at its edge |
| The field of view can be changed ([Xbox 117][x117]) | How far the zoom goes in and out, or not at all |

## What is missing

- **Holding a lean means holding something**: the tilt, or Q or E. Xbox 107 asks for another way. The game has one, **Toggle Leaning Mode** in its own
  control options: a press leans, another ends it. It is off by default, and less immersive. While it is on, tilting the head doesn't lean the
  player, because a script can't hold such a key; looking, zooming and stepping go on.
- **A tremor is only softened.** Smoothing can't tell it from a movement that is meant: in [a study of people with cerebral palsy][cp],
  both had about the same frequencies.
- **The standards themselves cost money.** The German institute's table quotes their angles, not their limits for how often and how long.
  They are for healthy adults at work.

[x107]: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107
[x117]: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117
[wcag]: https://www.w3.org/WAI/WCAG22/Understanding/motion-actuation
[xaur]: https://www.w3.org/TR/xaur/
[meta]: https://developers.meta.com/horizon/design/locomotion-best-practices/
[ms]: https://learn.microsoft.com/en-us/windows/mixed-reality/design/comfort
[dguv]: https://www.dguv.de/medien/ifa/en/fac/ergonomie/pdf/evaluation_of_physical_work_load.pdf
[emg]: https://www.frontiersin.org/journals/virtual-reality/articles/10.3389/frvir.2025.1682866/full
[reba]: https://ergo-plus.com/wp-content/uploads/8-REBA-Companion-Guide.pdf
[spine]: https://pubmed.ncbi.nlm.nih.gov/18670342/
[work]: https://pmc.ncbi.nlm.nih.gov/articles/PMC1740110
[play]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9288077/
[adl]: https://pure.psu.edu/en/publications/normal-functional-range-of-motion-of-the-cervical-spine-during-15/
[gain]: https://arxiv.org/abs/2203.02750
[cp]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3376565
