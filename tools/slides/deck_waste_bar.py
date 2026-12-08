"""Slide 'still-waste': the bar where the length goes, built left to right.
Each section slides out after the one before it, and its share counts up
over exactly the time its section takes to grow.

    python tools/slides/deck_waste_bar.py SLIDE_FILE
"""

import re
import sys
from pathlib import Path

START = 0.3
# share, colour, seconds to grow: the big green section takes longer
SECTIONS = [
    ("75.4%", "#5FAE46", 1.6),
    ("11.1%", "#F4A46A", 0.6),
    ("6.8%", "#F5D76E", 0.5),
    ("6.7%", "#9AA5B1", 0.5),
]


def timeline():
    t, times = START, []
    for _share, _colour, dur in SECTIONS:
        times.append((round(t, 2), dur))
        t += dur
    return times


def main(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    times = timeline()

    # the bar: no fade on the whole, each section grows from the left in turn
    text = text.replace(
        '<div class="in" style="--i:1; display:flex; height:96px; border-radius:12px; overflow:hidden">',
        '<div style="display:flex; height:96px; border-radius:12px; overflow:hidden">',
    )
    for (share, colour, _), (at, dur) in zip(SECTIONS, times, strict=True):
        pattern = rf'<div (?:class="grow-x" )?style="(?:--at:[0-9.]+s; --d:[0-9.]+s; )?(width:\d+px; height:96px; background:{colour})"></div>'
        text, n = re.subn(
            pattern,
            rf'<div class="grow-x" style="--at:{at}s; --d:{dur}s; \g<1>"></div>',
            text,
        )
        assert n == 1, f"bar section {share}: {n} matches"

    # the numbers: each column arrives with its section, its share counting up
    text = text.replace(
        '<div class="in" style="--i:2; display:grid; grid-template-columns:repeat(4, 1fr); gap:32px; margin-top:32px">',
        '<div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:32px; margin-top:32px">',
    )
    for (share, colour, _), (at, dur) in zip(SECTIONS, times, strict=True):
        column = rf'<div (?:class="home" )?style="(?:--at:[0-9.]+s; )?display:flex; flex-direction:column; gap:8px">\n<div class="sw" style="width:28px; height:28px; background:{colour}"></div>\n<p class="mid(?: n)?"(?: style="[^"]*")?>{re.escape(share)}</p>'
        replacement = (
            f'<div class="home" style="--at:{at}s; display:flex; flex-direction:column; gap:8px">\n'
            f'<div class="sw" style="width:28px; height:28px; background:{colour}"></div>\n'
            f'<p class="mid n" style="animation-duration:{dur}s; animation-delay:{at}s">{share}</p>'
        )
        text, n = re.subn(column, lambda _m, r=replacement: r, text)
        assert n == 1, f"column {share}: {n} matches"

    note = "<aside>Where the length goes today."
    if "The bar builds from the left" not in text:
        text = text.replace(
            note,
            "<aside>The bar builds from the left, one section after another, and each share counts up as its section "
            "grows.\n\nWhere the length goes today.",
        )
    path.write_text(text, encoding="utf-8")
    end = times[-1][0] + times[-1][1]
    print(f"{path.name} {len(text.encode('utf-8'))} bytes, bar done at {end:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1])
