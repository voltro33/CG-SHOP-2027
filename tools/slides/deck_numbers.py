"""One motion per kind of number, across the deck.

- a size: counts up (only the lawn's 476 squares keep the count);
- a tour's length: appears when the cutter gets home;
- an improvement: the old number is struck through, the new one rises;
- the distance to the floor: the gauge bar shrinks toward the floor;
- a one-time fact: no motion;
- the punchline: waits for a click.

Also calmer text entrances, the waste counts pulsing on the picture, and the
journey's four numbers counting down in one spot.

    python tools/slides/deck_numbers.py DECK_PROJECT_DIR

edits DECK_PROJECT_DIR/deck.css and the slide files under it in place.
"""

import sys
from pathlib import Path

from deck_motion import Picture, seconds_for
from figures import (
    CELL,
    INK,
    OUTSIDE,
    TOY,
    TWICE,
    Lawn,
    length,
    load_tours,
    swept_counts,
)

MOWED = "#9FD08A"

CSS = """
/* one motion per kind of number */
.in { animation: show .35s ease-out both; animation-delay: calc(var(--i, 0) * 90ms); }
.step.in { animation-name: rise; animation-duration: .5s; }
.home { animation: show .5s ease-out both; animation-delay: var(--at, 0s); }
.swap { display: flex; align-items: baseline; gap: 36px; }
.swap .old { position: relative; }
.swap .old .num { color: #B7C2CE; animation: dim .4s ease-out both; animation-delay: var(--at, 0s); }
.strike { position: absolute; left: -8px; top: 64px; width: calc(100% + 16px); height: 9px; background: #B8432F; border-radius: 4px; transform-origin: left center; animation: strike .45s ease-out both; animation-delay: var(--at, 0s); }
.swap .new { animation: rise .5s ease-out both; animation-delay: calc(var(--at, 0s) + .4s); }
.g-fill.grow { transform-origin: left center; animation: shrink 1s ease-in-out both; animation-delay: var(--at, 0s); }
.dark .num { color: #F6F3EC; }
.count { background: #1F3A5F; }
@keyframes dim { from { color: #1F3A5F; } }
@keyframes strike { from { transform: scaleX(0); } }
@keyframes shrink { from { transform: scaleX(var(--from, 0)); } }
"""


def drive_seconds(tours_name):
    return seconds_for(max(length(t) for t in load_tours(tours_name)))


def edit(path, pairs):
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (
            f"{path.name}: {text.count(old)} matches for {old[:60]!r}"
        )
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print(f"{path.name:20} {len(text.encode('utf-8')):7} bytes")


def home(number, unit_old, unit_new, at):
    """A tour's length that appears when the cutter gets home."""
    return (
        f'<p class="num n">{number}</p>\n<p class="unit">{unit_old}</p>',
        f'<p class="num home" style="--at:{at}s">{number}</p>\n<p class="unit home" style="--at:{at}s">{unit_new}</p>',
    )


def swap(before, after, at):
    return (
        f'<div class="swap" style="--at:{at}s">'
        f'<div class="old"><p class="num">{before}</p><div class="strike"></div></div>'
        f'<p class="num new">{after}</p></div>'
    )


def gauge(width, start, at):
    return (
        f'<div class="g-fill" style="width:{width}px"></div>',
        f'<div class="g-fill grow" style="--from:{start}; --at:{at}s; width:{width}px"></div>',
    )


def waste_picture():
    """The 194-step tour, finished; the orange, then the yellow, pulse once."""
    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")
    tours = load_tours("toy_1s3.segments-h")
    pic = Picture(toy, "waste")
    pic.ground()

    d = pic.path(tours[0])
    wide = f'stroke-width="{3 * CELL}" stroke-linejoin="miter" stroke-linecap="square" fill="none"'
    pulse = (
        '<animate attributeName="opacity" values="1;0.2;1" begin="{at}s" dur="1.2s"/>'
    )
    pic.parts.append(
        f'<g>{pulse.format(at=0.8)}<path d="{d}" stroke="{OUTSIDE}" {wide}/></g>'
    )
    pic.parts.append(
        f'<path d="{d}" stroke="{MOWED}" {wide} clip-path="url(#lawn-waste)"/>'
    )
    pic.grid_lines()

    counts = swept_counts(toy, tours)
    twice = {c for c, n in counts.items() if n >= 2 and c in toy.cells}
    rects = "".join(r + "/>" for r in pic.runs(twice))
    pic.parts.append(f'<g fill="{TWICE}">{pulse.format(at=2.2)}{rects}</g>')
    pic.parts.append(
        f'<path d="{d}" stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/>'
    )
    x, y = pic.px(*tours[0][0])
    pic.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{INK}"/>')
    label = (
        "The 194-step segments tour: orange where the cutter mows off the lawn or over the pond, "
        "yellow where lawn is mowed a second time; each pulses once"
    )
    return pic.svg(779, 530, label), len(twice)


def main(project):
    project = Path(project)
    slides = project / "slides"

    css = project / "deck.css"
    if "one motion per kind of number" not in css.read_text(encoding="utf-8"):
        css.write_text(
            css.read_text(encoding="utf-8").rstrip() + "\n" + CSS, encoding="utf-8"
        )

    goal = drive_seconds("toy_1s3.lns")
    lanes = drive_seconds("toy_1s3.lanes-h")
    segs = drive_seconds("toy_1s3.segments-h")
    split = drive_seconds("toy_2s3.segments-h")
    two = drive_seconds("toy_2s3.lns")

    edit(
        slides / "goal.html",
        [
            home(160, "steps, our best tour", "steps, our best tour", goal),
            gauge(362, 0, goal),
        ],
    )
    edit(
        slides / "plain-lanes.html",
        [home(212, "steps", "steps", lanes), gauge(479, 0, lanes)],
    )
    edit(
        slides / "k-cutters.html",
        [
            home(
                112,
                "steps, the longer of the two",
                "steps, the longer of the two",
                split,
            ),
            gauge(485, 0, split),
        ],
    )
    edit(
        slides / "cutters.html",
        [home(84, "steps, cutter 1 (blue)", "steps, cutter 1 (blue)", two)],
    )

    edit(
        slides / "segments.html",
        [
            (
                '<p class="num n">194</p>\n<p class="unit">steps <span class="was">(was 212)</span></p>',
                swap(212, 194, segs)
                + f'\n<p class="unit home" style="--at:{segs}s">steps</p>',
            ),
            gauge(439, round(479 / 439, 3), segs),
        ],
    )
    edit(
        slides / "ruin-two.html",
        [
            (
                '<p class="num n">84</p>\n<p class="unit">steps, the longer tour <span class="was">(was 112)</span></p>',
                swap(112, 84, two)
                + f'\n<p class="unit home" style="--at:{two}s">steps, the longer tour</p>',
            ),
            gauge(364, round(485 / 364, 3), two),
        ],
    )
    edit(
        slides / "corner-moves.html",
        [
            (
                '<p class="num">180</p>\n<p class="unit">steps <span class="was">(was 194)</span></p>',
                swap(194, 180, 0.3) + '\n<p class="unit">steps</p>',
            ),
        ],
    )
    edit(
        slides / "ruin.html",
        [
            (
                '<p class="num">160</p>\n<p class="unit">steps <span class="was">(was 180)</span>, after thousands of moves</p>',
                swap(180, 160, 12)
                + '\n<p class="unit">steps, after thousands of moves</p>',
            ),
        ],
    )

    # one-time facts stand still
    edit(slides / "driving.html", [('<p class="num n">9</p>', '<p class="num">9</p>')])

    # the waste counts pulse their colour on the picture
    svg, doubled = waste_picture()
    assert doubled == 57
    text = (slides / "waste-toy.html").read_text(encoding="utf-8")
    start = text.index('<img src="/_blob/4abe9c55551807491339ce77855f15f2"')
    end = text.index(">", start) + 1
    text = text[:start] + svg + text[end:]
    text = text.replace('<p class="num n">49</p>', '<p class="num">49</p>').replace(
        '<p class="num n">57</p>', '<p class="num">57</p>'
    )
    text = text.replace(
        "<aside>Before trying more ideas",
        "<aside>The orange squares pulse once, then the yellow ones, to show where each count sits.\n\nBefore trying more ideas",
    )
    (slides / "waste-toy.html").write_text(text, encoding="utf-8")
    print(f"waste-toy.html       {len(text.encode('utf-8')):7} bytes")

    # the journey: four numbers counting down in one spot, one per click
    steps = [
        ("Plain lanes", 212),
        ("Lane segments", 194),
        ("Corner moves", 180),
        ("Ruin and recreate", 160),
    ]
    pairs = [
        (
            f'<p class="small">{name}</p>\n<p class="big">{n}</p>',
            f'<p class="small">{name} · {n} steps</p>',
        )
        for name, n in steps
    ]
    spot = "".join(
        f'<p class="num count{" fragment" if i else ""}"{f" data-fragment-index={chr(34)}{i}{chr(34)}" if i else ""} '
        f'style="position:absolute; left:0px; top:0px; width:300px">{n}</p>'
        for i, (_, n) in enumerate(steps)
    )
    old_line = (
        '<p class="body fragment" data-fragment-index="3" style="margin-top:48px">'
    )
    pairs.append(
        (
            old_line,
            '<div style="display:flex; gap:56px; align-items:center; margin-top:40px">'
            f'<div class="stack" style="width:300px; height:140px">{spot}</div>'
            '<p class="body fragment" data-fragment-index="3">',
        )
    )
    pairs.append(
        (
            "the orange and yellow disappear panel by panel.</p>",
            "the orange and yellow disappear panel by panel.</p></div>",
        )
    )
    edit(slides / "journey.html", pairs)

    # the punchline waits for a click
    edit(
        slides / "score.html",
        [
            (
                '<p class="chartnote" style="left:1130px; top:260px; width:330px; color:#B8432F">+18.7 in one night</p>',
                '<p class="chartnote fragment" data-fragment-index="1" style="left:1130px; top:260px; width:330px; color:#B8432F">+18.7 in one night</p>',
            ),
            (
                '<p class="chartnote" style="left:1300px; top:20px; width:160px; text-align:right">141.18</p>',
                '<p class="chartnote fragment" data-fragment-index="2" style="left:1300px; top:20px; width:160px; text-align:right">141.18</p>',
            ),
            (
                "<aside>The score over the three weeks of work.",
                "<aside>Two clicks: the +18.7 label, then the final 141.18.\n\nThe score over the three weeks of work.",
            ),
        ],
    )


if __name__ == "__main__":
    main(sys.argv[1])
