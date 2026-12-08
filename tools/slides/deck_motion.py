"""Moving diagrams for the Slides deck: each lawn picture redrawn as an
inline SVG in which the cutter drives its real tour, the swept area
fills in behind it, and the waste (orange, yellow) appears as it is made.

The swept area is the tour drawn as a stroke three cells wide with square
joins: exactly the squares a 3 x 3 cutter passes over. Green is that stroke
clipped to the lawn, orange the same stroke everywhere else. Lawn squares
mowed twice light up when the drive ends.

    python tools/slides/deck_motion.py SLIDES_DIR

rewrites the slide files in SLIDES_DIR (a local copy of project/slides/).
"""

import sys
from pathlib import Path

from figures import (
    CELL,
    INK,
    LAWN,
    LAWN_LINE,
    MARGIN,
    MISSED,
    OUTSIDE,
    POND,
    SECOND,
    TOY,
    TWICE,
    Lawn,
    check_covers,
    length,
    load_tours,
    swept_counts,
    unit_points,
)

MOWED = "#9FD08A"
FAINT = "#9AA5B1"
BACK = "#FFFFFF"


def hold(total, start):
    """Keep a line undrawn until its animation starts: before `begin`, SMIL
    shows the element's own (finished) look."""
    if start <= 0:
        return ""
    return f'<set attributeName="stroke-dashoffset" to="{total}" begin="0s" dur="{start}s"/>'


class Picture:
    """One lawn, one margin cell around it, in the figures' pixel grid."""

    def __init__(self, lawn, tag, pad=1):
        self.lawn = lawn
        self.tag = tag
        self.pad = pad
        self.cols = lawn.width + 2 * pad
        self.rows = lawn.height + 2 * pad
        self.parts = []

    def size(self):
        return self.cols * CELL + 2 * MARGIN, self.rows * CELL + 2 * MARGIN

    def px(self, x, y):
        """Pixel of the centre of cell (x, y)."""
        return (
            MARGIN + (x + self.pad + 0.5) * CELL,
            MARGIN + (self.rows - (y + self.pad) - 0.5) * CELL,
        )

    def corner(self, x, y):
        """Pixel of the top left corner of cell (x, y)."""
        return MARGIN + (x + self.pad) * CELL, MARGIN + (
            self.rows - (y + self.pad) - 1
        ) * CELL

    def runs(self, cells):
        """Cells merged into horizontal runs, as rect tags without fill."""
        rects = []
        for y in range(self.lawn.height):
            x = 0
            while x < self.lawn.width:
                if (x, y) not in cells:
                    x += 1
                    continue
                start = x
                while (x, y) in cells:
                    x += 1
                left, top = self.corner(start, y)
                rects.append(
                    f'<rect x="{left:g}" y="{top:g}" width="{(x - start) * CELL}" height="{CELL}"'
                )
        return rects

    def ground(self):
        w, h = self.size()
        self.parts.append(f'<rect width="{w}" height="{h}" fill="{BACK}"/>')
        self.parts += [r + f' fill="{LAWN}"/>' for r in self.runs(self.lawn.cells)]
        self.parts += [r + f' fill="{POND}"/>' for r in self.runs(self.lawn.holes)]
        clip = "".join(r + "/>" for r in self.runs(self.lawn.cells))
        self.parts.append(f'<clipPath id="lawn-{self.tag}">{clip}</clipPath>')

    def grid_lines(self):
        x0, y0 = MARGIN, MARGIN
        w, h = self.cols * CELL, self.rows * CELL
        lines = [f"M{x0 + i * CELL} {y0}v{h}" for i in range(self.cols + 1)]
        lines += [f"M{x0} {y0 + j * CELL}h{w}" for j in range(self.rows + 1)]
        self.parts.append(
            f'<path d="{" ".join(lines)}" stroke="{LAWN_LINE}" stroke-width="0.6" fill="none"/>'
        )

    def path(self, corners):
        points = [self.px(x, y) for x, y in corners]
        return "M" + " L".join(f"{a:g} {b:g}" for a, b in points) + " Z"

    def drive(self, corners, start, seconds):
        """The swept area, the tour line and the cutter, all moving together."""
        d = self.path(corners)
        total = length(corners) * CELL
        reveal = (
            f'stroke-dasharray="{total} {total}" stroke-dashoffset="0">{hold(total, start)}'
            f'<animate attributeName="stroke-dashoffset" from="{total}" to="0" begin="{start}s" dur="{seconds}s"/></path>'
        )
        wide = f'stroke-width="{3 * CELL}" stroke-linejoin="miter" stroke-linecap="square" fill="none"'
        self.parts.append(f'<path d="{d}" stroke="{OUTSIDE}" {wide} {reveal}')
        self.parts.append(
            f'<path d="{d}" stroke="{MOWED}" {wide} clip-path="url(#lawn-{self.tag})" {reveal}'
        )
        return d, total

    def line(self, corners, colour, start, seconds, width=3.0):
        d = self.path(corners)
        total = length(corners) * CELL
        self.parts.append(
            f'<path d="{d}" stroke="{colour}" stroke-width="{width}" fill="none" stroke-linejoin="round" '
            f'stroke-dasharray="{total} {total}" stroke-dashoffset="0">{hold(total, start)}'
            f'<animate attributeName="stroke-dashoffset" from="{total}" to="0" begin="{start}s" dur="{seconds}s"/></path>'
        )
        sx, sy = self.px(*corners[0])
        self.parts.append(f'<circle cx="{sx:g}" cy="{sy:g}" r="5" fill="{colour}"/>')

    def cutter(self, corners, colour, start, seconds):
        """A 3 x 3 box that rides along the tour, resting at its start."""
        sx, sy = self.px(*corners[0])
        rel = [(a - sx, b - sy) for a, b in (self.px(x, y) for x, y in corners)]
        motion = "M" + " L".join(f"{a:g} {b:g}" for a, b in rel) + " Z"
        half = 1.5 * CELL
        self.parts.append(
            f'<rect x="{sx - half:g}" y="{sy - half:g}" width="{3 * CELL}" height="{3 * CELL}" '
            f'fill="{colour}" fill-opacity="0.18" stroke="{colour}" stroke-width="2.5">'
            f'<animateMotion path="{motion}" begin="{start}s" dur="{seconds}s"/></rect>'
        )

    def twice(self, tours, at):
        """Lawn squares mowed twice: hidden while the cutters drive, then shown."""
        counts = swept_counts(self.lawn, tours)
        cells = {c for c, n in counts.items() if n >= 2 and c in self.lawn.cells}
        rects = "".join(r + "/>" for r in self.runs(cells))
        self.parts.append(
            f'<g fill="{TWICE}" opacity="1"><set attributeName="opacity" to="0" begin="0s" dur="{at}s"/>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{at}s" dur="0.6s"/>{rects}</g>'
        )
        return len(cells)

    def svg(self, width, height, label):
        w, h = self.size()
        body = "".join(self.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{width}" height="{height}" '
            f'aria-label="{label}">{body}</svg>'
        )


def seconds_for(steps):
    """A drive takes about 6 to 9 seconds, longer tours a little longer."""
    return round(min(9.0, 4.0 + steps / 45), 1)


def mowing(lawn, tag, tours, width, height, label, start=0.0):
    """The standard moving picture: every cutter drives its tour at once."""
    check_covers(lawn, tours, tag)
    pic = Picture(lawn, tag)
    pic.ground()

    longest = max(length(t) for t in tours)
    seconds = seconds_for(longest)
    colours = [INK, SECOND]
    for tour in tours:
        pic.drive(tour, start, round(seconds * length(tour) / longest, 2))
    pic.grid_lines()
    doubled = pic.twice(tours, start + seconds)
    for tour, colour in zip(tours, colours, strict=False):
        pic.line(tour, colour, start, round(seconds * length(tour) / longest, 2))
    for tour, colour in zip(tours, colours, strict=False):
        pic.cutter(tour, colour, start, round(seconds * length(tour) / longest, 2))
    return pic.svg(width, height, label), doubled


def outline(lawn, tag, tours, width, height, label, seconds):
    """Only the lawn and the tour line drawing itself, for the cover."""
    pic = Picture(lawn, tag)
    pic.ground()
    pic.grid_lines()
    for tour in tours:
        pic.line(tour, INK, 0.2, seconds, width=3.5)
    return pic.svg(width, height, label)


def ruin(lawn, width, height):
    """The corner-moves tour; a window; the window torn out (red); then the
    tour after the search drawing itself."""
    before = load_tours("toy_1s3.turns")[0]
    after = load_tours("toy_1s3.lns")[0]
    x0, y0, x1, y1 = 2, 9, 10, 17

    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    points = unit_points(before)
    mowed = set()
    for p in points:
        if not inside(p):
            mowed |= lawn.stamp(*p)
    torn = lawn.cells - mowed

    pic = Picture(lawn, "ruin")
    pic.ground()
    pic.grid_lines()

    # 1. the tour (0 s), dimmed as the window is torn out (2.6 s), gone at 6 s
    d = pic.path(before)
    pic.parts.append(
        f'<g opacity="0"><set attributeName="opacity" to="1" begin="0s" dur="2.6s"/>'
        f'<animate attributeName="opacity" from="1" to="0.3" begin="2.6s" dur="0.5s"/>'
        f'<set attributeName="opacity" to="0.3" begin="3.1s" dur="2.3s"/>'
        f'<animate attributeName="opacity" from="0.3" to="0" begin="5.4s" dur="0.6s"/>'
        f'<path d="{d}" stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/></g>'
    )

    # 2. the window (1.2 s) and 3. the red squares (2.6 s), both gone at 6 s
    left, top = pic.corner(x0 - 1, y1 + 1)
    right, bottom = pic.corner(x1 + 1, y0 - 1)
    box = (
        f'<rect x="{left:g}" y="{top:g}" width="{right - left + CELL:g}" height="{bottom - top + CELL:g}" '
        f'fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="10 7"/>'
    )
    red = "".join(r + "/>" for r in pic.runs(torn))
    for begin, content in [(1.2, box), (2.6, f'<g fill="{MISSED}">{red}</g>')]:
        pic.parts.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="0.5s"/>'
            f'<set attributeName="opacity" to="1" begin="{begin + 0.5}s" dur="{5.5 - begin}s"/>'
            f'<animate attributeName="opacity" from="1" to="0" begin="6s" dur="0.6s"/>{content}</g>'
        )

    # 4. the tour after the search draws itself (6 s to 12 s)
    pic.line(after, INK, 6.0, 6.0, width=3.0)

    label = "The corner-moves tour, a window torn out of it leaving red unmowed squares, then the 160-step tour after the search"
    return pic.svg(width, height, label), len(torn), length(before), length(after)


def slide_turn(width, height):
    """A U-turn past the edge sliding back in: 24 steps, then 20."""
    lawn = Lawn(13, 7, {(x, y) for x in range(10) for y in range(6)}, set())
    before = [(1, 1), (10, 1), (10, 4), (1, 4)]
    after = [(1, 1), (8, 1), (8, 4), (1, 4)]
    check_covers(lawn, [after], "slide after")

    pic = Picture(lawn, "slide")
    pic.ground()
    wide = f'stroke-width="{3 * CELL}" stroke-linejoin="miter" fill="none"'

    def layer(tour, show_from, show_to):
        d = pic.path(tour)
        timing = (
            f'<set attributeName="opacity" to="{show_from}" begin="0s" dur="1.6s"/>'
            f'<animate attributeName="opacity" from="{show_from}" to="{show_to}" begin="1.6s" dur="1.2s"/>'
        )
        return (
            f'<g opacity="{show_to}">{timing}'
            f'<path d="{d}" stroke="{OUTSIDE}" {wide}/>'
            f'<path d="{d}" stroke="{MOWED}" {wide} clip-path="url(#lawn-slide)"/>'
            f'<path d="{d}" stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/></g>'
        )

    pic.parts.append(layer(before, 1, 0))
    pic.parts.append(layer(after, 0, 1))
    pic.grid_lines()
    label = "A U-turn that overshoots the lawn's edge, mowing orange squares, slides back inside: 24 steps become 20"
    return pic.svg(width, height, label)


def tsp_tour(svg_text):
    """The TSP picture on the 'hard' slide: its tour draws itself."""
    marker = 'stroke="#1F3A5F" stroke-width="4" fill="none" stroke-linejoin="round"/>'
    total = 3000
    animated = (
        f'stroke="#1F3A5F" stroke-width="4" fill="none" stroke-linejoin="round" '
        f'stroke-dasharray="{total} {total}" stroke-dashoffset="0">'
        f'<animate attributeName="stroke-dashoffset" from="{total}" to="0" begin="0.3s" dur="4s"/></path>'
    )
    assert svg_text.count(marker) == 1
    return svg_text.replace(marker, animated)


# ---------------------------------------------------------------- slides


def replace_once(text, old, new, name):
    assert text.count(old) == 1, (
        f"{name}: expected one match for {old[:70]!r}, found {text.count(old)}"
    )
    return text.replace(old, new)


def img_tag(text, blob):
    start = (
        text.index(f'<img src="/_blob/{blob}"')
        if f'<img src="/_blob/{blob}"' in text
        else None
    )
    if start is None:
        start = text.index(f'src="/_blob/{blob}"')
        start = text.rindex("<img", 0, start)
    end = text.index(">", start) + 1
    return text[start:end]


def main(folder):
    folder = Path(folder)
    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")

    def read(name):
        return (folder / f"{name}.html").read_text(encoding="utf-8")

    def write(name, text):
        (folder / f"{name}.html").write_text(text, encoding="utf-8")
        size = len(text.encode("utf-8"))
        print(f"{name:14} {size:7} bytes")

    # cover: the best tour draws itself, faintly, behind the title
    text = read("cover")
    svg = outline(
        toy,
        "cover",
        load_tours("toy_1s3.lns"),
        1000,
        680,
        "Our best tour on the toy lawn drawing itself",
        9,
    )
    old = img_tag(text, "d5e32c1b52ffa0ab13a5659c7561b110")
    new = f'<div style="position:absolute; left:792px; top:200px; width:1000px; height:680px; opacity:0.28">{svg}</div>'
    write("cover", replace_once(text, old, new, "cover"))

    # one moving picture per tour slide
    singles = [
        (
            "goal",
            "e492a29594926228d9da4e362345ba7c",
            "toy_1s3.lns",
            802,
            530,
            "Our best tour on the toy lawn: the cutter drives one closed loop of 160 steps and mows every square",
        ),
        (
            "plain-lanes",
            "26c0ffd5e47150ecd8bd6bde0061190d",
            "toy_1s3.lanes-h",
            779,
            530,
            "Plain lanes on the toy lawn: the cutter drives long rows, mowing over the pond and past the edges (orange), then lawn mowed twice lights up yellow",
        ),
        (
            "segments",
            "4abe9c55551807491339ce77855f15f2",
            "toy_1s3.segments-h",
            779,
            530,
            "Lane segments on the toy lawn: the cutter skips the pond; less orange and yellow than plain lanes",
        ),
        (
            "k-cutters",
            "baf45d794a704f7d27a08cbd27fccbac",
            "toy_2s3.segments-h",
            779,
            530,
            "Two cutters drive at once: one tour cut into two closed loops of 112 steps each",
        ),
        (
            "ruin-two",
            "7589ef23d87a7071d630ea5c86a6d76b",
            "toy_2s3.lns",
            779,
            530,
            "Two cutters after ruin and recreate drive at once: 84 and 82 steps",
        ),
    ]
    for name, blob, tours_name, w, h, label in singles:
        text = read(name)
        svg, doubled = mowing(toy, name, load_tours(tours_name), w, h, label)
        write(name, replace_once(text, img_tag(text, blob), svg, name))
        print(f"   {tours_name}: {doubled} lawn squares mowed twice")

    # cutters: cutter 1 and cutter 2 drive together
    text = read("cutters")
    stack_start = text.index('<div class="stack"')
    stack_end = text.index(
        "</div>", text.index("71ac914456a3a6bd860d135d10aaaeb5")
    ) + len("</div>")
    svg, _ = mowing(
        toy,
        "cutters",
        load_tours("toy_2s3.lns"),
        802,
        530,
        "Two cutters drive at once, blue and red, and together mow the whole lawn",
    )
    text = text[:stack_start] + svg + text[stack_end:]
    text = replace_once(
        text,
        "Click once to bring in cutter 2.\n\n",
        "Both cutters drive at once when the slide opens. Click once for cutter 2's number.\n\n",
        "cutters",
    )
    write("cutters", text)

    # corner moves: the U-turn slides back in by itself
    text = read("corner-moves")
    stack_start = text.index('<div class="stack"')
    stack_end = text.index(
        "</div>", text.index("0e7a76c2af81bd65e009f836d71132a6")
    ) + len("</div>")
    text = text[:stack_start] + slide_turn(446, 260) + text[stack_end:]
    text = replace_once(
        text,
        '<p class="mid fragment" data-fragment-index="1" style="margin-top:16px">24 → 20 steps</p>',
        '<p class="mid in" style="--i:0; animation-delay:2.4s; margin-top:16px">24 → 20 steps</p>',
        "corner-moves",
    )
    text = text.replace('data-fragment-index="2"', 'data-fragment-index="1"')
    text = replace_once(
        text,
        "First click: the U-turn slides back inside the edge. Second click: the whole toy tour after all corner moves.",
        "The U-turn slides back inside the edge by itself as the slide opens. One click: the whole toy tour after all corner moves.",
        "corner-moves",
    )
    write("corner-moves", text)

    # ruin and recreate: one timeline, with the steps arriving in time with it
    text = read("ruin")
    stack_start = text.index('<div class="stack"')
    stack_end = text.index(
        "</div>", text.index("e492a29594926228d9da4e362345ba7c")
    ) + len("</div>")
    svg, torn, before_len, after_len = ruin(toy, 802, 530)
    assert (before_len, after_len) == (180, 160)
    text = text[:stack_start] + svg + text[stack_end:]
    steps = [
        (
            '<p class="step fragment" data-fragment-index="1" style="margin-top:12px">2 · Mark a window.</p>',
            '<p class="step in" style="animation-delay:1.2s; margin-top:12px">2 · Mark a window.</p>',
        ),
        (
            '<p class="step fragment" data-fragment-index="2" style="margin-top:12px">3 · Tear it out: 55 squares unmowed.</p>',
            f'<p class="step in" style="animation-delay:2.6s; margin-top:12px">3 · Tear it out: {torn} squares unmowed.</p>',
        ),
        (
            '<p class="step fragment" data-fragment-index="3" style="margin-top:12px">4 · Lay new tour; keep it if shorter.</p>',
            '<p class="step in" style="animation-delay:4.2s; margin-top:12px">4 · Lay new tour; keep it if shorter.</p>',
        ),
        (
            '<div class="fragment" data-fragment-index="3" style="display:flex; flex-direction:column; margin-top:32px">',
            '<div class="in" style="animation-delay:6s; display:flex; flex-direction:column; margin-top:32px">',
        ),
    ]
    for old, new in steps:
        text = replace_once(text, old, new, "ruin")
    text = replace_once(
        text,
        "Three clicks: the window, the tear, and the result.",
        "No clicks: the picture plays by itself in about 12 seconds, with each step arriving as it happens: the window, the tear, and the tour after the search.",
        "ruin",
    )
    text = text.replace(
        "Now 55 lawn squares are unmowed (red).",
        f"Now {torn} lawn squares are unmowed (red).",
    )
    write("ruin", text)

    # hard: the TSP tour draws itself
    text = read("hard")
    start = text.index("<svg")
    end = text.index("</svg>") + len("</svg>")
    write("hard", text[:start] + tsp_tour(text[start:end]) + text[end:])

    # score: the line draws itself, the jump last
    text = read("score")
    text = score_motion(text)
    write("score", text)


def score_motion(text):
    """Draw the score line left to right: before the port, the gap, the jump, the climb."""
    pieces = [
        (
            '<path d="M60 440 L130 414 L200 402.8" stroke="#1F3A5F" stroke-width="5" fill="none" stroke-linejoin="round"/>',
            0.3,
            0.8,
            200,
        ),
        (
            '<path d="M200 402.8 L1110 397.2" stroke="#8FA6BF" stroke-width="4" stroke-dasharray="12 10" fill="none"/>',
            None,
            None,
            None,
        ),
        (
            '<path d="M1110 397.2 L1110 172.5" stroke="#B8432F" stroke-width="7" fill="none"/>',
            1.6,
            0.6,
            230,
        ),
        (
            '<path d="M1110 172.5 L1180 123.9 L1250 105.1 L1320 79.4 L1390 67.3 L1460 65.8" stroke="#1F3A5F" stroke-width="5" fill="none" stroke-linejoin="round"/>',
            2.3,
            1.4,
            420,
        ),
    ]
    for old, begin, dur, total in pieces:
        if begin is None:
            new = old.replace(
                "/>",
                '><set attributeName="opacity" to="0" begin="0s" dur="0.9s"/>'
                '<animate attributeName="opacity" from="0" to="1" begin="0.9s" dur="0.6s"/></path>',
            )
            new = new.replace("<path ", '<path opacity="1" ', 1)
        else:
            new = old.replace(
                "/>",
                f' stroke-dasharray="{total} {total}" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" '
                f'from="{total}" to="0" begin="{begin}s" dur="{dur}s"/></path>',
            )
        text = replace_once(text, old, new, "score")
    return text


if __name__ == "__main__":
    main(sys.argv[1])
