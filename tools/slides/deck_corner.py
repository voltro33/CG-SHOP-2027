"""The corner-moves slide as one timed sequence, no clicks:

1. the U-turn past the edge slides back in, and 24 becomes 20 (1.6 s to 2.8 s);
2. two seconds later the whole toy tour appears, its corner waste drops away,
   and 194 becomes 180, struck through the same way.

    python tools/slides/deck_corner.py SLIDES_DIR
"""

import sys
from pathlib import Path

from deck_motion import Picture
from figures import (
    CELL,
    INK,
    OUTSIDE,
    TOY,
    TWICE,
    Lawn,
    check_covers,
    length,
    load_tours,
    swept_counts,
)

MOWED = "#9FD08A"

FIRST = 1.6  # the U-turn starts sliding
FADE = 1.2  # how long a before-and-after crossfade takes
SECOND_IN = FIRST + FADE + 2.0  # the second figure arrives two seconds later
SECOND_SWAP = SECOND_IN + 1.0  # and its waste drops a second after that


def layer(pic, tours, opacity_from, opacity_to, begin):
    """One tour, its swept area and its twice-mowed squares, faded from
    `opacity_from` to `opacity_to` at `begin`; stills show `opacity_to`."""
    wide = f'stroke-width="{3 * CELL}" stroke-linejoin="miter" stroke-linecap="square" fill="none"'
    parts = []
    for tour in tours:
        d = pic.path(tour)
        parts.append(f'<path d="{d}" stroke="{OUTSIDE}" {wide}/>')
        parts.append(
            f'<path d="{d}" stroke="{MOWED}" {wide} clip-path="url(#lawn-{pic.tag})"/>'
        )

    counts = swept_counts(pic.lawn, tours)
    twice = {c for c, n in counts.items() if n >= 2 and c in pic.lawn.cells}
    parts.append(
        f'<g fill="{TWICE}">' + "".join(r + "/>" for r in pic.runs(twice)) + "</g>"
    )

    for tour in tours:
        parts.append(
            f'<path d="{pic.path(tour)}" stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/>'
        )
        x, y = pic.px(*tour[0])
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{INK}"/>')

    timing = (
        f'<set attributeName="opacity" to="{opacity_from}" begin="0s" dur="{begin}s"/>'
        f'<animate attributeName="opacity" from="{opacity_from}" to="{opacity_to}" begin="{begin}s" dur="{FADE}s"/>'
    )
    return f'<g opacity="{opacity_to}">{timing}{"".join(parts)}</g>'


def crossfade(lawn, tag, before, after, begin, width, height, label):
    for tours, name in [(before, "before"), (after, "after")]:
        check_covers(lawn, tours, f"{tag} {name}")
    pic = Picture(lawn, tag)
    pic.ground()
    pic.parts.append(layer(pic, before, 1, 0, begin))
    pic.parts.append(layer(pic, after, 0, 1, begin))
    pic.grid_lines()
    return pic.svg(width, height, label)


def swap(before, after, at):
    return (
        f'<div class="swap sm" style="--at:{at}s">'
        f'<div class="old"><p class="big">{before}</p><div class="strike"></div></div>'
        f'<p class="big new">{after}</p><p class="unit home" style="--at:{at + 0.4}s; margin-top:0px">steps</p></div>'
    )


def main(folder):
    path = Path(folder) / "corner-moves.html"
    text = path.read_text(encoding="utf-8")

    edge = Lawn(13, 7, {(x, y) for x in range(10) for y in range(6)}, set())
    turn_before = [[(1, 1), (10, 1), (10, 4), (1, 4)]]
    turn_after = [[(1, 1), (8, 1), (8, 4), (1, 4)]]
    assert (length(turn_before[0]), length(turn_after[0])) == (24, 20)
    first = crossfade(
        edge,
        "turn",
        turn_before,
        turn_after,
        FIRST,
        640,
        373,
        "A U-turn that overshoots the lawn's edge, mowing orange squares, slides back inside: 24 steps become 20",
    )

    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")
    segments, turns = load_tours("toy_1s3.segments-h"), load_tours("toy_1s3.turns")
    assert (length(segments[0]), length(turns[0])) == (194, 180)
    second = crossfade(
        toy,
        "corners",
        segments,
        turns,
        SECOND_SWAP,
        580,
        394,
        "The whole toy tour: corner moves remove most of the orange and yellow waste at the lane ends, 194 steps become 180",
    )

    body = f"""<div style="display:flex; gap:64px; align-items:flex-start">
<div style="width:688px; display:flex; flex-direction:column">
<div class="card" style="padding:24px; height:442px; box-sizing:border-box; display:flex; align-items:center; justify-content:center">{first}</div>
<div style="margin-top:24px">{swap(24, 20, FIRST)}</div>
<p class="small" style="margin-top:16px">A U-turn that overshoots the edge (orange) slides back in.</p>
<p class="small" style="margin-top:12px">Also: take shortcuts, swap two links (2&#8209;opt), move a piece elsewhere (or&#8209;opt). Every move is checked to keep the lawn fully mowed.</p>
</div>
<div class="home" style="--at:{SECOND_IN}s; width:688px; display:flex; flex-direction:column">
<div class="card" style="padding:24px">{second}</div>
<div style="margin-top:24px">{swap(194, 180, SECOND_SWAP)}</div>
<p class="callout" style="margin-top:16px">On the contest lawns: 0.44 points per CPU hour, 60 times what polish paid.</p>
</div>
</div>
"""
    start = text.index('<div style="display:flex; gap:', text.index("</h2>"))
    end = text.index('<div class="footer">')
    text = text[:start] + body + text[end:]

    old_note = "The U-turn slides back inside the edge by itself as the slide opens. One click: the whole toy tour after all corner moves."
    new_note = (
        "No clicks; it plays in about 8 seconds. First the U-turn slides back inside the edge and 24 becomes 20. "
        "Two seconds later the whole toy tour appears, its waste at the lane ends drops away, and 194 becomes 180."
    )
    text = text.replace(old_note, new_note)
    assert new_note in text
    path.write_text(text, encoding="utf-8")
    print(f"corner-moves.html {len(text.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main(sys.argv[1])
