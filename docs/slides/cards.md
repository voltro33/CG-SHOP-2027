# Speaker cards: Mowing the Lawn, Shorter (revised)

One card per slide. **Say** is the spoken part, about 130 words a minute.
**Click** is what to press. **If asked** is for the Q&A only, not the talk.

Deck: https://claude.ai/artifact/2LgrhQ7CTjmvLED9ATHEqs

## Timing

| Part                       | Slides | Speaker   | Time      |
| -------------------------- | ------ | --------- | --------- |
| The problem                | 1–9    | Speaker 1 | 5:50      |
| What we tried              | 10–16  | Speaker 2 | 5:40      |
| Searches, results, lessons | 17–28  | Speaker 3 | 8:55      |
| **Talk**                   | 1–28   |           | **20:25** |
| Backup, Q&A only           | 29–30  | anyone    | —         |

The spoken text is about 1,820 words, roughly 14 minutes at 130 words a minute.
Every slide's Say fits in about three quarters of its time, which leaves room
for clicks, animations, pauses and handovers, for 20:25 in all. The steps and
questions are for reading, not for saying. Longer answers are in "Details for
questions" at the end.

---

## Speaker 1: the problem (5:50)

### 1 · Title (0:20)

**Say:** Good afternoon. We entered CG:SHOP 2027. The problem is to mow a lawn
with one, two or three robot cutters in as few steps as possible.

We'll show every idea we tried on one small lawn, then on the 250 contest lawns.

**If asked:** CG:SHOP is the yearly challenge at SoCG. The organisers verify and
score every tour.

### 2 · A lawn and a cutter (0:40)

**Click:** 1 for the cutter, 1 for the five shapes.

**Say:** Here is our small lawn. 476 squares in an L shape, with a pond in the
middle. Every green square must be mowed. The pond doesn't.

_Click._ The cutter mows the squares under it. Here it's a 3 by 3 square.

_Click._ The contest uses five shapes in many sizes. Square, clipped square,
plus, diamond and X. Remember the X. It comes back at the end.

**If asked:** Contest lawns run from about 6,000 to 8.7 million squares.

### 3 · Driving mows (0:35)

**Say:** The cutter drives one square at a time, up, down, left or right, and
mows whatever is under it.

At the start it covers 9 squares. Each step after that adds at most one new
column of 3.

That fact gives us our most important tool, on the next slide.

**If asked:** Tour length is just the number of steps.

### 4 · The floor (0:45)

**Say:** A floor is a length no tour can beat. The lawn has 476 squares. The
first position mows 9. Each step mows at most 3 new ones. So even a perfect
mower needs 467 divided by 3, about 156 steps.

A real tour has to turn at the edges and go around the pond. Our best takes 160,
only 4 more.

**Steps, the floor:**

1. Count the lawn squares, 476.
2. Take off the first position, 467.
3. Divide by the most new squares a step can add, 3.
4. Round up, 156.

**If asked:** For the X cutter we proved a tighter floor, the hull bound (slide
25).

### 5 · The goal (0:50)

**Say:** The goal is one closed tour. Start anywhere, mow every square and come
back, in as few steps as possible. Driving off the lawn or over the pond is
allowed, but it wastes steps.

To score ourselves, each lawn gets floor over tour, squared. Here 156 over 160,
squared, is 0.95.

Only a tour at the floor scores 1, so 250 lawns give at most 250. The square
punishes long tours hard.

**If asked:** This is our own, pessimistic score. The contest scores against the
best tour any team found, so it can only be higher.

### 6 · More than one cutter (0:35)

**Click:** 1 for cutter 2's number.

**Say:** Some lawns get two or three cutters. They drive at the same time, and
the job ends when the last one is back. So the longest tour counts, and we
balance them.

Cutter 1 takes 84 steps, and _click_ cutter 2 takes 82.

**If asked:** 85 lawns have one cutter, 83 have two and 82 have three.

### 7 · Stated precisely (0:45)

**Say:** The same problem, stated precisely.

The input is a lawn, which is a set of grid squares, a cutter shape, and k
cutters, 1 to 3.

The output is k closed tours that together mow every square.

The objective is to make the longest tour as short as possible. That's called
min-max.

We can't compute the optimum, so we measure every tour against the floor.

**If asked:** With one cutter, min-max is just the shortest tour.

### 8 · Why it's hard (0:35)

**Say:** Why is it hard? Shrink the cutter to one square and scatter the lawn.
Now the cutter must visit every square and come back. That's the travelling
salesman problem, which is NP-hard.

With lawns up to 8.7 million squares, exact methods are out. So we build a good
tour fast, then improve it with search.

The key on the right is the colour code from here on.

**If asked:** Karp 1972, and Garey and Johnson 1979.

### 9 · Now the real lawns (0:45)

**Click:** 3 zoom-outs.

**Say:** Everything so far was on this toy lawn.

_Click._ A park lawn we'll use later, 4,880 squares.

_Click._ The median contest lawn, about 104,000 squares.

_Click._ And the largest, 8.7 million. The toy is the speck at the arrow. Forty
lawns are over a million squares.

**If asked:** The median lawn has 103,736 squares.

---

## Speaker 2: what we tried (5:40)

### 10 · Plain lanes (0:35)

**Say:** Now, what we tried. First, plain lanes, the way most people mow a yard.
Straight lanes across the whole lawn, 212 steps.

It mows over the pond, in orange, and drives back up the left edge, mowing it
twice, in yellow.

It's always valid and fast, so it's our baseline.

**Steps, plain lanes:**

1. Lay straight lanes one cutter width apart.
2. Drive them back and forth, like a snake.
3. Drive back to the start.

**If asked:** Boustrophedon coverage (Choset and Pignon 1997). It runs in O(C),
C the lawn squares.

### 11 · Lane segments (0:35)

**Say:** Second, lane segments. Cut each lane where it leaves the lawn, so the
tour stops crossing the pond. Each piece is a segment.

Now the question is what order to visit them in. That's the next idea.

On the toy, 194 steps, down from 212. On the contest lawns, up to 32% better
than plain lanes.

**Steps, lane segments:**

1. Lay the lanes.
2. Cut each lane where it leaves the lawn.
3. Visit the pieces in a good order (next slide).

**If asked:** Arkin, Fekete and Mitchell 2000. One scan, O(C).

### 12 · Segment ordering (0:50)

**Say:** Third, segment ordering, because the order really matters. Same lanes,
two orders. Hopping between the islands takes 126 steps. Finishing one island
first takes 108. That's 14% from the order alone.

To find a good order we use local search. 2-opt reverses a stretch to remove a
crossing. Or-opt moves one segment somewhere better.

When nothing helps, a random kick shakes the order and we search again. That's
iterated local search.

**Steps, segment ordering:**

1. Start with nearest neighbour.
2. Improve with 2-opt and Or-opt until stuck.
3. Kick, improve again, keep the best.
4. Stop after 3 seconds.

**If asked:** It's a travelling salesman problem over the segments. LKH, the
best TSP heuristic, beat our order by at most 1%.

### 13 · Mining (1:00)

**Click:** 3 settings, then the knob both ways, then the cost line.

**Say:** Fourth, mining. Building a tour has settings, like plain lanes or
segments, and which way they run.

_Click, click, click._ On the toy that's 228, 210, 212 and 194 steps. Another
lawn may prefer another setting.

_Click._ One knob, both ways. Segments instead of lanes, 8.5% better. Lanes 2
apart instead of 3, 33% worse.

_Click._ So mining runs every setting on every lawn, on every core, and keeps
the shortest valid tour. We counted the cost in CPU hours, because machine time
was our scarce resource.

**Steps, mining:**

1. Run every setting on every lawn.
2. Check each tour with the official verifier.
3. Keep the shortest.

**If asked:** 34 settings a lawn for one cutter, 74 for two or three. A CPU hour
is one core busy for one hour.

### 14 · Tour splitting (0:50)

**Click:** 1 for the question, 1 for the answer.

**Say:** For two or three cutters, the simplest idea is tour splitting. Build
one tour, cut it into k pieces of about equal length, and close each into a
loop. Here, two loops of 112.

_Click._ How long can the longest piece get?

_Click._ A classic result. If the one tour is alpha times the best, the longest
piece is at most alpha plus 1 minus 1 over k, times the best. With a perfect
tour and two cutters, at most 1.5 times.

**Steps, tour splitting:**

1. Build one tour.
2. Cut it into k pieces of equal length.
3. Close each piece into a loop.

**If asked:** Frederickson, Hecht and Kim 1978. We also tried bands and groups,
and mining runs all three.

### 15 · Waste breakdown (0:40)

**Say:** Before more ideas, we measured where the length goes. This is the
194-step tour. It mows 49 squares that aren't lawn, in orange, and 57 squares
twice, in yellow.

The waste sits at the edges, around the pond, and at lane ends and turns. On the
contest lawns, about half the lost length was at lane ends and turns.

**Steps, the waste breakdown:**

1. Replay the tour step by step.
2. Mark each square as new, past the edge, or mowed again.
3. Add it up.

**If asked:** Window polish, an exact solver on small windows, found them
already optimal, and it was far too slow.

### 16 · The Rust rewrite (1:10)

**Say:** To go further we needed speed. Our Python solver, on the left, was 26
modules all importing each other. Every idea touched many files.

The Rust rewrite made it a hexagon. The core holds the lawn, the cutter and the
tour, and each solver step is a plugin. Adapters sit outside, the verifier,
files and menus. A new idea is one new plugin. Watch the two green pieces slide
in.

The edit check, whether an edit still mows everything, went from 2.25 a second
to 78,000.

But the score barely moved, 113.10 to 113.57, because the same tours came out.
Speed only pays once a search spends it.

**If asked:** Rust made the edit check cheaper as well as faster. Slide 21 has
how.

## Speaker 3: searches, results, lessons (8:55)

### 17 · Corner moves (0:40)

**Say:** With cheap checks we can improve a finished tour. First, corner moves.

The slide pulls a U-turn that overshoots the edge back in. The shortcut drives
straight where a lane detours into the next one. 2-opt and Or-opt are the other
two.

Every move must keep the lawn fully mowed. On the toy, 180 steps, down from 194.

**Steps, corner moves:**

1. Go round the tour corner by corner.
2. Try slide, shortcut, 2-opt and Or-opt.
3. Keep the first that's shorter and passes the edit check.
4. Repeat until nothing helps.

**If asked:** Corner moves paid 0.44 points per CPU hour, about 60 times window
polish.

### 18 · Ruin and recreate (0:55)

**Say:** This is the idea that changed everything, ruin and recreate. Pick a
window of the tour.

Ruin. Tear out the tour inside it. Now 48 squares are unmowed, in red.

Recreate. Lay new pieces over the red squares until everything is mowed. If it's
shorter, keep it.

There are several ways to ruin and to recreate, and the ones that win get picked
more often. After thousands of moves the toy tour is 160 steps, only 4 above the
floor.

**Steps, one move:**

1. Ruin, tear the tour out of a window.
2. Recreate, lay lane segments over the bare squares.
3. Reconnect everything into one closed tour.
4. Keep it if shorter, and sometimes if a bit longer (next slide).

**If asked:** Adaptive large neighbourhood search (Shaw 1998, Ropke and Pisinger
2006). Its first 60-second pass gave 9.5 points.

### 19 · Simulated annealing (0:40)

**Say:** Why keep a worse tour? Each tour is a point on this curve, and lower is
shorter.

The red ball only accepts shorter tours, so it gets stuck in the first dip. The
blue ball may step uphill, and then rolls into the deep valley. That's simulated
annealing.

The temperature sets how big a step back is allowed. It starts high and cools.

**Steps, one decision:**

1. Shorter, keep it.
2. Longer, keep it sometimes, more often while it's hot.
3. Cool a little after each move.

**If asked:** Kirkpatrick, Gelatt and Vecchi 1983.

### 20 · Transfer (0:45)

**Say:** With several cutters only the longest tour counts, so work has to move
to the shorter ones.

Ruin and recreate has one extra tear-out for this, called transfer. It tears a
square out of the longest tour and rebuilds it in the nearest other tour.

Watch the border between blue and red move. The longer tour goes from 112 steps
to 84, against a floor of 78.

**Steps, transfer:**

1. Tear a small square out of the longest tour.
2. Rebuild it in the nearest other tour.
3. Keep or reject it, as for any move.

**If asked:** Corner moves have a transfer too, for 1 to 6 corners. Sharing a
lawn now costs only 0.2% with two cutters and 0.9% with three.

### 21 · What each part costs (0:50)

**Say:** Here's what each part costs. Most is linear. Reading the lawn and
cutting lanes is one pass. Ordering compares each segment with only 8
neighbours.

The row that matters is the edit check, the question before every move. Is every
square still mowed?

Python already checked only near the edit, but slowly. Rust keeps a count per
square, so a check just reads the squares under the edit. That's 2 checks a
second to 78,000, and it made the searches possible.

**Steps, the edit check:**

1. Keep a count per square of the positions covering it.
2. Apply the edit to the counts.
3. If a square under a removed position hits 0, undo. Otherwise keep.

**If asked:** It costs e × A, the positions changed times the squares under the
cutter, whatever the tour length. Python used it only to cut corners.

### 22 · The journey (0:25)

**Click:** 3, one per step.

**Say:** The whole journey on one lawn. Plain lanes, 212.

_Click._ Lane segments, 194.

_Click._ Corner moves, 180.

_Click._ Ruin and recreate, 160. From 36% above the floor to 2.6%.

**If asked:** The formal names are boustrophedon coverage, boustrophedon
decomposition, local search, and adaptive large neighbourhood search.

### 23 · Ten times bigger (0:35)

**Say:** The same four ideas on a lawn ten times bigger. 1,926 steps, then
1,786, 1,750 and 1,634. That's 0.6% above its floor.

On the 250 contest lawns, the two searches took the score from 123.5 to 144.4 in
one night, plus 20.9.

**If asked:** They ran in one run, so we credit both. Ruin and recreate's passes
gave 13.8 of it.

### 24 · Faster moves (0:40)

**Say:** Then tuning. Every change had to beat the old version on the same
lawns, from the same tours, in the same time.

One example. Most of a move's time went into patching the hole. The old code
patched one square at a time. The new code puts each patch where it covers the
most.

2.6 times the moves, five times the gain, and 187 new best tours.

**Steps, the new patching:**

1. Note the unmowed squares while tearing out.
2. Try 32 positions around one of them.
3. Place the one that covers the most, and repeat.

**If asked:** On 31 test lawns the old version gained 0.021 points, the new one
0.105.

### 25 · The score (1:00)

**Click:** 1 for +20.9, 1 for 154.5.

**Say:** The score over three weeks. About 120 after the first mining night,
123.5 after the Rust rewrite.

_Click._ Then plus 20.9 in one night. And tuning _click_ to 154.5 out of 250.

The bars sort the 250 lawns by how far each is above its floor. 90 are within
20%, and the median is 25% above.

The X cutter, in orange, sits among the others, but only with the right floor.
An X always mows some squares twice, so we proved a tighter floor for it, the
hull bound. Against the plain floor, X lawns looked twice as bad.

**Steps, the hull bound:**

1. Fill in the cutter's gaps. That's its hull.
2. The hull mows at least what the cutter does.
3. Divide by the hull's gain per step, 20 for the X instead of 32.

**If asked:** Against the plain floor everywhere, the total would be 141.18. The
43 lawns over 50% are thin, scattered lawns where lane ends dominate.

### 26 · When to stop (0:50)

**Say:** How did we decide what to run, and when to stop? One number, points per
CPU hour.

Each bar is one idea. The first ruin and recreate pass paid 2.28. Each idea
after paid less, as the tours got harder to shorten.

Another pass paid 0.0015, under our line of 0.002, so we stopped. But the slide
move, on those same tours, still pays 0.61. That's the next lever.

**Steps, points per CPU hour:**

1. Score, run, score again.
2. Divide the gain by the CPU hours.
3. Stop below 0.002.

**If asked:** 0.002 is what our weakest mining rounds paid, a rule of thumb. The
machine is a Ryzen 7 9800X3D, 8 cores, 16 threads, 32 GB, running 15 jobs at
once.

### 27 · Where we stand (0:50)

**Say:** Where do we stand? The table is the mean score per lawn, by cutter
shape and number of cutters.

The shape moves it by only 0.05. The number of cutters, about the same. Our
tours are about equally good everywhere.

The bars show where the length goes. The X looks worst, but an X can never mow
more than about 74% new lawn. Our X tours reach 80% of that, and the other
shapes 81% of theirs.

**If asked:** Overall, 77.6% of the length mows new lawn.

### 28 · Lessons (0:45)

**Say:** Three lessons.

One, measure before you build. A fixed test set, a waste breakdown, and a gate.
2 of 7 ideas passed.

Two, cheap checks pick the algorithm. Rust made the edit check fast. The rewrite
alone gave 0.47 points. The searches it enabled gave 27.6.

Three, the floor shows where you stand. 74 lawns are within 20% of it.

Thank you. We're happy to take questions.

**If asked:** The next step is to run the corner moves inside ruin and recreate.

---

## Details for questions

Not in the slide notes. The full steps and answers, by slide, for anyone who
wants to read up before the talk.

### 1 · Title

**If asked:** CG:SHOP is the yearly challenge at SoCG, the computational
geometry symposium.

Teams submit tours; the organisers verify and score them.

### 2 · A lawn and a cutter

**If asked:** Contest lawns run from about 6,000 to 8.7 million squares.

Cutters run up to about 60 squares wide.

### 3 · Driving mows

**If asked:** Steps are unit grid moves, so tour length is just a count of
steps.

### 4 · The floor

**Steps, the floor:**

1. Count the lawn squares, C. Here 476.
2. Take off the squares the cutter covers at its first position. Here 9,
   leaving 467.
3. Divide by the most new squares one step can add. For a 3 by 3 square that is
   3, so 155.7.
4. Round up. Here 156. No tour can be shorter.

**If asked:** It's an area bound: total area divided by the most new area a step
can add. It runs in O(C).

It's tight for simple lawns and loose for the X cutter. For X we also proved a
tighter one, the hull bound (slide 25).

### 5 · The goal

**If asked:** The square punishes long tours: plain lanes at 212 steps score
only 0.54.

This is our own pessimistic score. The contest scores against the best tour any
team found, so its number can only be higher.

### 6 · More than one cutter

**If asked:** Of the 250 lawns, 85 have one cutter, 83 have two and 82 have
three.

### 7 · Stated precisely

**If asked:** With one cutter, min-max is just the shortest tour.

### 8 · Why it's hard

**If asked:** The reduction is the special case of a 1 by 1 cutter with one
cutter.

The sources are Karp 1972 and Garey & Johnson 1979.

### 9 · Now the real lawns

**If asked:** The median lawn has 103,736 squares. 40 of the 250 have over a
million.

### 10 · Plain lanes

**Steps, plain lanes:**

1. Pick a direction, across or up and down.
2. Lay straight lanes one cutter width apart, from one edge of the lawn's
   bounding box to the other.
3. Drive the lanes in order, every second one the other way, like a snake.
4. At the end of each lane, step over to the next one.
5. After the last lane, drive back to the start to close the loop.

**If asked:** Plain lanes are boustrophedon coverage, the back-and-forth
pattern; we based it on Choset & Pignon, 1997.

It runs in O(C), C = squares of lawn.

### 11 · Lane segments

**Steps, lane segments:**

1. Lay the lanes as in plain lanes.
2. Cut each lane wherever it leaves the lawn.
3. A small gap can be driven straight through instead, when that's shorter. That
   is a setting.
4. Each piece left is a segment, and it can be driven either way.
5. Order the segments (next slide) and join each one to the next by a shortest
   grid path.

**If asked:** Based on Arkin, Fekete & Mitchell, 2000, on lawn mowing and
milling.

Building the segments is one scan, O(C).

### 12 · Segment ordering

**Steps, segment ordering:**

1. Start with nearest neighbour: from where you are, go to the closest segment
   end not yet used.
2. 2-opt: drop two links, drive the stretch between them the other way, keep it
   if shorter.
3. Or-opt: lift one segment out, put it in another place either way round, keep
   it if shorter.
4. Both only try each segment's 8 nearest neighbours. Repeat until neither
   helps.
5. Kick: at random, reverse a block of nearby segments or do a small double
   bridge.
6. Run steps 2 to 4 again. Keep the best order seen, and stop when the 3 seconds
   are up.

**If asked:** Nearest neighbour is O(n²) worst case. Each 2-opt or Or-opt pass
is O(n·m), with m = 8 neighbours.

LKH, the best TSP heuristic, beat our order by at most 1% of a tour, so the
order was never where the length was.

### 13 · Mining

**Steps, mining:**

1. List the settings: plain lanes or lane segments, lane direction, gap
   bridging, where the first lane starts, and for 2 or 3 cutters how to share
   the lawn.
2. Run every setting on every lawn, many at once, one per core.
3. Check each tour with the official verifier.
4. Keep the shortest valid tour for each lawn.
5. Log the CPU hours used and the points gained, to price the round.

**If asked:** A CPU hour is one core busy for one hour; a night on 15 cores is
about 115.

Late mining rounds paid 0.006 points per CPU hour.

Every idea first had to pass a gate on 31 test lawns, and most failed.

### 14 · Tour splitting

**Steps, tour splitting:**

1. Build one tour over the whole lawn.
2. Guess a target length T.
3. Walk along the tour and make each piece as long as it can be while its length
   plus the drive back to its start stays under T.
4. If that needs k pieces or fewer, try a smaller T; if more, a bigger one. This
   is a binary search.
5. Close each piece into its own loop.

**If asked:** Frederickson, Hecht & Kim, 1978 (first in their 1976 FOCS paper).
It's a worst-case guarantee for point tours from a shared start; ours mow areas,
so we measure against the floor instead.

The split runs in O(k log³ L).

We also tried bands, a band of the lawn per cutter, and groups, each cutter its
own set of lane segments. Mining runs all three.

Steps, groups: order all segments as one walk; cut it into k groups, each priced
with its way home; order each group again as a closed tour; move single segments
out of the longest group while that helps.

### 15 · Waste breakdown

**Steps, the waste breakdown:**

1. Replay the tour one step at a time.
2. Sort the squares each step brings under the cutter: new lawn, not lawn (past
   the edge), or lawn already mowed (mowed again).
3. A step that brings nothing new only drives over mowed lawn.
4. Add it up over the tour, as shares of its length.

**If asked:** At that point the median lawn was 47.9% above the floor.

Window polish, an exact solver (CP-SAT) on small windows, found them already
optimal, and it was far too slow at the scale of the waste.

Steps, window polish: pick a small square window of a finished tour; the tour
inside falls into pieces, each from an entry to an exit, and everything outside
stays; CP-SAT finds the shortest new way through the window that still mows all
of it; splice it back in.

### 16 · The Rust rewrite

**If asked:** Each piece was checked against Python's output before timing:
coverage 280× faster, ordering 110 to 3,300×, and 55× less memory.

Mining took 85 CPU hours instead of 307.

The edit check gain is both the language and a cheaper check. Python already
checked only the edit, but for each removed position it looked at about A × A
positions, with numpy overhead on every call. Rust keeps a count for every
square and reads only the A squares under the edit (steps on slide 21).

We didn't time the two apart. The full check, the same method in both, got 280
times faster.

### 17 · Corner moves

**Steps, one pass of corner moves:**

1. Go round the tour corner by corner.
2. At each corner, try its moves in a fixed order: slide, shortcut, 2-opt,
   Or-opt.
3. Apply the first one that saves steps and passes the edit check.
4. Repeat until a full round finds nothing, or time is up.

**Steps, each move:**

1. Slide: find a run of 1 to 3 edges whose two neighbours leave on the same
   side, a U-turn. Move the run one step toward them; both neighbours get
   shorter, 2 steps saved. While the check passes, double the distance; when it
   fails, halve it.
2. Shortcut: take the way from one corner to a corner a few further on, and
   replace it by a shortest L or Z.
3. 2-opt: drop two edges, drive the corners between them the other way, and
   reconnect with shortest ways.
4. Or-opt: lift a block of 1 to 3 corners and put it between two other corners,
   either way round. Shortest ways close the gap.

**If asked:** The slide is our own. 2-opt is Croes 1958; Or-opt is Or 1976.

Corner moves paid 0.44 points per CPU hour, about 60 times window polish.

2-opt and Or-opt are used twice. In segment ordering (slide 12) they reorder
segments before a tour exists, and only the links between them count. Here they
edit the corners of the finished tour, and each move is kept only if the tour is
shorter and the edit check finds every square still mowed.

### 18 · Ruin and recreate

**If asked (our big idea, so know this one):**

- **What it is:** adaptive large neighbourhood search (ALNS). It's a local
  search whose moves are big: each one rebuilds a whole area, not one link.
  Small moves like 2-opt get stuck in local minima; a big move can jump out of
  one. Based on Shaw 1998 (large neighbourhood search), Schrimpf et al. 2000
  (the name "ruin and recreate") and Ropke & Pisinger 2006 (adaptive operator
  weights, several routes).
- **One move, step by step:**
  1. **Destroy:** pick a window and take out every cutter position of the tour
     inside it. There are 7 kinds of window: squares 2, 3 or 5 cutter widths
     across; a band of a few neighbouring lanes, across or down; a square around
     a "dead" position, one that mows nothing no other position mows; and, with
     several cutters, a transfer that gives the longest tour's window to the
     nearest other tour (slide 20). The tour falls into loose chains.
  2. **Recreate:** cover the bare squares again. There are 5 ways: lane segments
     across or down, with or without bridging small gaps (the same lane builder
     that makes our first tours), or a single cutter position per missed square.
  3. **Reconnect:** join the chains and new pieces into one closed tour:
     cheapest insertion, then 2-opt and Or-opt.
  4. **Repair and tidy:** add positions for any square still missed, then corner
     cuts on the new parts only.
  5. **Accept or reject:** compare the real cost, the longest tour plus a tenth
     of the others. Shorter is always kept. Longer is kept by simulated
     annealing: the threshold is temperature × −ln(random), so small climbs pass
     often and big ones rarely. The temperature falls geometrically over the run
     to a hundredth of its start.
- **"Adaptive":** each destroy and each recreate is drawn by roulette on its
  weight. A move earns its operators 33 points for a new best, 9 for a better
  tour and 13 for an accepted worse one. Every 100 moves, each weight moves 10%
  toward its average score, and no weight drops below 0.02. The search learns
  which operators work on this lawn.
- **e and A, the cost of a move, O(e·A):**
  - **A** is the number of squares under the cutter: 9 for our 3 by 3, up to
    1,872 for the largest X cutter.
  - **e** is the number of cutter positions the move takes out or puts in.
  - We keep a count, for every lawn square, of how many cutter positions cover
    it. Removing or adding one position updates A counts, so a move costs e × A.
    Any square whose count hits 0 is bare and needs repair. The tour's total
    length never enters, which is why a move on an 8.7-million-square lawn is as
    cheap as one on the toy.
  - In practice it's cheaper still: we stamp straight runs of positions one
    cutter row at a time.
  - Caveat: O(e·A) is the coverage bookkeeping. Reconnecting (cheapest
    insertion, then 2-opt and Or-opt) adds a cost that grows with the number of
    loose chains the window leaves. That number is small in practice, but it
    isn't counted in e·A.
  - Total run time: O(e·A) a move, times the moves that fit in the time budget
    (60 or 300 s a lawn).
- **What it did:** its first 60-second pass on all 250 lawns gave +9.53 points,
  2.28 points per CPU hour, about 300 times window polish. With corner moves the
  same night: 113.57 to 132.29.

### 19 · Simulated annealing

**Steps, simulated annealing (one decision):**

1. Make a move and measure the new tour.
2. Shorter: keep it.
3. Longer by d: draw a random number r between 0 and 1, and keep it if d is
   under temperature × −ln(r). Small climbs pass often, big ones rarely.
4. Lower the temperature a little after each move, so it ends at a hundredth of
   where it started.

**If asked:** Kirkpatrick, Gelatt & Vecchi, 1983. Each accept-or-reject decision
is O(1).

The picture illustrates the idea; it isn't a measurement.

The temperature cap from tuning: the temperature is never more than a fraction
of one cutter width, so the search can't wander far on long tours.

### 20 · Transfer

**Steps, transfer in ruin and recreate:**

1. Pick a small square window on the longest tour, 3 cutter widths across.
2. Tear out that tour's positions in the window and close the cut tour up.
3. Rebuild the bare squares in the nearest other tour, opened at its position
   nearest the window.
4. Accept or reject on the cost, the longest tour plus a tenth of the others,
   with annealing.

**Steps, transfer in corner moves:**

1. Lift a block of 1 to 6 corners out of the longest tour.
2. Put it between two corners of another tour, either way round.
3. Keep it only if both tours end up shorter than the longest was, and the edit
   check passes.

**If asked:** The other tear-out shapes rebuild on the same tour. Only transfer
gives work away.

In vehicle routing these are called moves between routes (Savelsbergh 1992,
Taillard et al. 1997).

Three ways to share a lawn are tour splitting, bands and transfer. After the
searches, sharing a lawn costs only 0.2% of the length with two cutters and 0.9%
with three.

### 21 · What each part costs

**What the edit check is:** the yes or no question asked before keeping any
change to a tour. If we change this bit, is every lawn square still mowed? The
official verifier answers it for the whole tour from scratch. The edit check
only looks at the squares near the change.

**Steps, the edit check:**

1. Once per tour, count for every lawn square how many cutter positions cover
   it.
2. For an edit, take 1 off under each position it removes, and add 1 under each
   position it adds.
3. Look at the A squares under each removed position. If any count is 0, that
   square is now unmowed, so undo the edit.
4. Otherwise keep it. The cost is e × A, whatever the tour length.

**Who uses it:** Python used it only for corner cutting (prune_routes in
solver/improve.py). Replace a corner a → b → c by the shortest way from a to c,
and keep it if the check passes. At 2.25 checks a second that's about 8,000
tries an hour, so it was only a small cleanup pass.

In Rust the corner moves ask it before every move. Ruin and recreate uses the
same counts: after a tear-out, the squares whose count drops to 0 are the red
bare squares to rebuild.

**If asked:** The edit check is O(e·A), with e the positions changed and A the
squares under the cutter.

Python's check looked at every position that could cover each square, about A ×
A work per removed position, plus numpy overhead on every call. We didn't time
the two changes apart. The full check, the same method in both languages, got
280 times faster, so roughly a few hundred times is the language and about a
hundred is the cheaper check.

The full check is O(L·A / 64) because it works on 64-bit row words.

A search costs one edit check a move, times the moves that fit in its time. Ruin
and recreate gets 60 or 300 seconds a lawn, segment ordering 3 seconds.

We stop on time because local search can take a very long time to run out of
moves. 2-opt can need exponentially many steps (Englert, Röglin and Vöcking
2007). When time is up we keep the best tour.

### 22 · The journey

**If asked, the formal names:**

- plain lanes (boustrophedon coverage)
- lane segments (boustrophedon decomposition, ordered by 2-opt and Or-opt local
  search)
- corner moves (local search with slide, shortcut, 2-opt and Or-opt on the
  corners)
- ruin and recreate (adaptive large neighbourhood search with simulated
  annealing)

### 23 · Ten times bigger

**If asked:** Corner moves and ruin and recreate ran in one run that night, so
we credit the +20.9 to both.

Ruin and recreate's passes gave 13.8 of it. The corner moves step gave 7.0, but
that also took in the best tours from the day's test runs.

The formal names:

- plain lanes (boustrophedon coverage)
- lane segments (boustrophedon decomposition, ordered by 2-opt and Or-opt local
  search)
- corner moves (local search with slide, shortcut, 2-opt and Or-opt on the
  corners)
- ruin and recreate (adaptive large neighbourhood search with simulated
  annealing)

### 24 · Faster moves

**Steps, the new patching:**

1. While tearing out the old tour, note which squares go unmowed.
2. Take an unmowed square and try 32 cutter positions around it.
3. Place the position that mows the most unmowed squares.
4. Repeat until no square is left unmowed.

**Steps, a fair test (A/B):**

1. Same lawns, the 31 test lawns.
2. Same starting tours for both versions.
3. Same time per lawn, same threads.
4. Keep the version that gains more points.

**If asked:** Up to 10 to 11 times the moves on the largest lawns. All of it is
in the Rust solver.

The next speed-up, run stamping, is on slide 26: it stamps a straight run of
positions one cutter row at a time.

The temperature bug is backup slide 30.

### 25 · The score

**Steps, the hull bound:**

1. Fill in the cutter's gaps so every row and every column is one solid run.
   That's its hull.
2. On any tour the hull mows at least what the cutter mows, so a floor for the
   hull is a floor for the cutter.
3. One step adds at most one new square per run crossing it, so the hull gains
   at most its width or height, whichever is bigger.
4. Floor = (lawn squares − hull squares) ÷ that gain. For the largest X that's
   20 a step instead of 32.

**If asked:** The area floor assumes an X mows 32 new squares a step, but its
trailing arm always mows again what the leading arm just mowed. The hull bound
uses 20 instead.

Against it the median X lawn is 23% above its floor, against 21 to 29% for the
other cutters, and the X mean score is 0.633. The closest lawn of all, d2103, is
an X lawn 4.8% above.

Against the area floor for every lawn the total would be only 141.18.

Why are 43 lawns more than 50% above their floor? They are sparse lawns: thin
strips and scattered pieces, about 28% of their bounding box against 51% for the
rest.

Lanes there are short, so lane ends dominate: a quarter of their length is past
the edge, against 9% elsewhere. Every cutter shape and every number of cutters
shows up among them, and they are not smaller or bigger than the rest.

The floor counts area only, so it can't see that a thin lawn forces overshoot;
part of that gap is likely unavoidable, but we have no bound that proves how
much.

Limitations: we tuned on 31 lawns so we may have over-fitted, and there's no
approximation guarantee.

### 26 · When to stop

**Steps, points per CPU hour:**

1. Score the 250 lawns before the run.
2. Run, and add up the CPU hours: threads × hours.
3. Score again. Points per CPU hour = points gained ÷ CPU hours.
4. Below 0.002, stop running it.

**If asked, the 0.002 line:** In the first week we logged what every mining
round paid. Round 5 (new seeds) and round 6 (annealing in the miner) each paid
about 0.002 points per CPU hour, the lowest of any round, and we stopped running
them.

So the line is the rate we had already judged not worth the machine. It's a rule
of thumb, not a derived number.

**If asked, the machine:** One desktop, AMD Ryzen 7 9800X3D, 8 cores and 16
threads at 4.7 GHz, 32 GB of memory, Windows 11. We ran 15 jobs at once.

A CPU hour is one thread busy for an hour, so a 7.5 hour night is about 115. A
full 300 s pass over the 250 lawns takes about 85 minutes.

**If asked, fairness:** The bars aren't a fair contest between ideas, since each
started from better tours. Only the last two were measured on the same tours.

### 27 · Where we stand

**If asked:** Overall, 77.6% of the length mows new lawn, 10.3% goes past the
edge, 7.4% mows again and 4.6% drives over mowed lawn. The bars use the waste
breakdown steps from slide 15.

Three cutters lose more past the edge than one, from the extra lane ends.

Lawn size moves the score a little more, 0.595 under 50,000 squares to 0.668
over a million.

Against the area floor X looked far behind, 0.377; that was the floor, not the
tours.

### 28 · Lessons

**If asked:** Python already checked only the edit, but slowly. Rust keeps a
count for every square, so a check just reads the squares under the edit.

The next step is to run the corner moves inside ruin and recreate.
