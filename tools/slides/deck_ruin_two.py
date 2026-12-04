"""Slide 'ruin-two': each cutter's territory before and after the search.

The squares cutter 1 mows are tinted blue, cutter 2's red. The figure opens on
the tour cut in two (112 and 112 steps), then crossfades to the tours after
ruin and recreate (84 and 82), so the border between the two territories
visibly moves: work handed from one cutter to the other. 112 becomes 84 at
the same moment.

    python tools/slides/deck_ruin_two.py SLIDE_FILE
"""

import re
import sys
from pathlib import Path

from deck_motion import Picture
from figures import (
    CELL,
    INK,
    OUTSIDE,
    SECOND,
    TOY,
    TWICE,
    Lawn,
    check_covers,
    length,
    load_tours,
    swept_counts,
)

TINTS = ["#BFD3EA", "#F2C9BF"]  # cutter 1 blue, cutter 2 red, both light
COLOURS = [INK, SECOND]
SWAP = 1.4  # the search's result arrives
FADE = 1.4


def territory(pic, tours, opacity_from, opacity_to):
    wide = f'stroke-width="{3 * CELL}" stroke-linejoin="miter" stroke-linecap="square" fill="none"'
    parts = [f'<path d="{pic.path(t)}" stroke="{OUTSIDE}" {wide}/>' for t in tours]
    for tour, tint in zip(tours, TINTS, strict=True):
        parts.append(
            f'<path d="{pic.path(tour)}" stroke="{tint}" {wide} clip-path="url(#lawn-{pic.tag})"/>'
        )

    counts = swept_counts(pic.lawn, tours)
    twice = {c for c, n in counts.items() if n >= 2 and c in pic.lawn.cells}
    parts.append(
        f'<g fill="{TWICE}">' + "".join(r + "/>" for r in pic.runs(twice)) + "</g>"
    )
    for tour, colour in zip(tours, COLOURS, strict=True):
        parts.append(
            f'<path d="{pic.path(tour)}" stroke="{colour}" stroke-width="3" fill="none" stroke-linejoin="round"/>'
        )
        x, y = pic.px(*tour[0])
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{colour}"/>')

    timing = (
        f'<set attributeName="opacity" to="{opacity_from}" begin="0s" dur="{SWAP}s"/>'
        f'<animate attributeName="opacity" from="{opacity_from}" to="{opacity_to}" begin="{SWAP}s" dur="{FADE}s"/>'
    )
    return f'<g opacity="{opacity_to}">{timing}{"".join(parts)}</g>'


def figure():
    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")
    before, after = load_tours("toy_2s3.segments-h"), load_tours("toy_2s3.lns")
    check_covers(toy, before, "before")
    check_covers(toy, after, "after")
    assert [length(t) for t in before] == [112, 112]
    assert [length(t) for t in after] == [84, 82]

    pic = Picture(toy, "ruin-two")
    pic.ground()
    pic.parts.append(territory(pic, before, 1, 0))
    pic.parts.append(territory(pic, after, 0, 1))
    pic.grid_lines()
    label = (
        "Two cutters' territories, blue and red: first the tour cut in two (112 and 112 steps), then after ruin and "
        "recreate (84 and 82 steps), with the border between the territories moved"
    )
    return pic.svg(779, 530, label)


def main(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    start, end = text.index("<svg"), text.index("</svg>") + len("</svg>")
    text = text[:start] + figure() + text[end:]

    # the number, the gauge and the line under it change with the figure
    text = re.sub(r'(<div class="swap" style="--at:)[0-9.]+s', rf"\g<1>{SWAP}s", text)
    text = re.sub(
        r'(<p class="unit home" style="--at:)[0-9.]+s', rf"\g<1>{SWAP}s", text
    )
    text = re.sub(r"(--from:[0-9.]+; --at:)[0-9.]+s", rf"\g<1>{SWAP}s", text)

    line = '<p class="body in" style="--i:3; margin-top:16px">Here, 84 and 82 steps: balanced, and close to the floor.</p>'
    tint = (
        line
        + '\n<p class="small in" style="--i:4; margin-top:16px">Tint: the squares each cutter mows. '
        "Watch the border between blue and red move.</p>"
    )
    if "Watch the border" not in text:
        assert text.count(line) == 1
        text = text.replace(line, tint)

    note = "<aside>The same search works with several cutters."
    if "The figure opens on" not in text:
        assert text.count(note) == 1
        text = text.replace(
            note,
            "<aside>The figure opens on the two tours cut from one (112 steps each), each cutter's squares tinted blue or "
            "red. After a moment it changes to the tours after ruin and recreate: the border between blue and red has "
            "moved, because the search handed stretches of lawn from one cutter to the other.\n\n"
            "The same search works with several cutters.",
        )
    path.write_text(text, encoding="utf-8")
    print(f"{path.name} {len(text.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main(sys.argv[1])
