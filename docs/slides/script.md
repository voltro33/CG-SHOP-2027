# Talk script: Mowing the Lawn, Shorter

A script for the 25-minute talk, three speakers, following the slides in
[`deck-brief.md`](deck-brief.md). It tells the project as a story: what we knew
at each point, what we tried, what the measurement said, and why that sent us
where we went next.

Each slide has three parts:

- **Say:** the words to speak, close to word for word. Read them aloud once;
  then put them in your own words.
- **Context:** what really happened behind the slide, so you can answer a
  question about it. You do not have to say it.
- **Hand-off:** the last line before the next speaker, where there is one.

The numbers come from [`../../PROGRESS.md`](../../PROGRESS.md) and
[`../timeline.md`](../timeline.md). Toy numbers are real solver results on the
small example lawn, checked by the official verifier.

## The plan

| speaker | part                      | slides                         | time  |
| ------- | ------------------------- | ------------------------------ | ----- |
| 1       | the problem               | 1 to 6                         | 6 min |
| 2       | the first approaches      | 7 to 12                        | 8 min |
| 3       | the big gains and results | 13 to 21 (15+16, 19+20 merged) | 8 min |
|         | questions                 |                                | 3 min |

At about 130 spoken words a minute, each **Say** block is sized to its time. If
a rehearsal runs long, cut the **Context** you added, not the hand-offs.

## The story in one paragraph

We were given 250 lawns and a cutter and asked for the shortest tour that mows
every square. We started with the obvious thing, straight rows, and spent the
first stretch making the rows smarter and trying hundreds of settings. That got
us from nothing to about 113 points, and then it stopped paying: more computer
time bought almost nothing. Measuring where the length went told us why, and
every idea we built to attack it head-on failed its test. So we rewrote the
solver in Rust. Not because speed alone would help (we had measured that it
would not) but because speed made a different kind of method possible: searches
that change a finished tour thousands of times a second and keep only what makes
it shorter. The first of those searches, ruin and recreate, gave us +18.7 points
in one night. The rest of the project was tuning that search, finding one real
bug in it, and deciding, by points per CPU hour, when to stop. We ended at
141.18 of 250.

---

## Speaker 1: the problem (6 min)

Your job: make the audience understand the problem well enough that every
picture after this explains itself. No algorithms yet.

### 1. Title (0:30)

**Say:**

> We're [names], and this is our entry to CG:SHOP 2027, the computational
> geometry challenge. This year's problem is about mowing a lawn, and our talk
> is the story of how we went from the obvious solution to one that is within a
> few percent of what's possible, and what we learned on the way.

**Context:** CG:SHOP is a yearly optimisation challenge run alongside the
Symposium on Computational Geometry. Teams get a fixed set of instances and
submit their best solutions; the score is relative to the best any team finds.
The organisers supplied a Python package (`pyutils`) with the file formats and
an official verifier; everything we submit must pass it.

### 2. A lawn and a cutter (1:00)

**Say:**

> Here's the problem. A lawn is drawn on graph paper: a set of squares, the
> green ones. It can have ponds or holes in it, the blue here. And we have a
> cutter, a small shape, in this example a 3 by 3 square. Our job is to mow
> every green square.
>
> This little L-shaped lawn with a pond is going to be on almost every slide
> from now on. It has 476 squares. We'll show every idea on it, so the only
> thing that changes from slide to slide is the idea.

**Context:** the real lawns are far bigger: the median has about 104,000
squares, 40 have over a million, the largest 8.7 million. There are five cutter
shapes (square, clipped square, plus, diamond, X), from 3 to 72 squares across.
Measured as lawn area over cutter area, our lawns run from 416 to 113,657: far
past where exact methods work (see slide 6).

### 3. Driving mows (1:00)

**Say:**

> The cutter mows whatever is under it. It moves one square at a time, up, down,
> left or right, and every step is one unit of length. When it steps right, the
> squares that are new under it are one column: three squares for this cutter.
>
> That gives us something important for free: a floor. The first position mows 9
> squares, every step after that at most 3 more. So any tour of this lawn needs
> at least 476 minus 9, divided by 3: about 156 steps. No method, ours or
> anyone's, can beat that. Hold on to 156.

**Context:** this is the **area lower bound**. In the real solver it is computed
per direction with the exact gain of each step direction, and later a tighter
**orthogonal hull bound** was proved and added. The bound is loose for the X
cutter, whose diagonal shape mows less per step than its bounding box suggests;
that is a big part of why X instances look worst.

### 4. The goal (1:30)

**Say:**

> The goal is one closed tour: start anywhere, drive, come back to the start,
> and everything green has been under the cutter at least once. As short as
> possible.
>
> You're allowed to drive off the lawn or over the pond. It's just wasted
> length. That's the whole game: the waste. Here's our best tour of the toy
> lawn: 160 steps. The floor was 156. So this one is two and a half percent
> above the best possible.
>
> How are we scored? For each lawn, the contest takes the best tour anyone
> found, divides it by ours, and squares it, so a perfect lawn scores 1 and
> there are 250 lawns. We don't know the other teams' tours, so all through the
> project we used the floor instead: floor divided by our length, squared.
> That's a pessimistic score: the real one can only be higher. When we say "141
> points" today, that's what we mean.

**Context:** because the ratio is squared, 1% shorter on a lawn is worth about
2% of that lawn's points. The pessimistic score was 109.9 at the first
measurement and 141.18 at the end.

### 5. More than one cutter (1:00)

**Say:**

> On some lawns you get two or three cutters working at the same time. They
> share the lawn, and the job is done when the last one gets home. So what
> counts is the longest of the tours, and the trick is to split the work fairly.
> Here, two cutters on the toy lawn: 84 and 82 steps. With the work split in
> two, the floor halves too, to 78.

**Context:** 85 of the 250 lawns have one cutter, 165 have two or three. Balance
turned out to be easy (tours within 0.2% of each other at the median); what was
hard for multiple cutters was the cost of each cutter driving home, which comes
up on slide 10.

### 6. Why it is hard (1:00)

**Say:**

> Why not just compute the best tour? Because hidden inside this problem is the
> travelling salesman problem. Shrink the cutter to a single square and scatter
> the lawn as single squares, and you're asking for the shortest closed route
> through a set of points. That's TSP, which is NP-hard.
>
> And the sizes are huge: millions of squares. The best exact method we found in
> the literature stops working at about a fiftieth of our smallest lawn. So:
> fast heuristics to build a tour, then search to improve it, and the floor to
> tell us how far we still are.
>
> One legend for the rest of the talk: orange is mowing that isn't lawn, yellow
> is lawn mowed twice. Both are waste. That's what we're hunting.

**Context:** the paper is _A Closer Cut_ (Fekete et al., ALENEX 2023): optimal
or within 3% up to lawn/cutter area about 6, up to 50% above their bound at 30,
stalls past about 50. Ours start at 416.

**Hand-off:**

> So how do you even start? [Speaker 2] will show you the first thing anyone
> would try, and where it got us.

---

## Speaker 2: the first approaches (8 min)

Your job: the first stretch of the project (late October, in Python). The arc
is: a naive method, two good fixes, brute force over settings, and then a wall.
End on the wall: it sets up speaker 3.

### 7. The naive approach: plain lanes (1:30)

**Say:**

> The first thing anyone tries is how you'd mow a real lawn: straight rows. Go
> across, shift down one cutter width, come back, repeat. It always works, it's
> fast even on millions of squares, and it gives us a number to beat.
>
> On the toy lawn it's 212 steps, 36% above the floor. And you can see why. The
> rows run straight over the pond: all that orange is mowing water. And at the
> end it drives back up the left side over grass it already mowed: the yellow.

**Context:** plain lanes were the baseline in the original code (`lanes-h`,
`lanes-v`). On the real lawns they beat the other construction we had inherited
(cover then tour, slide 12) on every large instance.

### 8. Lane segments (1:30)

**Say:**

> First fix: don't mow what isn't lawn. Cut each row into segments where it
> leaves the grass, and skip the gaps.
>
> But now you have a pile of segments and a new question: in what order do you
> visit them? That question is a travelling salesman problem again, over the
> segments. We solve it with local search: start with a reasonable order, then
> keep trying small changes. Reverse a stretch of the order, that's called
> 2-opt. Move a piece somewhere else, that's or-opt. Keep a change if the tour
> gets shorter. When nothing helps any more, shake it up at random and try
> again, which is called iterated local search.
>
> Toy lawn: 194, down from 212. On the real lawns, segments beat plain lanes by
> up to 32%.

**Context:** we checked our ordering against LKH, the best TSP heuristic there
is: LKH was only 0 to 2.6% better on the links, which is at most about 1% of the
tour. That told us early that **the order is not where the length is; the waste
is in the lanes themselves.** Remember this for the end of the section.

### 9. Mining: try many settings, keep the best (1:00)

**Say:**

> No single setting wins on every lawn. Rows across or up and down, how big a
> gap to bridge, where the first row starts. So we built a miner: run every lawn
> with dozens of settings, on every core of the machine, overnight, and keep
> only the shortest tour that passes the official verifier.
>
> Here it is on the toy lawn: four settings, 228, 210, 212, 194. We keep 194.
> The first overnight run solved all 250 lawns, and every tour passed the
> verifier.

**Context:** the first overnight run: 7.7 hours, 15 workers, 8,003 jobs, zero
failures, 1.1% shorter than the baseline overall, median gap to the floor 47.9%,
pessimistic score about 110. The miner survived crashes and restarts without
losing a best; a worker on the 8.7M-square lawn used 3.5 GB, and fixing memory
blow-ups was real work. The measurement that mattered later: **points per CPU
hour**, how much score each round of mining bought for the computer time it
used. Round 0 paid 0.7; later rounds 0.002.

### 10. Two or three cutters (1:00)

**Say:**

> For two or three cutters, the first idea was simple: build one good tour, cut
> it into equal pieces, and give one to each cutter. Here's the toy lawn split
> that way: the longer of the two tours is 112.
>
> But we measured something: after the split, every cutter has to drive home to
> close its tour, and that return trip was about 7% of the length. So we built
> groups: give each cutter its own set of segments and order each set as its own
> closed tour from the start. That was the best single idea of the Python
> stretch: on lawns with more than one cutter it shortened 123 of 165, and it
> paid 15 times more per CPU hour than any mining round since the second.

**Context:** the return trips ranged 3.3 to 13.1% of length, median about 7%,
and they made results swing randomly from seed to seed. Groups were mining round
8: +2.04 points, 0.073 points per CPU hour, score 112.17. We also tried cutting
the lawn into bands first, one per cutter; each method wins on some lawns, so
the miner runs them all.

### 11. Where the length goes (1:00)

**Say:**

> At this point we stopped and measured where the length actually goes. We
> walked every tour step by step and asked of each step: did it mow new lawn,
> mow past the edge, mow lawn again, or just drive over grass already cut?
>
> On all 250 of our final tours, three quarters of the length is useful. About
> 11% is mowing past the edge, mostly at the ends of rows, where the cutter
> turns around. About 7% is mowing lawn twice, and about 7% is just driving.
> When we first measured this, in October, only about half the length of our
> tours was useful.
>
> This measurement decided everything that came next.

**Context:** the October diagnosis was on the 31-lawn test set: 53% productive,
and about half of the lost length sat at lane ends and turns. The bar shown is
the November measurement on all 250 bests (75.4 / 11.1 / 6.8 / 6.7%). The X
cutter was the weak spot: median gap 100%, double every other shape, though much
of that is the loose floor for X.

### 12. Ideas that failed (2:00)

**Say:**

> So we attacked the waste head-on, and almost every idea failed. That's worth
> showing, because each failure told us something.
>
> Cover then tour: pick cutter positions that cover the lawn, then visit them in
> the best order. On the toy lawn, 222: worse than plain rows. It never won a
> single real lawn.
>
> Narrow lanes: put the rows closer together, so the cutter's pointy ends don't
> hang off the edge. Here, 72 steps instead of 54. On the real lawns, 25 to 40%
> longer. The lesson: the length is set by how many rows you drive, not by their
> ends.
>
> An exact solver on small windows of the tour: where it could finish, it proved
> our tours were already optimal there; where the waste was, the windows were
> too big to solve.
>
> **Teammate:** one or two sentences on graph clustering and the weighted graph,
> what you tried and why it didn't help. For example, the lawn is already a
> tight fit, so clustering found nothing new, and a weighted graph needs a good
> formula for scoring cells.
>
> Every idea had to pass the same test, a fixed set of 31 lawns, before it ran
> on all 250. And by the end of October we'd hit a wall: a whole night of 117
> CPU hours bought less than one point, and the median gap to the floor didn't
> move.

**Context, more failures if asked:** cells shaped to the lawn (boustrophedon
decomposition, the standard in coverage path planning) lost: the rows of
neighbouring cells overlapped at every border. Mixed directions on a tile grid:
0 to 2.5% on a third of the test set, kept as one more setting. Diagonal lanes:
the hull bound proves they can't be faster. Spirals: their corners cost the same
as row ends. We also measured whether a faster Python order search would help:
ten times the search time bought nothing on average.

**Hand-off:**

> We were stuck around 113 points. Everything that rebuilt the tour from scratch
> had been used up. [Speaker 3] will show you what changed.

---

## Speaker 3: the big gains and results (8 min)

Your job: the turn of the story. The key idea is a change of kind, not of speed:
stop building tours from scratch and start editing finished ones. Slide 15 is
the most important in the talk: give it the time.

### 13. A faster engine (1:00)

**Say:**

> We rewrote the solver in Rust. And to be clear: we'd measured that speed alone
> wouldn't help. Ten times the search time had bought nothing. The port did make
> things fast: loading 8 times faster, the coverage check 280 times, and the
> whole mining run took 85 CPU hours instead of 307, for the same tours.
>
> But one number mattered more than the rest. The question "if I change this bit
> of the tour, is the whole lawn still mowed?" went from 2 checks a second to
> 78,000. That's what makes a new kind of method possible: take a finished tour,
> try a small change, check it, keep it if it's shorter, and do that thousands
> of times a second.

**Context:** every Rust piece was checked against outputs exported from the
Python version before it was timed (`docs/python-vs-rust.md`). The port alone
moved the score from 113.10 to 113.57. The "edit check" is a running count of
how many times each square is under the cutter, updated only where the edit
touches.

### 14. Corner moves (1:15)

**Say:**

> The first search attacks the waste at the ends of rows. Where the tour turns
> around, it usually overshoots the edge. Here: slide the turn back in, and the
> tour goes from 24 steps to 20, and the lawn is still fully mowed.
>
> Our corner search does that everywhere, plus three other small edits:
> shortcuts, and the 2-opt and or-opt moves from earlier, now applied to the
> corners of the finished tour. Each edit is checked and kept only if the whole
> lawn is still mowed. Toy lawn: 180, down from 194.

**Context:** this is `mow turns`. On the test set it shortened all 31 lawns. On
all 250 it paid 0.44 points per CPU hour, 60 times what the exact window polish
paid. Run again on the final bests, the slide move alone still pays 0.61 per CPU
hour: 46 lawns shorter, +0.067 points, measured but not yet merged.

### 15. Ruin and recreate, one and two cutters (2:00)

**Say:**

> This is the idea that changed the project. It's called ruin and recreate.
>
> Take the tour, pick a window, and tear out everything inside it. Now 55
> squares are unmowed: the red. Then rebuild: lay new tour over the red squares,
> in the cheapest place you can. If the result is shorter, keep it. Then pick
> another window. Thousands of times a second.
>
> Two things make it work. First, sometimes it keeps a result that's a little
> longer. That sounds wrong, but think of tour lengths as a landscape of hills
> and valleys. If you only ever go downhill, you get stuck in the first small
> valley. Accepting a small climb now and then lets the search get over the hill
> into a deeper valley. That's simulated annealing, and the "temperature"
> decides how big a climb it allows.
>
> Second, there are several ways to tear out and several ways to rebuild, and
> the ones that win more often get picked more often. That's adaptive large
> neighbourhood search.
>
> Toy lawn: 160, down from 180, against a floor of 156. With two cutters, a move
> can also hand a stretch of lawn from one cutter to the other: 84, down from
> 112, floor 78.
>
> On the real lawns, the first night we ran it: plus 18.7 points. From 113.6 to
> 132.3. Its first minute per lawn paid 300 times more per CPU hour than
> anything before it.

**Context:** this is `mow lns`. Of the +18.7 that night, +5.5 came from bests
found by the parallel test tracks, +0.42 from corner moves, +9.53 from the first
60-second pass, +3.24 from a second 300-second pass. After that night every
single best was shorter than anything Python had found. "Is it just or-opt?" No:
or-opt is one of the polish moves inside it; the ruin and rebuild step is what
lets it make changes bigger than any single move.

### 17. The whole journey on one lawn (0:45)

**Say:**

> Here's the whole story on one lawn. Plain rows, 212. Segments in a good
> order, 194. Corner moves, 180. Ruin and recreate, 160. Against a floor of 156.
> Watch the orange and yellow disappear from left to right: that's the waste
> going away.

### 18. Tuning the search on real lawns (1:00)

**Say:**

> Then came a week of tuning, and every change had to win an A/B test: same
> lawns, same seed, same starting tours, same computer time, old version against
> new.
>
> One example. Profiling showed a ruin and recreate move spent most of its time
> choosing where to repair, and rescanning squares it had already removed. So we
> repair from the position that mows the most missed squares, and keep track of
> only the squares a removal leaves bare. That gave 2.6 times the moves. On the
> 31 test lawns: plus 0.105 points against plus 0.021, shorter on 19 lawns
> against 4. Rolled out to all 250, one pass found 187 new bests.

**Context:** the A/B was on 31 test lawns, 300 s each; the speed-up was 10 to
11× on the largest lawns. The next speed-up stamped whole runs of cutter
positions at once (median 1.58×, up to 4.5×). Other tuning: restarting from a
different construction beat the best on 92 of 149 one- and two-cutter lawns;
giving more time to lawns that had been improving tied an even split. Passes 3
to 8 ran overnight on all 250 lawns. The temperature bug is now a backup slide
at the end (30), only if time permits: on the longest tours the temperature, a
share of the whole tour, allowed climbs of 11 cutter widths; capped at 0.3,
+0.58 against +0.01 on the 39 hottest lawns.

### 19 and 20. The score, and knowing when to stop (1:15)

**Say:**

> Here's the score over the whole project. About 110 after the first night of
> mining. A slow climb to 113 through all the Python work. Flat through the Rust
> port, as expected. Then the jump: 132 in one night. And then tuning, from 132
> to 141.
>
> What is 141 made of? The bars on the right sort the 250 lawns by how far our
> tour is above the floor. 74 lawns are within 20% of it. The median lawn is 30%
> above. And the long tail is mostly orange: 38 of the 72 farthest lawns use the
> X cutter, where the floor itself is loosest.
>
> How did we decide what to do next, and when to stop? One number: points per
> CPU hour. Each bar is one idea, with the algorithm that ran. The first ruin
> and recreate paid 2.3. Each idea after that paid less, because the tours got
> harder to shorten. One more pass of the same search paid 0.0015, under the
> line we'd set at 0.002. So we stopped at 141.18. The slide move, measured on
> those same tours, still pays 0.61: that's the next lever.
>
> And where do we stand? Down a column of this table, the cutter shape moves the
> score by 0.27. Across a row, the number of cutters moves it by 0.03. The shape
> mattered most. X is far behind because a quarter of its length mows lawn a
> second time: its arms overlap.

**Context:** the full table is in [`../timeline.md`](../timeline.md). The 0.002
line was chosen as the rate of repeated mining rounds, which we had already
judged not worth running in October. Without the X lawns, the other 198 average
0.614 a lawn. Against the tighter hull bound we proved, the X lawns gain 13.3
points: 154.5. The real contest score will be higher than 141.18, since it
scores against the best tour any team found. All slide 25 and 27 numbers are
measured on the tours that make 141.18.

### 21. Lessons and next steps (0:45)

**Say:**

> Three lessons. Measure before you build: a fixed test set, a breakdown of
> where the length goes, and a gate every idea has to pass. Cheap checks pick
> the algorithm: checking an edit in time set by the edit, not the tour, is what
> made ruin and recreate possible. And the floor shows where you stand: 74 of
> 250 lawns within 20% of it, and for the X cutter our hull bound proves 13 of
> its 32 missing points can never be reached by any tour.
>
> Next: put the corner slide inside ruin and recreate, so the two work together.
> Thank you; we're happy to take questions.

---

## Questions to expect

**Why not use the GPU?** Mining is already many independent runs on every core.
The searches are full of branches, and each move depends on the one before,
which GPUs handle badly. The coverage check could run on a GPU, but at 78,000
checks a second it isn't the bottleneck. Mostly: the last pass paid 0.0015
points per CPU hour, so even 10× the speed adds little; a better idea matters
more than more speed.

**Why not an exact solver, or LKH?** Exact methods stop at about a fiftieth of
our smallest lawn. LKH matched our segment order within 0.0 to 2.6% of the
links, about 1% of a tour: the order was never where the length was.

**How do you know the solutions are valid?** Every tour passes two checks: our
own count that no lawn square is left unmowed, and the organisers' official
verifier, which must also report the same length.

**What's left, how close are you?** The pessimistic score is 141 of 250, but the
floor is loose, especially for the X cutter, so much of the gap can't be closed
by anyone. On the 141.18 tours, the proved hull bound shows 13.3 of the X
cutter's 32.4 "missing" points are never reachable; scored against it, the total
is 154.5.

**Where do the algorithms come from?** Each slide that introduces one names it,
the paper it is based on and its run time in the strip at the bottom; slide 29
lists them all.

**What does each slide's tour length mean on the real lawns?** The toy lawn
shows the idea; the real result is the one-line number on each slide.

**Did you try a weighted graph over the cells?** [Teammate's answer.] We didn't:
our searches measure each change by the real tour length, which avoids needing a
formula that rates one cell against another.
