# Deck review: proposed changes

For approval. Nothing in the deck has been changed yet.

Slide numbers follow the deck's current order:

| #   | id      | #   | id          | #   | id           | #   | id           |
| --- | ------- | --- | ----------- | --- | ------------ | --- | ------------ |
| 1   | cover   | 8   | scale       | 15  | failed       | 22  | journey      |
| 2   | lawn    | 9   | plain-lanes | 16  | bigger-lawn  | 23  | tuning       |
| 3   | driving | 10  | segments    | 17  | rust-hexagon | 24  | temperature  |
| 4   | floor   | 11  | order       | 18  | corner-moves | 25  | score        |
| 5   | goal    | 12  | mining      | 19  | ruin         | 26  | when-to-stop |
| 6   | cutters | 13  | k-cutters   | 20  | annealing    | 27  | still-waste  |
| 7   | hard    | 14  | waste-toy   | 21  | ruin-two     | 28  | lessons      |

Sources for every number below: `PROGRESS.md`, `docs/timeline.md`, and the
example-lawn tours that `tools/slides/story/build.py` prints.

---

## 0. Two metrics the deck uses before it explains them

The deck leans on two numbers. Neither is defined on a slide before it is first
used.

**The score.** It first shows up on slide 25, and its formula is only in the
speaker notes. Slide 4's notes say "our score compares each tour with it", but
no slide shows the formula.

- **Proposal:** add one line to slide 5 (goal), under the floor gauge: _"Score
  per lawn = (floor ÷ our longest tour)². 1.0 means we hit the floor. 250 lawns,
  so 250 is perfect."_
- Toy lawn example: (156 ÷ 160)² = **0.95**. Plain lanes: (156 ÷ 212)² =
  **0.54**. The square punishes long tours hard. That's worth saying out loud.

**Points per CPU hour.** It's used on slides 23 and 26 and in the notes of
slide 12. It's never introduced.

- **Proposal:** introduce it on slide 12 (mining), where it was born. One
  sentence plus one worked number:
  - _"Points per CPU hour = score gained ÷ computer time spent. A CPU hour is
    one processor core busy for one hour; a 15-core night is about 115."_
  - The worked number is already in slide 12's notes: mining rounds 3 to 6
    bought **0.4 points for 64 CPU hours = 0.006 per CPU hour**. Compare the
    first ruin-and-recreate pass: **2.28**, about 400 times as much.
- **Why it matters:** our scarce resource was machine time, not ideas. This
  number decided what to run next. Saying that once on slide 12 makes slides 23
  and 26 readable.

---

## 1. Slide 15 folded into slide 12: one setting, better or worse

**Now:**

- Slide 12 shows four settings on the toy lawn: lanes/segments × across/up and
  down, which gives 228, 210, 212 and 194 steps. It says "dozens of settings"
  without saying what they are.
- Slide 15 shows two failed ideas (cover-then-tour, narrow lanes) and a list of
  others.

**Proposal:** slide 12 becomes "what a setting is, and what changing one does".

- **Keep** the four toy panels. They already show that direction and segments
  change the length.
- **Add one knob, shown both ways**, from slide 15's material:
  - **Better:** skipping gaps (lanes → segments), 212 → **194** steps (−8.5%).
  - **Worse:** lane spacing 3 → 2 ("narrow lanes"), 54 → **72** steps (+33%).
    Lanes overlap, so the same strip needs more rows.
- **Replace "dozens"** with the real count: **34 settings per lawn for one
  cutter, 74 for two or three**. Today `mow mine` runs only the rounds that paid
  off: 14 and 26. The full table is in the story page, chapter 4. It could be a
  backup slide.
- **Optional, stronger:** one _real contest lawn_ row from the job log
  (`data/rust/` jobs). It would show the same lawn with `gap_factor` 0, 1, 4 and
  8 and the length each gave. That shows the effect on real data, not only the
  toy. I'd pull it from the log, not make it up.
- **Slide 15's other content:**
  - Cover-then-tour (222 steps, never won a lawn) and the "also dropped" list
    move to the speaker notes, or to a backup slide.
  - Its main point, that every idea had to pass the 31-lawn test first, is
    already lesson 1 on the last slide.

**Caveat to say honestly:** narrow lanes was a _construction variant we tested_,
not one of the mining knobs. Present it as "a setting of how lanes are laid",
not as a mining round.

---

## 2. Slide 16: from "size" to "what the four ideas bought"

**Now:** the slide says the park lawn shows "the real difficulty" (size). It
lists 1,926 → 1,786 → 1,750 → 1,634 with no breakdown.

**Problem:** at slide 16 the audience hasn't seen corner moves (18) or ruin and
recreate (19) yet. Crediting all four ideas here refers ahead.

**Proposal:** turn it into an improvement slide and **move it after the journey
(slide 22)**, or merge it into the journey as a second row. The journey shows
the toy lawn; this shows the same four ideas on a lawn ten times bigger.

**Verified numbers** (park lawn, 4,880 squares, floor 1,624):

| Idea              | Steps | Above the floor |
| ----------------- | ----- | --------------- |
| Plain lanes       | 1,926 | 18.6%           |
| Lane segments     | 1,786 | 10.0%           |
| Corner moves      | 1,750 | 7.8%            |
| Ruin and recreate | 1,634 | **0.6%**        |

The toy lawn, for comparison: 212 / 194 / 180 / 160 against a floor of 156,
which is 36% → 24% → 15% → 2.6%. All checked against the tours the story page
builds.

**On the 250 contest lawns**, from the score timeline, the honest split is:

| Stretch                                                     | Score         | Gain      |
| ----------------------------------------------------------- | ------------- | --------- |
| Mining with segments and groups (Python)                    | ~110 → 113.10 | +3.1      |
| Rust port, same tours                                       | 113.57        | +0.47     |
| Corner moves + ruin and recreate, first night               | 132.29        | **+18.7** |
| Tuning: faster moves, restarts, temperature cap, passes 3–8 | 141.18        | +8.9      |

**Don't overclaim:**

- Corner moves and ruin and recreate ran the **same night**, so the +18.7 can't
  be split between them from the log.
- To credit each idea separately on the real lawns, we'd need an ablation: each
  search alone on the 31-lawn bench, same CPU time. That's cheap. I'd suggest
  running it before the talk if you want the per-idea claim.
- Otherwise say "the two searches together".

The "smaller than every contest lawn" line can stay in the notes. I didn't
verify the smallest contest lawn (6,282 squares) in this pass; it's easy to
check from the catalog.

---

## 3. Slide 21: moving work between cutters, and what it's called

**Now:** "The search also moves work between cutters" with 112/112 → 84/82,
floor 78. The numbers are verified.

**What it's called:**

- The objective is **min-max**: with k cutters you're scored on the _longest_
  tour. In routing this is the **min-max multiple TSP**, also called
  **makespan** or **workload balancing**.
- Moves that take work from one tour and give it to another are **inter-route
  moves**: relocate, exchange, cross-exchange in the vehicle-routing literature
  (Savelsbergh 1992; Taillard et al. 1997).
- In ruin and recreate they come for free: a torn-out piece can be rebuilt on
  _either_ cutter's tour. That's the standard multi-route LNS of Ropke &
  Pisinger (2006). Our corner moves also have an explicit `transfer` move: hand
  a block from the longest tour to another.
- **Coverage-planning terms:** this is _multi-robot coverage with workload
  balancing_.

**Why it's relevant (the slide should say this):**

1. Under min-max, shortening the _shorter_ tour is worth **nothing**. Only the
   longest tour counts. So a search for k cutters must be able to move work
   _toward_ the short tour. Making each tour shorter on its own isn't enough.
2. It places our three approaches in the two classic families plus a third:
   - **Route first, cluster second:** one walk cut into k pieces (our `split`;
     Frederickson, Hecht & Kim 1978).
   - **Cluster first, route second:** a band per cutter (our `bands`).
   - **Joint improvement:** our ruin and recreate, which redraws the border
     while it shortens the tours. That's what the picture shows.
3. Evidence that it worked: after the searches, the measured cost of having
   several cutters is small. Overlap between tours plus lane ends at the border
   are **0.2% of length at k = 2 and 0.9% at k = 3** (PROGRESS, 2026-11-15,
   track B).

**Proposal:**

- Add a 3-step strip above the picture: "cut one walk → give each cutter a band
  → let the search move the border".
- Add one line: "Only the longest tour counts, so work must flow to the shorter
  one".
- Keep the before/after picture.

---

## 4. Slide 23 (tuning): defended in part

**Value:**

- This is the deck's only **experimental-method** slide. It says every change
  was an A/B test: same lawns, same seed, same starting tours, same CPU time.
- A master's panel looks for exactly that. It's what makes "+0.58 vs +0.01"
  believable.

**Problems:**

- The title promises A/B testing. The body is two unrelated stories (faster
  moves, a bug), and the chart is the temperature result again.
- **A number to fix:** "up to 5× faster again". PROGRESS says the moves were **a
  median of 1.58× and up to 4.5×** (2026-11-15). Say "up to 4.5×".
- The rest checks out: 2.6× faster, 187 new bests, +2.61 points; 48% drift;
  +0.58 vs +0.01 on 39 lawns; up to 6.8% shorter.

**Proposal:** merge slides 23 and 24 into one slide (see 5):

- The A/B protocol as a short line.
- The temperature bug as the worked example.
- Faster moves moves to the speaker notes, or to slide 26 as one bar.

---

## 5. Slide 24 (temperature): defended in part

**Its value:**

- It's the only slide that explains a failure _algorithmically_. Annealing's
  temperature was a share of the whole tour, 0.0003 × length. But one move
  changes only a few cutter widths of tour.
- So on a long tour, the accepted climb grew to **11 cutter widths**, bigger
  than most moves. The search accepted almost anything.
- That's a general lesson about metaheuristics: **scale the parameters to the
  move, not to the instance**. It's also lesson 3 on the last slide. Delete
  slide 24 outright and that lesson has nothing behind it.
- The derived numbers check out: 0.0003 × 160 ÷ 3 = 0.016 and 0.0003 × 1,634 ÷ 3
  = 0.16.

**Where you're right:**

- The five-bar log chart is heavy for a live audience.
- The point fits in one sentence and one number.

**Proposal:** fold it into slide 23, so one slide reads: _"The bug: the
temperature grew with the tour. Fix: cap it at 0.3 cutter widths. A/B on 39 long
lawns: +0.58 vs +0.01."_ Keep the 11-cutter-widths figure as a single callout.

---

## 6. Slide 25 (score): give the numbers meaning

**Now:** 110 → 141.18, with the formula only in the speaker notes. All the
numbers match the timeline.

**Add on the slide:**

- **The scale:** "250 = every tour at the floor". 141.18 is 56% of that, an
  average of 0.565 per lawn.
- **What a per-lawn score means:** a score s means tour ÷ floor = 1 ÷ √s, so
  0.565 is a tour about **1 ÷ √0.565 ≈ 1.33×, a third above the floor**. Say
  "about a third above the floor, on average". It's approximate, because it's a
  mean of squares.
- **Why it's pessimistic:**
  - The contest scores against the best tour _any team_ found. We score against
    the floor, which no one may be able to reach.
  - That matters most for the X cutter: its median gap at the first mining run
    was 100%, double the other cutter shapes. The hull bound we proved showed 10
    of its 37 "missing" points could never be reached.
- **The +18.7 night as a share:** 7.5% of the whole range in one night, more
  than the five previous days of mining combined.

**Number to pull before the talk:** today's **median gap to the floor**. The
`mow` dashboard shows it; the last value in PROGRESS is from mid-November. A
"from 47.9% above the floor to X%" line would be clearer than the score alone.

---

## 7. Slide 26 (when to stop): is points per CPU hour the right measure?

**Short answer: it's the right measure for one question, not for others.**

- **What it measures:** _marginal return_, the score each extra hour of computer
  time buys. It's the right tool for "what do we run next?" and "is this worth
  the machine?". With a fixed budget, you spend the next hour where it buys the
  most.
- **What it does not measure:** how good an algorithm is, or how far we've come.
  Progress is slide 25 (the score over time) or the gap to the floor.

**What the slide is really saying:** _returns diminish, so we measured them and
stopped._ Each pass of the same search starts from better tours, so it finds
less: 2.28 → 0.16 → 0.06 → 0.004 → 0.0015. Under 0.002 we stopped.

**Fix the framing:**

- **Retitle:** "Diminishing returns told us when to stop."
- **Say what the bars compare.** The grey bars are the _same search run again on
  ever better tours_. That isn't fair across ideas, and isn't meant to be. The
  green bar (slide move, 0.61) _is_ a fair comparison with pass 8, because both
  were measured on the same best tours. That's why it's the next lever.
- **Justify the 0.002 line.** I couldn't find where it came from in the docs. A
  sentence like this would do: "a full 115-CPU-hour night would buy 0.23 points,
  below what one new idea gave". Check that this matches how the threshold was
  actually chosen.

---

## 8. Slide 27 (still waste): say what's aggregated and when

**What it is:**

- Every step of every best tour is classified as: mows new lawn, past the edge,
  mows lawn again, or drives over mowed lawn.
- The shares are of the **summed length of all 250 best tours**. Per
  `mow diagnose`, "the parts add up to the summed tour length". So it's
  length-weighted: the biggest lawns count most.
- **Confirm this in the `diagnose` code before presenting.** A mean of per-lawn
  shares would give different numbers.

**Two fixes:**

1. **Date:** it was measured on **Nov 15, at score 137.66**, _before_ passes 5–8
   and the temperature cap. "After the searches" overstates it. Either re-run
   `mow diagnose` on today's bests, or label it "mid-search, Nov 15".
2. **Why it's useful, said on the slide:**
   - It's the map that told us _where to aim_: 11.1% past the edge, 7.0% of it
     at lane ends. That's exactly what the slide move targets, and why it pays
     0.61.
   - It also ties back to the score. "Mows new lawn" is in effect what the floor
     counts, so **75.4% productive ≈ the tours being about 1.33× the floor in
     total**. That matches slide 25's "about a third above the floor". One
     check, two views. Worth one sentence.

**Optional:** split it by cutter shape. The X cutter's lane ends cost 24–27%
against about 9% for the others (PROGRESS, 2026-11-15). That explains why X
lawns score worst.

---

## 9. Slide 28 (lessons): stronger lessons 2 and 3

**Lesson 1** (measure before building, 2 of 7 ideas kept) is good. Keep it.

**Lesson 2, now:** "speed pays once a search spends it" (port +0.47, searches
+27.6). The numbers are right, but the lesson sounds like "faster is better".
**Proposal:**

> **Cheap evaluation decides which algorithms you can use.** Checking an edit in
> time proportional to the _edit_, not the tour (2.25 → 78,000 checks a second),
> is what made ruin and recreate possible. The port alone: +0.47. The searches
> it enabled: +27.6.

This is the analysis-of-algorithms point (incremental, or delta, evaluation) and
the deck's best one.

**Lesson 3, now:** "size the search to one move". It's correct, but read quickly
it sounds like a tuning trick. Two options:

- **A, sharpen it:** _"Parameters must scale with the move, not the problem."_
  The temperature was a share of the tour, so on long tours it allowed climbs of
  11 cutter widths. Capped at 0.3: +0.58 vs +0.01.
- **B, replace it:** _"A lower bound tells you where you stand, and where you
  can't go."_ The floor turned "is this good?" into a number on every lawn. It
  also told us when a gap can't be closed: the X cutter, where the proved hull
  bound showed 10 of its 37 "missing" points could never be reached.

My pick: **A** if slides 23 and 24 merge and keep the temperature story; **B**
if the bound gets its own slide (see 10).

---

## 10. New material for a master's audience (from the earlier discussion)

In priority order:

1. **Formal problem statement** (one slide, near slide 5):
   - Input: lawn cells and the cutter's shape.
   - Output: k closed tours that together cover every cell.
   - Objective: minimise the longest tour (min-max).
   - NP-hard: the TSP is the special case where the cutter is a single cell.
2. **Complexity slide** (near slide 17, the Rust rewrite). n = segments, C =
   cells, L = tour length, A = cutter cells, k = 8 neighbours:

   | Part                                           | Cost                                       |
   | ---------------------------------------------- | ------------------------------------------ |
   | Lawn to cells, area floor                      | O(C), 64 cells per machine word            |
   | Lane segments                                  | O(C)                                       |
   | 2-opt / Or-opt pass                            | O(n²) → **O(n·k)** with neighbour lists    |
   | Full coverage check                            | O(L·A / 64)                                |
   | **Checking one edit**                          | **O(edit × A), independent of L**          |
   | Searches (kicks, annealing, ruin and recreate) | stopped by a time budget ("anytime")       |
   | CP-SAT window                                  | exponential, kept small by the window size |

   - The edit-check row is the centrepiece: whole-tour cost became edit cost,
     which is the 2.25 → 78,000 a second.
   - Check each row against the code before it goes on a slide.
   - Add one line on memory: bitsets, 55× less than Python.

3. **The hull bound as a lemma** with a one-line proof sketch. It's the most
   theoretical result we have.
4. **Related work** (one slide, or the backup section). Cite as "known as", not
   "based on", unless the team actually read the paper:

   - Problem: Arkin, Fekete & Mitchell 2000 (lawn mowing and milling); Fekete et
     al. 2023 (_A Closer Cut_); the CG:SHOP challenge description.
   - Hardness: Karp 1972 / Garey & Johnson 1979.
   - Construction and local search: nearest neighbour, Rosenkrantz, Stearns &
     Lewis 1977; 2-opt, Croes 1958; Or-opt, Or 1976; neighbour lists,
     Bentley 1992.
   - Metaheuristics: iterated local search, Lourenço, Martin & Stützle 2003
     (kicks: Martin, Otto & Felten 1991); simulated annealing, Kirkpatrick,
     Gelatt & Vecchi 1983.
   - Ruin and recreate / LNS: Shaw 1998; Schrimpf et al. 2000; adaptive weights,
     Ropke & Pisinger 2006.
   - Several cutters: tour splitting, Frederickson, Hecht & Kim 1978;
     inter-route moves, Savelsbergh 1992 / Taillard et al. 1997.
   - Comparison: LKH, Helsgaun 2000. Exact windows: OR-Tools CP-SAT.

   Check years and titles before they go on a slide. These are from memory.

5. **Experimental setup** (one line, on the merged slide 23):
   - The hardware.
   - Time per lawn.
   - A/B tests on the same lawns, seeds, starting tours and CPU time.
   - Every kept tour passed the official verifier.
6. **Limitations** (one line on slide 25 or 28):
   - The floor is loose (X cutter).
   - Searches are tuned on a 31-lawn bench, so there's a risk of over-fitting.
   - No approximation guarantee.

---

## 11. Number check summary

| Slide    | Claim                                              | Status                                                               |
| -------- | -------------------------------------------------- | -------------------------------------------------------------------- |
| 4, 5, 22 | toy 212 / 194 / 180 / 160, floor 156, 36% → 2.6%   | ✓                                                                    |
| 12       | 228 / 210 / 212 / 194; 250/250 valid; 1.1% shorter | ✓ — but define "baseline": the organisers' shipped example solutions |
| 12       | "dozens of settings"                               | make it exact: 34 / 74 (14 / 26 run today)                           |
| 15       | 222 cover-then-tour; narrow lanes 54 vs 72         | ✓                                                                    |
| 16       | 1,926 → 1,786 → 1,750 → 1,634, floor 1,624         | ✓                                                                    |
| 16       | smallest contest lawn 6,282 squares                | not checked                                                          |
| 21       | 112/112 → 84/82, floor 78                          | ✓                                                                    |
| 23       | 2.6× faster, 187 bests, 2.6 points                 | ✓ (+2.61)                                                            |
| 23       | "up to 5× faster again"                            | ✗ PROGRESS: median 1.58×, up to **4.5×**                             |
| 23, 24   | 48% drift; +0.58 vs +0.01 on 39 lawns; up to 6.8%  | ✓                                                                    |
| 24       | 0.016 / 0.16 / 0.04 / 0.18 / 11 cutter widths      | ✓ for toy and park (derived); contest values not recomputed          |
| 25       | 110, 113.57, 132.29, +18.7, 141.18                 | ✓                                                                    |
| 26       | 2.28, 0.16, 0.06, 0.004, 0.0015, 0.61, line 0.002  | ✓ values; where the line came from isn't documented                  |
| 27       | 75.4 / 11.1 (7.0) / 6.8 / 6.7                      | ✓ values; ✗ "after the searches": measured Nov 15 at 137.66          |
| 28       | 113.10 → 113.57, +27.6, 2 of 7                     | ✓                                                                    |

---

## What I'd do once you approve

1. Edit slides 5, 12, 21, 25, 26, 27 and 28 as above. Merge 23 and 24, and fold
   15 into 12, moving its leftovers to the notes or a backup slide. Move 16 next
   to the journey.
2. Add the new slides from section 10 that you pick.
3. Pull the two numbers that need the data: today's median gap, and one real
   lawn's `gap_factor` row. Optionally run the bench ablation for corner moves
   vs ruin and recreate.
4. Update `docs/slides/script.md` to match, so the speakers' lines follow the
   slides.
