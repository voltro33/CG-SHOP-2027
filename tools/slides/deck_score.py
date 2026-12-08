"""The score chart drawn left to right with CSS animations: the chart starts
blank, the first point appears, a line grows to the next point, that point
and its label appear, and so on. The one-night jump is green.

    python tools/slides/deck_score.py SLIDE_FILE
"""

import re
import sys
from pathlib import Path

INK = "#1F3A5F"
GREEN = "#2F7D1F"
GAP = "#8FA6BF"
GRID = "#D5DBD2"

# the points of the chart, as drawn on the slide: Oct 29 to Oct 31, the
# Rust port on Nov 13, the jump that night, then the climb to Nov 18
POINTS = [(60, 440), (130, 414), (200, 402.8), (1110, 397.2), (1110, 172.5),
          (1180, 123.9), (1250, 105.1), (1320, 79.4), (1390, 67.3), (1460, 65.8)]  # fmt: skip

START = 0.3
STEP = 0.35  # one ordinary segment
GAP_FADE = 0.8  # the weeks before the port, faded in rather than drawn
JUMP = 0.7


def css(begin, dur, name="show", origin=None):
    """A CSS animation on an SVG part: hidden until `begin` (`both`), done
    at `begin + dur`; stills show the plain, finished drawing."""
    where = f"transform-origin:{origin[0]}px {origin[1]}px; " if origin else ""
    return (
        f'style="{where}animation:{name} {dur}s linear both; animation-delay:{begin}s"'
    )


def segment(a, b, colour, width, begin, dur):
    """A line that grows from point `a` to point `b`."""
    return (
        f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{colour}" stroke-width="{width}" '
        f'stroke-linecap="round" vector-effect="non-scaling-stroke" {css(begin, dur, "grow", a)}/>'
    )


def dot(p, colour, at, r=8):
    return f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{colour}" {css(at, 0.2)}/>'


def chart():
    lines, dots, arrive = [], [dot(POINTS[0], INK, START)], {0: START}
    t = round(START + 0.2, 2)
    for i in range(1, len(POINTS)):
        a, b = POINTS[i - 1], POINTS[i]
        if i == 3:  # the gap before the Rust port: dashed, faded in
            lines.append(
                f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{GAP}" stroke-width="4" stroke-dasharray="12 10" '
                f'fill="none" {css(t, GAP_FADE)}/>'
            )
            t = round(t + GAP_FADE, 2)
        elif i == 4:  # the jump
            lines.append(segment(a, b, GREEN, 7, t, JUMP))
            t = round(t + JUMP, 2)
        else:
            lines.append(segment(a, b, INK, 5, t, STEP))
            t = round(t + STEP, 2)
        colour, r = (GREEN, 9) if i == 4 else (INK, 8)
        dots.append(dot(b, colour, t, r))
        arrive[i] = t
        t = round(t + 0.15, 2)  # a beat at each point before the next line

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1480 520" width="1480" height="520" '
        'aria-label="Line chart of the pessimistic score, drawn left to right: about 110 on October 29, 113.57 after '
        "the Rust port on November 13, a green jump to 132.29 the same night, then a steady climb to 141.18 on "
        f'November 18"><path d="M60 440H1480 M60 320H1480 M60 200H1480 M60 80H1480" stroke="{GRID}" '
        f'stroke-width="2" fill="none"/>' + "".join(lines) + "".join(dots) + "</svg>"
    )
    return svg, arrive


def main(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    svg, arrive = chart()
    start, end = text.index("<svg"), text.index("</svg>") + len("</svg>")
    text = text[:start] + svg + text[end:]

    # each label arrives with its point
    labels = {
        "110 · first mining run": 0,
        "113.57 · Rust port": 3,
        "132.29 · corner moves + ruin and recreate": 4,
    }
    for words, i in labels.items():
        text = re.sub(
            rf'<p class="chartnote(?: home)?" style="(?:--at:[0-9.]+s; )?([^"]*)">{re.escape(words)}</p>',
            rf'<p class="chartnote home" style="--at:{arrive[i]}s; \g<1>">{words}</p>',
            text,
        )
        assert f">{words}</p>" in text
        assert f"--at:{arrive[i]}s" in text

    # the jump's label turns green with the jump
    text = text.replace(
        'color:#B8432F">+18.7 in one night', f'color:{GREEN}">+18.7 in one night'
    )
    assert f'color:{GREEN}">+18.7 in one night' in text

    old = "<aside>Two clicks: the +18.7 label, then the final 141.18."
    new = (
        "<aside>The line draws itself from left to right, each point appearing as the line reaches it; the one-night "
        "jump is green. Then two clicks: the +18.7 label, then the final 141.18."
    )
    text = text.replace(old, new)
    assert new in text
    path.write_text(text, encoding="utf-8")
    print(
        f"{path.name} {len(text.encode('utf-8'))} bytes, line done at {max(arrive.values())}s"
    )


if __name__ == "__main__":
    main(sys.argv[1])
