"""The Python-to-Rust slide in two versions, for the speaker to choose:
the old solver's real import graph on the left, the new hexagonal layout on
the right, drawn either as a honeycomb or as one large hexagon with ports.

    python tools/slides/deck_rust.py SLIDES_DIR

writes rust-honeycomb.html and rust-hexagon.html into SLIDES_DIR.
"""

import json
import math
import sys
from pathlib import Path

from deck_extra import GREEN, GREY, arrive, footer, slide, text
from figures import INK, SECOND, TOY

PANEL_W, PANEL_H = 820, 560
PALE = "#E6ECF2"
PORT = "#F1F4EE"


# ---------------------------------------------------------------- the Python package


def tangle():
    """The 26 modules of the Python solver and their 61 imports, drawn as
    they were: one folder, everything reaching into everything."""
    graph = json.loads((TOY / "python_imports.json").read_text())
    modules = graph["modules"]
    outside = set(graph["outside"])

    cols, w, h = 5, 128, 40
    spots = {}
    for i, name in enumerate(modules):
        row, col = divmod(i, cols)
        x = 30 + col * 152 + (18 if row % 2 else 0)
        y = 70 + row * 78
        spots[name] = (x, y)

    links = []
    for k, (a, b) in enumerate(graph["edges"]):
        (x1, y1), (x2, y2) = spots[a], spots[b]
        begin = 0.5 + 1.5 * k / len(graph["edges"])
        links.append(
            arrive(
                round(begin, 2),
                f'<line x1="{x1 + w / 2}" y1="{y1 + h / 2}" x2="{x2 + w / 2}" y2="{y2 + h / 2}" '
                f'stroke="{SECOND}" stroke-opacity="0.45" stroke-width="2"/>',
            )
        )

    boxes = []
    for name, (x, y) in spots.items():
        short = name.split(".")[-1].replace("_", " ")
        edge = SECOND if name in outside else GREY
        boxes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FFFFFF" stroke="{edge}" stroke-width="2"/>'
            + text(x + w / 2, y + 27, short, 18, INK, 600, "middle")
        )

    caption = text(30, 40, "one folder · 26 modules · 61 links", 26, INK, 700)
    note = text(
        30,
        545,
        "red outline: reaches the verifier or OR-Tools itself (16 of 26)",
        20,
        SECOND,
        600,
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PANEL_W} {PANEL_H}" width="760" height="519" '
        'aria-label="The Python solver: 26 modules in one folder joined by 61 import links, 16 of them reaching outside '
        'libraries themselves">'
        + "".join(links)
        + arrive(0.1, caption + "".join(boxes))
        + arrive(2.1, note)
        + "</svg>"
    )


# ---------------------------------------------------------------- hexagons


def hexagon(cx, cy, r):
    """A pointy-top hexagon."""
    corners = [
        (
            cx + r * math.cos(math.radians(-90 + 60 * k)),
            cy + r * math.sin(math.radians(-90 + 60 * k)),
        )
        for k in range(6)
    ]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + " Z"


def label(cx, cy, lines, size, colour, weight=600):
    first = cy - (len(lines) - 1) * size * 0.6 + size * 0.35
    return "".join(
        text(
            round(cx),
            round(first + i * size * 1.2),
            line,
            size,
            colour,
            weight,
            "middle",
        )
        for i, line in enumerate(lines)
    )


def slide_in(begin, dx, dy, content):
    """Hidden until `begin`, then moves into place from (dx, dy) away;
    stills show it in place."""
    return (
        f'<g opacity="1"><set attributeName="opacity" to="0" begin="0s" dur="{begin}s"/>'
        f'<animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="0.4s"/>'
        f'<animateTransform attributeName="transform" type="translate" from="{dx} {dy}" to="0 0" '
        f'begin="{begin}s" dur="0.9s"/>{content}</g>'
    )


def plugin_hex(cx, cy, r, lines, new=False):
    stroke = GREEN if new else INK
    return (
        f'<path d="{hexagon(cx, cy, r)}" fill="#FFFFFF" stroke="{stroke}" stroke-width="3.5"/>'
        + label(cx, cy, lines, 22, GREEN if new else INK)
    )


def honeycomb():
    """The domain in the middle, plugins around it, ports on the rim; two
    new plugins slide into the empty cells."""
    cx, cy, r = 445, 285, 84
    step_x, step_y = math.sqrt(3) * r, 1.5 * r

    def at(q, s):
        return cx + q * step_x + s * step_x / 2, cy + s * step_y

    centre = (
        f'<path d="{hexagon(cx, cy, r)}" fill="{INK}"/>'
        + label(cx, cy - 10, ["domain"], 26, "#F6F3EC", 700)
        + label(cx, cy + 26, ["coverage count"], 18, "#D5DEE8", 400)
    )
    old = [
        (-1, -1, ["lanes"]),
        (0, -1, ["order"]),
        (1, 0, ["k tours"]),
        (-1, 0, ["polish"]),
    ]
    new = [(-1, 1, ["corner", "moves"]), (0, 1, ["ruin and", "recreate"])]
    ports = [
        (-2, 0, "files"),
        (2, 0, "verifier"),
        (-2, -1, "CP-SAT"),
        (1, -1, "best store"),
        (-2, 1, "pictures"),
        (1, 1, "menus"),
    ]

    rim = ""
    for q, s, name in ports:
        x, y = at(q, s)
        rim += (
            f'<path d="{hexagon(x, y, r * 0.78)}" fill="{PORT}" stroke="{GREY}" stroke-width="2" stroke-dasharray="7 5"/>'
            + label(x, y, [name], 20, GREY, 600)
        )
    ring = "".join(plugin_hex(*at(q, s), r, lines) for q, s, lines in old)
    arrivals = "".join(
        slide_in(4.4 + 0.6 * i, 0, 160, plugin_hex(*at(q, s), r, lines, new=True))
        for i, (q, s, lines) in enumerate(new)
    )
    legend = text(20, 36, "hexagonal: a core, plugins, ports", 26, INK, 700) + text(
        20,
        545,
        "dashed: adapters on the ports · green: added later, nothing else moved",
        20,
        GREY,
        600,
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PANEL_W} {PANEL_H}" width="760" height="519" '
        'aria-label="The Rust solver as a honeycomb: the domain in the centre, plugins around it (lanes, order, k tours, '
        "polish), adapters on the rim (files, verifier, CP-SAT, best store, pictures, menus). Corner moves and ruin and "
        'recreate slide into empty cells without anything else moving.">'
        + arrive(2.6, legend)
        + arrive(2.6, centre)
        + arrive(3.1, ring)
        + arrive(3.6, rim)
        + arrivals
        + "</svg>"
    )


def single_hexagon():
    """One large hexagon, the application core: the domain in the middle,
    plugins inside, an adapter on each of its six sides."""
    cx, cy, big = 410, 280, 215
    core = f'<path d="{hexagon(cx, cy, big)}" fill="{PALE}" stroke="{INK}" stroke-width="4"/>'
    domain = f'<path d="{hexagon(cx, cy, 56)}" fill="{INK}"/>' + label(
        cx, cy, ["domain"], 22, "#F6F3EC", 700
    )

    def pill(x, y, wide, words, new=False):
        stroke = GREEN if new else INK
        return (
            f'<rect x="{x - wide / 2:.0f}" y="{y - 23:.0f}" width="{wide}" height="46" rx="23" fill="#FFFFFF" '
            f'stroke="{stroke}" stroke-width="3"/>'
            + text(round(x), round(y + 7), words, 20, stroke, 600, "middle")
        )

    old = pill(cx - 90, cy - 95, 150, "lanes") + pill(cx + 90, cy - 95, 150, "order")
    old += pill(cx - 120, cy, 110, "polish") + pill(cx + 120, cy, 120, "k tours")
    arrivals = slide_in(4.4, 0, 170, pill(cx - 86, cy + 95, 150, "corner moves", True))
    arrivals += slide_in(
        5.0, 0, 170, pill(cx + 90, cy + 95, 176, "ruin and recreate", True)
    )

    adapters = ["verifier", "best store", "pictures", "menus", "files", "CP-SAT"]
    ports = ""
    for k, name in enumerate(adapters):
        angle = math.radians(-60 + 60 * k)
        mx, my = cx + big * 0.866 * math.cos(angle), cy + big * 0.866 * math.sin(angle)
        ports += (
            f'<rect x="{mx - 11:.0f}" y="{my - 11:.0f}" width="22" height="22" fill="{INK}" '
            f'transform="rotate({math.degrees(angle):.0f} {mx:.0f} {my:.0f})"/>'
        )
        if math.cos(angle) > 0.9:
            ports += text(round(mx + 24), round(my + 8), name, 22, GREY, 600, "start")
        elif math.cos(angle) < -0.9:
            ports += text(round(mx - 24), round(my + 8), name, 22, GREY, 600, "end")
        else:
            reach = big * 0.866 + 48
            ports += label(
                cx + reach * math.cos(angle),
                cy + reach * math.sin(angle),
                [name],
                22,
                GREY,
                600,
            )
    legend = text(
        20, 36, "hexagonal: one core, ports on its sides", 26, INK, 700
    ) + text(
        20,
        545,
        "squares: ports, adapters outside · green: added later, nothing else moved",
        20,
        GREY,
        600,
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PANEL_W} {PANEL_H}" width="760" height="519" '
        'aria-label="The Rust solver as one hexagon: the domain in the middle, plugins inside the core (lanes, order, '
        "polish, k tours), and an adapter on each side (verifier, best store, pictures, menus, files, CP-SAT). Corner "
        'moves and ruin and recreate slide in without anything else moving.">'
        + arrive(2.6, legend)
        + arrive(2.6, core + domain)
        + arrive(3.1, old)
        + arrive(3.6, ports)
        + arrivals
        + "</svg>"
    )


# ---------------------------------------------------------------- the slide


NOTES = """From Python to Rust: a rewrite, and a redesign. The left side builds first: our Python solver, drawn from its real imports.

The Python solver didn't follow a named architecture. It was a flat package, sometimes called script-style: 26 modules in one folder, importing each other directly, 61 links in all. 16 of the 26 reached outside libraries themselves, the organisers' verifier or OR-Tools. The miner, for example, imported the official verifier inside its own scheduling code. When that kind of structure keeps growing unplanned, engineers call it a big ball of mud. Ours wasn't that bad, but every new idea meant touching several files, and testing one piece meant running the others.

The right side is the Rust solver, built hexagonal, also called ports and adapters. {shape} The rule: the core knows nothing about files, Python or the screen. Everything outside plugs into a port through an adapter.

What it gained us. One: each new idea was one new piece. Watch the two green pieces slide in, corner moves and then ruin and recreate, and nothing else moves. On November 13 we tested six ideas in parallel, each in its own copy of the code, and the winners went in that night: the +18.7. Two: pieces are shared. Ruin and recreate rebuilds a torn-out area with the same lane builder that makes the first tours, and one coverage count serves every search. Three: it is safe to trust. The official verifier sits behind one port, so every saved tour passes it, and tests plug in a stand-in. The best store re-reads the file on disk before replacing a best, a lesson from Python, where two runs at once overwrote 7 better tours. Four: the tools came almost free. The menus, the A/B experiments and the compare page are thin apps over the same pieces.

And the speed. Every piece was checked against Python's outputs before it was timed. Coverage checks got 280 times faster, ordering 110 to 3,300 times, and the check that matters most, whether an edit still mows everything, went from 2.25 a second to 78,000. The same mining took 85 CPU hours instead of 307. But the score only moved from 113.10 to 113.57, because the same tours came out. The speed paid off only once a search could spend it, which is the next two slides: the two green pieces."""

SHAPES = {
    "honeycomb": "In the middle is the domain: what a lawn, a cutter and a tour are, and the coverage count. Around it, each step of the solver is a plugin, here lanes, order, k tours and polish. On the rim are the ports, with an adapter on each: files, the verifier, CP-SAT, the best store, pictures and the menus.",
    "hexagon": "The big hexagon is the core. In its middle is the domain: what a lawn, a cutter and a tour are, and the coverage count. Inside the core, each step of the solver is a plugin: lanes, order, polish, k tours. Each side of the hexagon is a port, and outside it sits an adapter: the verifier, the best store, pictures, the menus, files and CP-SAT.",
}


def rust_slide(sid, right):
    body = f"""<div style="display:flex; gap:24px; align-items:center">
<div class="card" style="padding:8px">{tangle()}</div>
<p class="mid in" style="animation-delay:2.3s; color:{GREY}">→</p>
<div class="card" style="padding:8px">{right}</div>
</div>
<p class="body in" style="animation-delay:5.8s; margin-top:28px">Same tours, <b>3.6&#215; less CPU</b> · edit checks <b>2.25 → 78,000</b> a second · each new idea is <b>one new piece</b></p>
{footer()}"""
    shape = "honeycomb" if sid.endswith("honeycomb") else "hexagon"
    notes = NOTES.replace("{shape}", SHAPES[shape])
    return slide(
        sid,
        "What we tried",
        "From Python to Rust: a rewrite and a redesign.",
        body,
        notes,
        "alt",
    )


def main(folder):
    folder = Path(folder)
    slides = {
        "rust-honeycomb": rust_slide("rust-honeycomb", honeycomb()),
        "rust-hexagon": rust_slide("rust-hexagon", single_hexagon()),
    }
    for sid, content in slides.items():
        (folder / f"{sid}.html").write_text(content, encoding="utf-8")
        print(f"{sid:16} {len(content.encode('utf-8')):7} bytes")


if __name__ == "__main__":
    main(sys.argv[1])
