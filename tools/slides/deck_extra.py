"""Nine more slides for the deck, in the same moving style as deck_motion.py:
four for the talk (the order, annealing, a bigger lawn, the temperature
bug) and five backup slides for questions.

    python tools/slides/deck_extra.py SLIDES_DIR

writes the new slide files into SLIDES_DIR and prints the deck order to use.
"""

import json
import math
import sys
from pathlib import Path

from deck_motion import Picture, mowing, seconds_for
from figures import INK, SECOND, TOY, Lawn, check_covers, length, load_tours

GREY = "#5E6A78"
MUTED = "#8FA6BF"
GREEN = "#5FAE46"

LEGEND = """<div class="legend">
<div class="key"><div class="sw" style="background:#D4EBC8"></div><p class="keyt">lawn</p></div>
<div class="key"><div class="sw" style="background:#9FD08A"></div><p class="keyt">mowed</p></div>
<div class="key"><div class="sw" style="background:#A9D2EF"></div><p class="keyt">pond</p></div>
<div class="key"><div class="sw" style="background:#F4A46A"></div><p class="keyt">off the lawn</p></div>
<div class="key"><div class="sw" style="background:#F5D76E"></div><p class="keyt">mowed twice</p></div>
</div>"""


def footer(legend=False):
    return f'<div class="footer"><p class="pg"></p>{LEGEND if legend else ""}</div>'


def slide(sid, eyebrow, head, body, notes, cls=""):
    klass = f' class="{cls}"' if cls else ""
    return (
        f'<section id="{sid}"{klass} data-transition="fade">\n'
        f'<p class="eyebrow">{eyebrow}</p>\n<h2 class="head">{head}</h2>\n{body}\n<aside>{notes}</aside>\n</section>\n'
    )


# ---------------------------------------------------------------- 1. the order


def islands():
    left = {(x, y) for x in range(9) for y in range(12)}
    right = {(x, y) for x in range(21, 30) for y in range(12)}
    lawn = Lawn(30, 12, left | right, set())
    rows = [1, 4, 7, 10]

    hopping = []
    for i, y in enumerate(rows):
        ends = [(1, y), (7, y), (22, y), (28, y)]
        hopping.extend(ends if i % 2 == 0 else ends[::-1])

    first = []
    for i, y in enumerate(rows):
        first.extend([(1, y), (7, y)] if i % 2 == 0 else [(7, y), (1, y)])
    for i, y in enumerate(reversed(rows)):
        first.extend([(22, y), (28, y)] if i % 2 == 0 else [(28, y), (22, y)])
    return lawn, hopping, first


def two_opt_svg():
    """A route whose links cross, then the stretch between them reversed."""
    pts = [(40, 50), (190, 30), (330, 60), (330, 170), (190, 190), (40, 160)]
    before, after = [0, 1, 3, 2, 4, 5], [0, 1, 2, 3, 4, 5]

    def d(order):
        return "M" + " L".join(f"{pts[i][0]} {pts[i][1]}" for i in order) + " Z"

    def total(order):
        return sum(
            math.dist(pts[order[i]], pts[order[(i + 1) % len(order)]])
            for i in range(len(order))
        )

    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{INK}"/>' for x, y in pts)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 220" width="380" height="220" '
        'aria-label="A route whose links cross, then the same route with one stretch reversed so nothing crosses">'
        f'<g opacity="0"><set attributeName="opacity" to="1" begin="0s" dur="2.4s"/>'
        f'<animate attributeName="opacity" from="1" to="0" begin="2.4s" dur="0.8s"/>'
        f'<path d="{d(before)}" stroke="{SECOND}" stroke-width="5" fill="none" stroke-linejoin="round"/></g>'
        f'<g opacity="1"><set attributeName="opacity" to="0" begin="0s" dur="2.4s"/>'
        f'<animate attributeName="opacity" from="0" to="1" begin="2.4s" dur="0.8s"/>'
        f'<path d="{d(after)}" stroke="{GREEN}" stroke-width="5" fill="none" stroke-linejoin="round"/></g>'
        f"{dots}</svg>"
    )
    return svg, round(total(before)), round(total(after))


def order_slide():
    lawn, hopping, first = islands()
    hop_svg, _ = mowing(
        lawn,
        "isl-hop",
        [hopping],
        640,
        296,
        "Mowing two islands by hopping between them after every lane: 126 steps",
    )
    first_svg, _ = mowing(
        lawn,
        "isl-first",
        [first],
        640,
        296,
        "Mowing one island fully, then the other: 108 steps",
    )
    assert (length(hopping), length(first)) == (126, 108)
    opt_svg, long_route, short_route = two_opt_svg()

    body = f"""<div style="display:flex; gap:40px">
<div class="card" style="display:flex; flex-direction:column; gap:8px">{hop_svg}<p class="body"><b>126 steps</b> · hop to the other island after every lane</p></div>
<div class="card" style="display:flex; flex-direction:column; gap:8px">{first_svg}<p class="body"><b>108 steps</b> · finish one island first</p></div>
</div>
<div style="display:flex; gap:48px; align-items:center; margin-top:32px">
<div class="card" style="padding:12px">{opt_svg}</div>
<div class="side">
<p class="body"><b>2-opt:</b> reverse the stretch between two crossing links, and the crossing disappears. <b>Or-opt:</b> move one piece to a better place.</p>
<p class="small" style="margin-top:12px">Keep any change that shortens the route; when none does, shake part of it at random and search again.</p>
</div>
</div>
{footer(True)}"""
    notes = (
        "Same lawn, same lanes, two different orders. Hopping to the other island after every lane costs 126 steps; "
        "finishing one island first costs 108. The order alone changes the length by 14%.\n\n"
        "Choosing the order is itself a travelling salesman problem over the pieces. We solve it with local search: "
        "start from a reasonable order, try a small change, and keep it if the tour gets shorter. The two changes we use "
        "are 2-opt, which reverses a stretch of the order and so removes a crossing (the picture: the crossing red route "
        "becomes the green one), and or-opt, which lifts one piece out and puts it back somewhere better. When no small "
        "change helps, we scramble a small part at random and search again: iterated local search.\n\n"
        "Later we checked our order against LKH, the strongest TSP heuristic: it was at most 1% of the tour better, so the "
        "order was never the problem."
    )
    _ = (long_route, short_route)
    return slide(
        "order", "What we tried", "The order of the pieces matters.", body, notes
    )


# ---------------------------------------------------------------- 2. annealing


def annealing_slide():
    width, height = 1400, 440
    left, right, top, bottom = 40, 1360, 60, 400

    def ground(t):
        shallow = 0.30 * math.exp(-(((t - 0.24) / 0.09) ** 2))
        deep = 0.60 * math.exp(-(((t - 0.72) / 0.11) ** 2))
        return 0.85 - shallow - deep

    def point(t, lift=0.0):
        return left + t * (right - left), bottom - ground(t) * (bottom - top) - lift

    samples = [i / 200 for i in range(201)]
    curve = " L".join(f"{x:.1f} {y:.1f}" for x, y in map(point, samples))
    shallow = min((t for t in samples if t <= 0.45), key=ground)
    deep = min(samples, key=ground)
    start = 0.04

    def motion(ts, end):
        ex, ey = point(end, 22)
        return "M" + " L".join(
            f"{x - ex:.1f} {y - ey:.1f}" for x, y in (point(t, 22) for t in ts)
        )

    def ball(colour, ts, end, begin, dur):
        ex, ey = point(end, 22)
        return (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="20" fill="{colour}">'
            f'<animateMotion path="{motion(ts, end)}" begin="{begin}s" dur="{dur}s"/></circle>'
        )

    down = [start + (shallow - start) * i / 60 for i in range(61)]
    # small climbs: into the dip, a little back and forth, then over the hill
    wander = [start + (shallow - start) * i / 40 for i in range(41)]
    wander += [shallow + 0.03 * math.sin(i / 3) for i in range(30)]
    wander += [shallow + (deep - shallow) * i / 80 for i in range(81)]

    sx, sy = point(shallow)
    dx, dy = point(deep)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'aria-label="A curve of hills and valleys. A red ball that only goes downhill stops in the first shallow dip; '
        'a blue ball that may climb a little crosses the hill into the deep valley">'
        f'<path d="M{curve}" stroke="{GREY}" stroke-width="5" fill="none"/>'
        f'<text x="{sx:.0f}" y="{sy + 50:.0f}" font-size="28" font-weight="600" fill="{SECOND}" text-anchor="middle" font-family="Inter, Arial, sans-serif">only downhill: stuck</text>'
        f'<text x="{dx:.0f}" y="{dy + 50:.0f}" font-size="28" font-weight="600" fill="{INK}" text-anchor="middle" font-family="Inter, Arial, sans-serif">small climbs: the deep valley</text>'
        f'<text x="{right}" y="40" font-size="26" fill="{GREY}" text-anchor="end" font-family="Inter, Arial, sans-serif">higher = longer tour</text>'
        + ball(SECOND, down, shallow, 0.4, 2.5)
        + ball(INK, wander, deep, 0.4, 7)
        + "</svg>"
    )
    body = f"""<div class="card" style="padding:16px">{svg}</div>
<div style="display:flex; gap:48px; margin-top:32px">
<p class="body" style="flex:1"><b>Simulated annealing</b> sometimes keeps a slightly longer tour, so the search can climb out of a shallow dip.</p>
<p class="body" style="flex:1">The <b>temperature</b> sets how big a climb it accepts. It starts high and is lowered, so the search settles in the deepest valley it found.</p>
</div>
<p class="small" style="margin-top:16px">An illustration: each point on the curve stands for a tour, its height for the tour's length.</p>
{footer()}"""
    notes = (
        "Why would a search ever keep a longer tour? Picture every possible tour as a point on this landscape, where height "
        "is the tour's length. Keeping only shorter tours means always walking downhill: the red ball stops in the first "
        "dip it reaches, even though a much deeper valley lies over the hill.\n\n"
        "Simulated annealing sometimes accepts a slightly longer tour, so the blue ball can climb out of the shallow dip and "
        "find the deep valley. How big a climb it accepts is the temperature. It starts high and is lowered over the run, so "
        "the search ends up settling. The name comes from metalwork: cooling metal slowly lets it settle into a stronger "
        "structure.\n\n"
        "This is an illustration of the idea, not a measurement. Remember the temperature: it is the bug a few slides on."
    )
    return slide(
        "annealing", "What we tried", "Why keep a worse tour?", body, notes, "alt"
    )


# ---------------------------------------------------------------- 3. a bigger lawn


def scale_slide():
    park = Lawn.from_instance(TOY / "instances" / "park_1s3.instance.json")
    tours = load_tours("park_1s3.lns")
    check_covers(park, tours, "park")

    pic = Picture(park, "park")
    pic.ground()
    seconds = seconds_for(length(tours[0])) + 3
    pic.drive(tours[0], 0, seconds)
    pic.twice(tours, seconds)
    pic.line(tours[0], INK, 0, seconds, width=5)
    pic.cutter(tours[0], INK, 0, seconds)
    svg = pic.svg(
        880,
        561,
        "The park lawn, ten times the toy: 4,880 squares, four ponds, mowed by our best tour of 1,634 steps",
    )

    rows = [
        ("exact methods stop", 50, SECOND),
        ("our toy lawn", 53, MUTED),
        ("our park lawn", 542, MUTED),
        ("typical contest lawn", 926, INK),
        ("largest contest lawn", 113657, INK),
    ]
    lo, hi, span = math.log10(10), math.log10(200000), 330
    bars = "".join(
        f'<div style="display:flex; align-items:center; gap:16px"><p class="small" style="width:250px">{name}</p>'
        f'<div style="width:{max(6, round((math.log10(v) - lo) / (hi - lo) * span))}px; height:28px; background:{c}; border-radius:4px"></div>'
        f'<p class="small"><b>{v:,}&#215;</b></p></div>'
        for name, v, c in rows
    )
    body = f"""<div class="row" style="gap:48px">
<div class="card" style="padding:16px">{svg}</div>
<div class="side">
<p class="num">4,880</p>
<p class="unit">squares, four ponds · floor 1,624</p>
<p class="body" style="margin-top:24px">1,926 → 1,786 → 1,750 → <b>1,634</b> steps, with the same four ideas.</p>
<p class="small in" style="--i:3; margin-top:32px">Lawn area ÷ cutter area, log scale:</p>
<div class="in" style="--i:4; display:flex; flex-direction:column; gap:10px; margin-top:12px">{bars}</div>
</div>
</div>
{footer()}"""
    notes = (
        "The toy lawn is perfect for seeing an idea, but it hides how hard the real problem is. This is a second example "
        "lawn, ten times bigger: 4,880 squares with a ragged edge and four ponds, the same 3 by 3 cutter. Its floor is 1,624 "
        "steps. Our solver's four ideas give 1,926, 1,786, 1,750 and finally 1,634, which is what you see being mowed.\n\n"
        "And the park is still tiny. The bars show lawn area divided by cutter area. Exact methods stop around 50. Our toy "
        "lawn is 53, the park 542, a typical contest lawn 926 and the largest 113,657.\n\n"
        "So three things get harder with size: exact methods are out, the order becomes a large TSP, and checking whether a "
        "small edit still mows everything becomes expensive if you recount the whole lawn. That last point is why we "
        "rewrote the solver."
    )
    return slide(
        "bigger-lawn",
        "What we tried",
        "A bigger lawn shows the real difficulty.",
        body,
        notes,
    )


# ---------------------------------------------------------------- 4. the temperature bug


def temperature_slide():
    rows = [
        ("Our toy lawn, 160 steps", 160 * 0.0003 / 3, MUTED),
        ("Our park lawn, 1,634 steps", 1634 * 0.0003 / 3, MUTED),
        ("Shortest contest tours", 0.04, INK),
        ("Typical contest tour", 0.18, INK),
        ("Longest contest tours", 11, SECOND),
    ]
    lo, hi, span = math.log10(0.01), math.log10(20), 860

    def x(v):
        return round((math.log10(v) - lo) / (hi - lo) * span)

    bars = "".join(
        f'<div class="in" style="--i:{i + 1}; display:flex; align-items:center; gap:24px; height:56px">'
        f'<p class="body" style="width:440px">{name}</p>'
        f'<div style="width:{span}px"><div style="width:{max(8, x(v))}px; height:44px; background:{c}; border-radius:0px 6px 6px 0px"></div></div>'
        f'<p class="body"><b>{v:.2g}</b></p></div>'
        for i, (name, v, c) in enumerate(rows)
    )
    cap = 464 + x(0.3)
    body = f"""<div class="stack" style="width:1664px; height:420px">
<div style="display:flex; flex-direction:column; gap:16px">{bars}</div>
<div class="in" style="--i:7; position:absolute; left:{cap}px; top:0px; width:0px; height:380px; border-left:3px dashed {GREEN}"></div>
<p class="chartlabel in" style="--i:7; left:{cap + 12}px; top:384px; width:520px; color:#2F7D1F">the fix: cap at 0.3 cutter widths</p>
</div>
<p class="small" style="margin-top:8px">Largest climb the search accepted, in cutter widths, log scale. One move changes only a few cutter widths of tour.</p>
<p class="body in" style="--i:8; margin-top:24px">The temperature was a share of the <b>whole tour</b>. On the longest tours the search accepted almost any worse move, and wandered off.</p>
{footer()}"""
    notes = (
        "Here is why the search wandered off on the largest lawns. The temperature, how big a worse step the search "
        "accepts, was set as a share of the whole tour's length: 0.0003 of it. A single move only changes a few cutter "
        "widths of tour, whatever the tour's size.\n\n"
        "On our toy lawn that allows a climb of 0.016 cutter widths, tiny. On the park lawn, 0.16. On the shortest contest "
        "tours 0.04 and on a typical one 0.18. But on the longest tours, 11 cutter widths: bigger than most moves, so "
        "almost any worse move was accepted, and the search drifted up to 48% above its own best.\n\n"
        "The fix was to cap the starting temperature at 0.3 cutter widths, the dashed line. On the 39 hottest lawns that "
        "gave +0.58 points against +0.01 without it, in the same CPU time."
    )
    return slide(
        "temperature",
        "Tuning and results",
        "Why the search wandered off.",
        body,
        notes,
        "alt",
    )


# ---------------------------------------------------------------- the architecture


def arrive(begin, content, fill_opacity="1"):
    """A group hidden until `begin`, then faded in; stills show it."""
    return (
        f'<g opacity="{fill_opacity}"><set attributeName="opacity" to="0" begin="0s" dur="{begin}s"/>'
        f'<animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="0.5s"/>{content}</g>'
    )


def text(x, y, words, size=26, colour=INK, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}" '
        f'text-anchor="{anchor}" font-family="Inter, Arial, sans-serif">{words}</text>'
    )


def chip(x, y, w, words, colour=INK):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="23" fill="#FFFFFF" stroke="{colour}" stroke-width="2.5"/>'
        + text(x + w / 2, y + 31, words, 24, colour, 600, "middle")
    )


def architecture_slide():
    app = (
        '<rect x="10" y="10" width="960" height="620" rx="30" fill="#E6ECF2"/>'
        + text(40, 56, "app", 28, INK, 700)
        + text(
            110,
            56,
            "the mow command · menus · A/B experiments · compare page",
            24,
            GREY,
        )
    )
    adapters = (
        '<rect x="60" y="80" width="860" height="500" rx="26" fill="#F1F4EE"/>'
        + text(90, 124, "adapters", 28, INK, 700)
        + text(
            222,
            124,
            "files · official verifier · CP-SAT · best store · pictures",
            24,
            GREY,
        )
    )
    plugins = (
        '<rect x="110" y="150" width="760" height="360" rx="22" fill="#FFFFFF" stroke="#C9D3DD" stroke-width="2"/>'
        + text(845, 196, "plugins", 28, INK, 700, "end")
        + chip(260, 166, 130, "lanes", GREEN)
        + chip(410, 166, 130, "order")
        + chip(560, 166, 150, "k tours")
        + chip(150, 446, 140, "polish")
        + chip(310, 446, 220, "corner moves")
        + chip(550, 446, 280, "ruin and recreate")
    )
    domain = (
        '<rect x="150" y="232" width="680" height="190" rx="18" fill="#1F3A5F"/>'
        + text(490, 282, "domain", 30, "#F6F3EC", 700, "middle")
        + text(
            490,
            330,
            "lawn · cutter · tour · lower bounds",
            26,
            "#D5DEE8",
            400,
            "middle",
        )
        + text(
            490,
            378,
            "coverage count: 78,000 edit checks a second",
            26,
            "#FFFFFF",
            600,
            "middle",
        )
    )
    reuse_path = "M690 492 V542 H128 V189 H260"
    reuse = (
        f'<path d="{reuse_path}" stroke="{GREEN}" stroke-width="4" fill="none" stroke-dasharray="10 8"/>'
        f'<path d="M248 179 L262 189 L248 199 Z" fill="{GREEN}"/>'
        + text(
            560,
            570,
            "ruin and recreate rebuilds with the lane builder",
            24,
            "#2F7D1F",
            600,
            "middle",
        )
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 640" width="980" height="640" '
        'aria-label="The solver in four rings: the domain in the middle (lawn, cutter, tour and the coverage count), '
        "plugins around it (lanes, order, k tours, polish, corner moves, ruin and recreate), adapters around those "
        "(files, the official verifier, CP-SAT, the best store, pictures), and the app outside (the mow command, menus, "
        'A/B experiments, the compare page). A dashed line shows ruin and recreate reusing the lane builder.">'
        + arrive(1.8, app)
        + arrive(1.3, adapters)
        + arrive(0.8, plugins)
        + arrive(0.2, domain)
        + arrive(2.6, reuse)
        + "</svg>"
    )
    points = [
        "The core knows nothing about files, Python or the screen.",
        "New ideas plug in: corner moves and ruin and recreate were one plugin each, built in parallel.",
        "Pieces are shared: one coverage count serves every search.",
        "Every saved tour passes the official verifier, behind one adapter.",
    ]
    items = "".join(
        f'<p class="body in" style="--i:{i}; animation-delay:{3.0 + 0.5 * i:.1f}s">{line}</p>'
        for i, line in enumerate(points)
    )
    body = f"""<div class="row" style="gap:48px">
<div>{svg}</div>
<div class="side" style="gap:28px">{items}</div>
</div>
{footer()}"""
    notes = (
        "How we built the Rust solver, and why it mattered. The picture builds from the inside out.\n\n"
        "In the middle is the domain: what a lawn, a cutter and a tour are, the lower bounds, and the coverage count, the "
        "piece that answers 78,000 edit checks a second. Around it, every step of the solver is a plugin: building lanes, "
        "ordering them, splitting work between cutters, polish, corner moves, ruin and recreate. Around those, the "
        "adapters: everything that touches the outside world, such as the instance and solution files, the official "
        "Python verifier, the CP-SAT solver and the store of best tours. Outside is the app: the mow command, the menus, "
        "the A/B experiments and the compare page. This layout is often called hexagonal, or ports and adapters. The rule: "
        "the core knows nothing about files, Python or the screen.\n\n"
        "Why it paid off. New ideas plug in without touching the rest: corner moves and ruin and recreate were one new "
        "plugin each. On November 13 we tested six ideas in parallel, each in its own copy of the code, and the two winners "
        "went in that night: the +18.7.\n\n"
        "Pieces are reused. The dashed line: ruin and recreate rebuilds a torn-out area with the same lane builder that "
        "makes the very first tours. And the one coverage count is shared by corner moves, ruin and recreate and polish.\n\n"
        "It is safe to trust. The official verifier sits behind one adapter, so every saved tour goes through it, and the "
        "tests swap in a stand-in. Every crate was checked against outputs exported from Python before we timed it. And the "
        "best store re-reads the file on disk before replacing a best, a lesson from Python, where two runs at once once "
        "overwrote 7 better tours.\n\n"
        "The tools came almost free: the menus, the experiments and the compare page are thin apps over the same pieces."
    )
    return slide(
        "architecture", "What we tried", "How the solver is built.", body, notes, "alt"
    )


# ---------------------------------------------------------------- backup slides


def backup_lkh():
    body = f"""<div class="row" style="gap:96px">
<div style="display:flex; flex-direction:column">
<p class="num">2.6%</p>
<p class="unit">at most, shorter links between pieces with LKH</p>
<p class="num" style="margin-top:40px">≤ 1%</p>
<p class="unit">of a whole tour</p>
</div>
<div class="side">
<p class="body">LKH is the strongest known heuristic for the travelling salesman problem. We gave it our segment orders on five contest lawns.</p>
<p class="body" style="margin-top:24px">Links between pieces are 14 to 44% of a tour, so LKH's 0 to 2.6% on the links is at most about 1% of the tour.</p>
<p class="callout" style="margin-top:32px">The order was already near the best. The waste had to be in the lanes, so we stopped working on the order.</p>
</div>
</div>
{footer()}"""
    notes = (
        "Backup: why we stopped improving the order search. We ran LKH, the strongest TSP heuristic, on our segment "
        "orders for five contest lawns of 50 to 728 segments. It found links between pieces 0 to 2.6% shorter. Since "
        "links are 14 to 44% of a tour, that is at most about 1% of a whole tour. It also needs a dense distance matrix, "
        "so it doesn't scale past a few thousand segments, and it has no version for several cutters. Conclusion: the "
        "waste was in the lanes, not the order."
    )
    return slide(
        "backup-lkh", "Backup", "The order was never the problem.", body, notes, "alt"
    )


def backup_groups():
    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")
    split, _ = mowing(
        toy,
        "bk-split",
        load_tours("toy_2s3.segments-h"),
        500,
        340,
        "One tour cut in two: 112 and 112 steps",
    )
    groups, _ = mowing(
        toy,
        "bk-groups",
        load_tours("toy_2s3.groups-h"),
        500,
        340,
        "Groups, each cutter ordered as its own tour: 106 and 124 steps",
    )
    body = f"""<div style="display:flex; gap:40px; align-items:flex-start">
<div class="card" style="display:flex; flex-direction:column; gap:8px">{split}<p class="body"><b>One tour, cut in two</b> · 112 + 112</p></div>
<div class="card" style="display:flex; flex-direction:column; gap:8px">{groups}<p class="body"><b>Groups</b> · 106 + 124</p></div>
<div class="side">
<p class="body">After a cut, each cutter drives home: on real lawns <b>3.3 to 13.1%</b> of the length, about 7% typically.</p>
<p class="body" style="margin-top:20px">Groups price the trip home in from the start.</p>
<p class="callout" style="margin-top:24px">On this small lawn groups lose. On real lawns: 123 of 165 shorter, 15&#215; the points per CPU hour.</p>
</div>
</div>
{footer(True)}"""
    notes = (
        "Backup: why groups beat cutting one tour. The simple method builds one tour and cuts it into equal pieces, but "
        "each piece must then be closed: the cutter drives home. On the real lawns those return trips were 3.3 to 13.1% "
        "of the length, about 7% typically, and the order search never saw them, so results jumped around between runs.\n\n"
        "Groups give each cutter its own set of segments, priced with its trip home, and order each set as its own closed "
        "tour. On this small toy lawn the trips home are short, so groups actually lose: 124 against 112. On the large "
        "real lawns they won: 17 of 31 test lawns better, by up to 7.7%; 123 of the 165 lawns with several cutters shorter; "
        "and that mining round paid 0.073 points per CPU hour, 15 times any round since the second."
    )
    return slide(
        "backup-groups", "Backup", "Why groups beat one cut tour.", body, notes
    )


def backup_tournament():
    arms = [
        ("A · longer runs from the best", 0.145, MUTED),
        ("B · a hotter search", 0.130, MUTED),
        ("C · restart from the other construction", 0.169, GREEN),
        ("D · alternate with corner moves", 0.167, MUTED),
    ]
    bars = "".join(
        f'<div class="in" style="--i:{i + 1}; display:flex; align-items:center; gap:24px">'
        f'<p class="body" style="width:620px">{name}</p>'
        f'<div style="width:{round(v / 0.18 * 640)}px; height:44px; background:{c}; border-radius:0px 6px 6px 0px"></div>'
        f'<p class="body"><b>+{v:.3f}</b></p></div>'
        for i, (name, v, c) in enumerate(arms)
    )
    body = f"""<div style="display:flex; flex-direction:column; gap:24px">{bars}</div>
<p class="small" style="margin-top:12px">Points in 10 CPU hours each, on 15 lawns: one per cutter shape and number of cutters.</p>
<div class="row in" style="--i:6; margin-top:40px; gap:64px">
<div><p class="big">92 of 149</p><p class="unit">one- and two-cutter lawns beat their best after a restart</p></div>
<div><p class="big">+0.97</p><p class="unit">points, score 133.57</p></div>
</div>
{footer()}"""
    notes = (
        "Backup: the strategy tournament. With ruin and recreate running, we didn't know the best way to spend a night. "
        "Four strategies, 10 CPU hours each, on 15 lawns, one per cutter shape and number of cutters. Restarting from the "
        "other construction won, even though those tours started 7 to 23% longer than the bests: our bests sat in valleys "
        "that more time on the same tour could not leave. The hotter search lost.\n\n"
        "Then the restart on every one- and two-cutter lawn: it beat the best on 92 of 149, +0.97 points, score 133.57. "
        "The lawns it lost on were larger, where 10 minutes is too short to close a 12% head start."
    )
    return slide(
        "backup-tournament",
        "Backup",
        "Restarting beat searching longer.",
        body,
        notes,
        "alt",
    )


def backup_moves():
    ops = json.loads(
        (TOY / "park_1s3.lns-operators.jsonl").read_text().splitlines()[-1]
    )
    names = {
        "square-2": "Tear out a square, 2 cutter widths",
        "square-3": "Tear out a square, 3 widths",
        "square-5": "Tear out a square, 5 widths",
        "band-h": "Tear out a flat band of lanes",
        "band-v": "Tear out a tall band",
        "dead-3": "Tear out around a dead stop",
        "anchors": "Rebuild with single stops",
        "lanes-h-gap0": "Rebuild with lanes across",
        "lanes-v-gap0": "Rebuild with lanes up and down",
        "lanes-h-gap2": "… across, bridging gaps",
        "lanes-v-gap2": "… up and down, bridging gaps",
    }
    rows = [o for o in ops["operators"] if o["tries"] > 0]
    cells = "".join(
        f'<tr><td>{names[o["name"]]}</td><td style="text-align:right">{o["tries"]:,}</td>'
        f'<td style="text-align:right">{o["kept"]:,}</td><td style="text-align:right">{o["better"]:,}</td>'
        f'<td style="text-align:right">{o["best"]}</td></tr>'
        for o in rows
    )
    table = (
        '<table style="font-size:26px; border-collapse:separate; border-spacing:28px 8px; margin-left:-28px; width:1120px">'
        '<tr><th style="text-align:left">Way to tear out or rebuild</th><th style="text-align:right">Tried</th>'
        '<th style="text-align:right">Kept</th><th style="text-align:right">Shorter</th><th style="text-align:right">New best</th></tr>'
        f"{cells}</table>"
    )
    body = f"""<div class="row" style="gap:56px">
{table}
<div class="side">
<p class="num">8.5M</p>
<p class="unit">moves in {round(ops["seconds"])} seconds, one core</p>
<p class="big" style="margin-top:32px">{ops["start"]:,} → {ops["best"]:,}</p>
<p class="unit">steps on the park lawn</p>
</div>
</div>"""
    notes = (
        f"Backup: what the search really does. These are the real counts from our solver on the park lawn: "
        f"{ops['moves']:,} moves in 90 seconds on one core, taking the tour from {ops['start']:,} to {ops['best']:,} steps. "
        "Each move picks one way to tear out and one way to rebuild. Kept includes moves accepted although not shorter, "
        "the annealing rule. Square windows are measured in cutter widths. A dead stop is a cutter position that mows "
        "nothing only it mows: pure waste.\n\n"
        "The weights that pick the ways adapt as the run goes: the ones that produce good tours get picked more."
    )
    return slide(
        "backup-moves", "Backup", "What ruin and recreate really does.", body, notes
    )


def backup_gpu():
    body = f"""<div class="row" style="gap:64px">
<div class="side">
<p class="body"><b>Mining</b> is already many separate runs on every core at once.</p>
<p class="body" style="margin-top:24px"><b>The searches</b> branch at every step, and each move depends on the one before: work a GPU does badly.</p>
<p class="body" style="margin-top:24px"><b>The coverage check</b> could run on a GPU, but at 78,000 checks a second it isn't what slows us down.</p>
</div>
<div class="side">
<p class="num">0.0015</p>
<p class="unit">points per CPU hour, the last pass</p>
<p class="callout" style="margin-top:32px">Even 10 times the speed would add very little now. A better idea is worth more than more speed.</p>
</div>
</div>
{footer()}"""
    notes = (
        "Backup, for the question we expect: why not a GPU? Mining is already many independent runs on every core. Ruin "
        "and recreate and the corner moves are full of branches, and each move depends on the result of the one before, "
        "which GPUs handle badly. The coverage check could be moved to a GPU, but in Rust it already does 78,000 edit "
        "checks a second, so it isn't the bottleneck. And the returns have flattened: the last pass paid 0.0015 points per "
        "CPU hour, so even ten times the speed would add very little. The next gain needs a better idea, such as the slide "
        "move inside ruin and recreate, which already measures 0.61 points per CPU hour."
    )
    return slide("backup-gpu", "Backup", "Why not use a GPU?", body, notes, "alt")


def main(folder):
    folder = Path(folder)
    slides = {
        "order": order_slide(),
        "annealing": annealing_slide(),
        "bigger-lawn": scale_slide(),
        "temperature": temperature_slide(),
        "architecture": architecture_slide(),
        "backup-lkh": backup_lkh(),
        "backup-groups": backup_groups(),
        "backup-tournament": backup_tournament(),
        "backup-moves": backup_moves(),
        "backup-gpu": backup_gpu(),
    }
    for sid, text in slides.items():
        (folder / f"{sid}.html").write_text(text, encoding="utf-8")
        print(f"{sid:18} {len(text.encode('utf-8')):7} bytes")


if __name__ == "__main__":
    main(sys.argv[1])
