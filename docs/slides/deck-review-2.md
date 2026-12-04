# Deck review 2: proposed edits to the revised deck

For approval. Nothing in the deck has changed yet.

Deck: **Mowing the Lawn, Shorter (revised)**,
https://claude.ai/artifact/2LgrhQ7CTjmvLED9ATHEqs. The old deck stays as it is.

Slide numbers follow the revised deck's order:

| #   | id      | #   | id           | #   | id           | #   | id           |
| --- | ------- | --- | ------------ | --- | ------------ | --- | ------------ |
| 1   | cover   | 9   | scale        | 17  | complexity   | 25  | score        |
| 2   | lawn    | 10  | plain-lanes  | 18  | corner-moves | 26  | when-to-stop |
| 3   | driving | 11  | segments     | 19  | ruin         | 27  | still-waste  |
| 4   | floor   | 12  | order        | 20  | annealing    | 28  | lessons      |
| 5   | goal    | 13  | mining       | 21  | ruin-two     | 29  | related      |
| 6   | cutters | 14  | k-cutters    | 22  | journey      |     |              |
| 7   | formal  | 15  | waste-toy    | 23  | bigger-lawn  |     |              |
| 8   | hard    | 16  | rust-hexagon | 24  | tuning       |     |              |

## Decisions so far

1. **The score stays at 141.18** (Nov 18, after pass 8). All new numbers below
   are measured on the tours that made that score, not today's.
2. **Slide 27 shows both** cutter shape and number of cutters, with a table that
   makes the point: **the cutter shape mattered most, not the number of
   cutters**.
3. **Footers show the run time as O(…) only.** No measured seconds or CPU hours.

**Where the new numbers come from.** I measured them on
`bests-141.18-2026-11-25.zip`, unpacked to a scratch folder. Nothing in `data/`
was written.

- I ran `mow diagnose --all` on those tours. Each lawn's score, (floor ÷ longest
  tour)², sums to **141.183**, which matches the deck.
- The length shares use the same method as the deck's Nov 15 bar. As a check,
  the same sums on `data/rust-measure/diagnose.json` give back the deck's 75.4 /
  11.1 / 7.0 / 6.8 / 6.7.

---

## Slide 24 (tuning): drop the bug, keep the method

**Now:** the A/B method, then the temperature bug as the worked example, with
the +0.01 vs +0.58 chart.

**Proposal:**

- Keep the title and the A/B protocol: same lawns, same seed, same starting
  tours, same CPU time; only the winner kept; only verified tours.
- Add one line of setup: one 16-core machine with 15 cores working, a fixed
  31-lawn test set, and every kept tour checked by the official verifier.
- **Replace the worked example** with an idea, not a bug: **the faster ruin and
  recreate** (Nov 14).
  - Profiling showed each move spent most of its time choosing where to repair
    and rescanning removed squares. Fixing both gave a median 2.6× the moves,
    and 10–11× on the largest lawns.
  - A/B on the 31 test lawns, same seed and starting tours: **+0.105 points vs
    +0.021**. Shorter head to head on **19 lawns vs 4** (8 tied).
  - Then rolled out to all 250: **187 new bests, +2.61 points**.
  - The chart becomes two bars, old vs fast, like the current one.
- **The bug moves to a backup slide**, "If time permits: the temperature bug",
  after `related`. Its full story goes in the notes there: the 48% drift, 11
  cutter widths, the cap at 0.3, +0.58 vs +0.01. It's shareable if asked, and
  costs no time otherwise.
- Knock-on: lesson 3 on slide 28 no longer depends on the bug (see slide 28).

---

## Slide 25 (score): what 141.18 is made of

**Now:** the score line from 110 to 141.18, and "0.565 a lawn on average".

**Your point:** 0.565 a lawn sounds weak, and it hides where we're close and
where we're not. The breakdown says the average is dragged down by one cutter
shape, and that we're nowhere near zero anywhere.

**The spread at 141.18, all 250 lawns.** The gap is how far our longest tour is
above the floor.

| Gap to the floor | Lawns  | of them X | Per-lawn score | Points |
| ---------------- | ------ | --------- | -------------- | ------ |
| under 10%        | **13** | 0         | 0.83–0.89      | 11.1   |
| 10–20%           | **61** | 4         | 0.69–0.83      | 46.1   |
| 20–35%           | **72** | 5         | 0.55–0.69      | 45.2   |
| 35–50%           | **32** | 5         | 0.44–0.55      | 16.2   |
| 50–100%          | **57** | 25        | 0.25–0.44      | 19.9   |
| over 100%        | **15** | 13        | 0.10–0.25      | 2.8    |

- **74 lawns (30%) are within 20% of the floor.** No lawn is within 5%. The
  closest is 5.8% (`iso2071_2273k_2l3`, score 0.89).
- **Median lawn: 30% above the floor**, score 0.59. The mean, 0.565, is lower
  because of a long tail.
- **The tail is the X cutter.** Of the 72 lawns more than 50% above the floor,
  **38 are X lawns**. The X cutter has 52 lawns, and their median gap is 69%.
  All 5 farthest lawns are X with large cutters (7–10 wide), 158–216% above.
- **Without X:** 198 lawns, mean **0.614**, median gap **25%**. 70 of them are
  within 20%.
- Why X is far: its floor is loosest. The hull bound we proved showed **10 of
  X's 37 missing points can never be reached by any tour**. So part of that tail
  is the floor's fault, not the tour's.

**Proposal for the slide:**

1. Keep the score line as it is, ending at 141.18.
2. Add a **histogram of the 250 lawns by gap to the floor**: the six bars above,
   with the X lawns stacked in a second colour. That one picture shows "a big
   middle, close to the floor" and "a tail that is mostly X".
3. Replace "0.565 a lawn on average" with three callouts:
   - **74 lawns within 20% of the floor**.
   - **Median lawn: 30% above it**.
   - **38 of the 72 farthest are X**, where the floor is loosest.
4. Keep the "pessimistic" line: scored against our floor, not against the best
   any team found, so the contest score can only be higher.

**Optional:** also score the X lawns against the hull bound instead of the area
floor. That would give a "fair floor" score next to the pessimistic one. The
hull bound is in the catalog columns from track B, so I'd compute it, not
estimate it.

---

## Slide 26 (when to stop): ideas instead of runs

**Now:** the bars are labelled "First ruin and recreate, 300-second pass, Pass
4, Pass 6, Pass 8, Slide move". They name runs, not what each run tested, and
they don't name the algorithm.

**Proposal:** one bar per **idea**, in the order we tried them. Each bar carries
two lines:

1. the idea, in plain words;
2. the algorithm that ran.

Its run time sits in the footer of the slide that introduced it, not on the bar
(see "Algorithm names and run times" below). Colour: **green** = a new idea,
**blue** = the same search repeated. The 0.002 stop line stays.

| Idea (bar label)                        | Algorithm that ran                           | Points | Points per CPU h |
| --------------------------------------- | -------------------------------------------- | ------ | ---------------- |
| Ruin and recreate, first try            | adaptive LNS with annealing                  | +9.53  | **2.28**         |
| Pull U-turns to the edge                | local search: slide, shortcut, 2-opt, Or-opt | +0.42  | **0.44**         |
| Give ruin and recreate more time        | adaptive LNS, longer                         | +3.24  | 0.16             |
| Repair smarter (faster moves)           | adaptive LNS, better repair anchors          | +2.61  | 0.12             |
| Stamp whole runs at once                | adaptive LNS, run stamping                   | +1.26  | 0.06             |
| Start again from the other construction | adaptive LNS from a fresh seed               | +0.97  | 0.039            |
| Spend time where it paid before         | adaptive LNS, time weighted by history       | +1.61  | 0.012            |
| Restart a drifting search from its best | adaptive LNS, drift fix                      | +0.53  | 0.004            |
| Cap the temperature in cutter widths    | adaptive LNS, capped annealing               | +0.44  | 0.003            |
| _(repeat)_ Same again                   | adaptive LNS, capped, pass 8                 | +0.12  | **0.0015**       |
| Slide move on the pass-8 tours          | local search, slide only                     | +0.067 | **0.61**         |

All values are from PROGRESS.md and docs/timeline.md.

- **Too many bars for one slide.** I'd show 8: the first try, U-turns, more
  time, smarter repair, run stamping, time weighting, temperature cap, and pass
  8 as the one repeat that fell under the line. Then the slide move as the green
  "next lever". The rest go in the notes.
- **Wording to keep:** each pass starts from better tours, so later bars are not
  a fair contest between ideas. Only the slide move and pass 8 were measured on
  the same tours.

---

## Algorithm names and run times, deck-wide

You said you don't see the algorithms' names or their run times. Right now the
names appear only in passing (2-opt and Or-opt on 12 and 18, annealing on 19 and
20). The run times appear only on the complexity slide (17).

**Proposal:** every slide that introduces an algorithm or idea gets a small
footer strip in the same place and style:

> **Algorithm** · **based on** _source_ · **run time** O(…)

| Slide           | Idea                      | Algorithm, as named                                                                              | Based on                                                                                                                          | Run time                        |
| --------------- | ------------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| 4 floor         | the floor                 | area lower bound (the hull bound is ours, track B)                                               | ours                                                                                                                              | O(C)                            |
| 10 plain-lanes  | straight rows             | boustrophedon coverage                                                                           | Choset & Pignon, 1997                                                                                                             | O(C)                            |
| 11 segments     | skip the gaps             | lane segments, then a TSP over the segments                                                      | Arkin, Fekete & Mitchell, 2000                                                                                                    | O(C) to build                   |
| 12 order        | order the pieces          | nearest neighbour, then 2-opt and Or-opt with neighbour lists, and kicks (iterated local search) | Rosenkrantz, Stearns & Lewis 1977; Croes 1958; Or 1976; Bentley 1992; Martin, Otto & Felten 1991; Lourenço, Martin & Stützle 2003 | O(n·m) per pass, m = 8          |
| 13 mining       | try many settings         | grid search over construction settings, keep the shortest verified tour                          | ours                                                                                                                              | 34 or 74 constructions per lawn |
| 13, notes       | window polish             | exact re-solve of a small window                                                                 | CP-SAT, OR-Tools (Perron & Didier)                                                                                                | exponential in the window size  |
| 14 k-cutters    | cut one tour into k       | tour splitting                                                                                   | Frederickson, Hecht & Kim, 1978                                                                                                   | O(L)                            |
| 18 corner-moves | pull U-turns in           | slide, shortcut, 2-opt, Or-opt                                                                   | Croes 1958; Or 1976 (the slide move is ours)                                                                                      | O(e·A) per move                 |
| 19 ruin         | tear out and rebuild      | ruin and recreate, adaptive LNS                                                                  | Shaw 1998; Schrimpf et al. 2000; Ropke & Pisinger 2006                                                                            | O(e·A) per move, anytime        |
| 20 annealing    | keep a worse tour         | simulated annealing (Metropolis acceptance)                                                      | Kirkpatrick, Gelatt & Vecchi, 1983                                                                                                | O(1) per decision               |
| 21 ruin-two     | move work between cutters | inter-route moves under a min-max objective                                                      | Savelsbergh 1992; Taillard et al. 1997; Ropke & Pisinger 2006                                                                     | O(e·A) per move                 |

Symbols, as on slide 17: C squares of lawn, n segments, m neighbours, L tour
length, A squares under the cutter, e cutter positions an edit changes.

- **Check each run time against the code before it goes on a slide.** Where a
  row isn't already on slide 17 (nearest neighbour, polish, splitting), I'd
  confirm it in `crates/` rather than state the textbook bound.
- **Check each citation's year and title** before it goes on a slide; they are
  from memory. Choset & Pignon 1997 in particular.
- With the footers in place, slide 17 stays as the summary table. Slide 29 stays
  as the full reference list.

---

## Slide 10, and citing what we used

You read the papers, so the deck should say **"based on"**, not "known as".

- **Slide 10 (plain lanes)** gets the footer above: boustrophedon coverage,
  Choset & Pignon 1997, O(C).
- **Slide 29 (related)**:
  - Retitle it "What our work is based on".
  - Change its speaker notes from "we cite them as what the ideas are known as,
    not as papers our design was based on" to say we used them.
  - Keep Karp 1972 and Garey & Johnson 1979 under "Hardness" as references. They
    support the claim that the problem is NP-hard; we didn't build on them.
- **Every slide that introduces an idea** gets its source in the footer (table
  above). Slide 29 then becomes a full list the audience has already seen in
  pieces.

---

## Slide 27 (still waste): the cutter shape mattered most, not the number of cutters

**Now:** one bar for all 250 lawns, measured Nov 15 at 137.66.

**The headline table: mean score per lawn, cutter shape × number of cutters, at
141.18.** The number of lawns in each cell is in brackets.

| Cutter shape   | 1 cutter   | 2 cutters  | 3 cutters  | **All**   |
| -------------- | ---------- | ---------- | ---------- | --------- |
| clipped square | 0.649 (21) | 0.707 (11) | 0.588 (16) | **0.642** |
| square         | 0.613 (12) | 0.614 (11) | 0.673 (11) | **0.633** |
| diamond        | 0.596 (21) | 0.596 (23) | 0.609 (16) | **0.600** |
| plus           | 0.621 (17) | 0.632 (18) | 0.539 (21) | **0.594** |
| **X**          | 0.354 (14) | 0.402 (20) | 0.367 (18) | **0.377** |
| **All**        | **0.577**  | **0.574**  | **0.543**  | **0.565** |

**How to read it:**

- **Down a column, the cutter shape changes the score by up to 0.27**, from
  0.377 for X to 0.642 for clipped square.
- **Across a row, the number of cutters changes it by 0.03**, from 0.577 at 1
  cutter to 0.543 at 3. That is **8 times smaller**.
- No row runs in order from 1 to 3 cutters. Square and diamond even score best
  with 3. Once the searches have run, splitting the lawn costs little. This
  agrees with track B: overlap and border lane ends are 0.2% of the length at 2
  cutters and 0.9% at 3.

**Under the table: where the length goes, by shape and by number of cutters.**
These are shares of the summed tour length, the deck's method.

|                | Lawns | Mows new lawn | Past the edge | Mows again | Drives over mowed |
| -------------- | ----- | ------------- | ------------- | ---------- | ----------------- |
| **All 250**    | 250   | **77.6%**     | 10.3%         | 7.4%       | 4.6%              |
| square         | 34    | 83.9%         | 7.8%          | 2.7%       | 5.6%              |
| diamond        | 60    | 81.1%         | 9.0%          | 5.4%       | 4.5%              |
| clipped square | 48    | 79.3%         | 10.1%         | 5.4%       | 5.2%              |
| plus           | 56    | 78.4%         | 13.2%         | 4.6%       | 3.8%              |
| **X**          | 52    | **59.1%**     | 13.2%         | **23.4%**  | 4.3%              |
| 1 cutter       | 85    | 82.5%         | 8.8%          | 5.7%       | 3.0%              |
| 2 cutters      | 83    | 79.9%         | 8.1%          | 8.2%       | 3.8%              |
| 3 cutters      | 82    | 74.8%         | 12.1%         | 7.5%       | 5.6%              |

- **X's waste is mowing again: 23%**, against 3–5% for the other shapes. The X's
  arms overlap from one lane to the next. That is the one-line answer to "why X
  is far" on slide 25.
- **Extra cutters cost at the edges.** 3 cutters lose about 3 more points of
  length past the edge than 1 cutter does, from the extra lane ends.
- The overall bar updates from Nov 15 (137.66) to the 141.18 tours: **77.6 /
  10.3 (7.1 at lane ends) / 7.4 / 4.6**. The cross-check line becomes "77.6%
  useful ≈ tours about 1.29× the floor".

**Layout:**

- The shape × cutters table is the slide's centrepiece. Colour each cell by its
  score, so the X row stands out and the columns look alike.
- The four-colour bars go beneath it, one per shape plus one per cutter count.
  Or keep only the "All" bar on the slide and put the rest in the notes.

**Lawn size goes to the notes.** Small lawns are the hardest: under 50k squares,
the median gap is 36% against 24% for 1M and up, because more of the length is
at the edges (13.6% against 9.4%).

---

## Slide 28 (lessons): lesson 3 becomes option B

**Now:** "Parameters must scale with the move, not with the problem", with the
temperature drift (red) and the cap (green).

**New lesson 3:**

> **A lower bound tells you where you stand, and where you can't go.** The floor
> turned "is this tour good?" into a number on every lawn: 74 of 250 within 20%
> of it. It also told us when a gap can't be closed. For the X cutter, the hull
> bound we proved showed that 10 of its 37 missing points could never be reached
> by any tour.

**Figure** for lesson 3's stripe, in place of the red and green lines:

- A row of gauges, as on slide 5, for three lawns: one near the floor (5.8%),
  the median (30%), and one X lawn.
- On the X gauge, the part of the gap the hull bound rules out is shaded as
  "unreachable".

This fits with slide 24: the bug is now a backup slide, so no lesson rests on
it. Lessons 1 and 2 stay as they are.

---

## What I'd do once you approve

1. Slide 24: swap the worked example to the faster-repair A/B. Move the bug to a
   backup slide after `related`.
2. Slide 25: keep the line at 141.18, add the gap histogram with X stacked, and
   add the three callouts. Optionally the hull-bound score for X.
3. Slide 26: one bar per idea, with the idea and the algorithm.
4. Add the run-time footers to slides 4, 10–14 and 18–21. Check each O(…) in
   `crates/` and each citation first. Retitle slide 29 and change its notes to
   "based on".
5. Slide 27: the shape × cutters table as the centrepiece, the length bars
   beneath it, all at 141.18.
6. Slide 28: lesson 3 rewritten as option B, with the new gauge figure.
7. Update `docs/slides/script.md` to match.
