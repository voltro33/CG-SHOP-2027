"""Build the interactive story page: every lawn and tour it animates,
checked the same way as the slide figures, put into template.html.

    python tools/slides/story/build.py OUT.html [--standalone]

`--standalone` wraps the page in a full HTML document, to open from disk
(the menus' Story entry does this). Without it the page is the body the
artifact host wraps itself.

The toy and park tours are real solver results that passed the official
verifier; the small concept lawns (stamp, slide, narrow lanes, the order
example, the ruin and recreate example) are built here and checked to mow
their whole lawn, except the one rebuild meant to show a miss.
"""

import json
import re
import sys
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from figures import (  # noqa: E402
    TOY,
    Lawn,
    check_covers,
    closed,
    length,
    load_tours,
    snake,
    swept_counts,
    unit_points,
)
from figures import two_opt as figure_two_opt  # noqa: E402

# ---------------------------------------------------------------- lawns


def encode(lawn):
    """One character per cell, row by row from y = 0: 1 lawn, 2 pond, 0 neither."""
    rows = []
    for y in range(lawn.height):
        row = ""
        for x in range(lawn.width):
            if (x, y) in lawn.cells:
                row += "1"
            elif (x, y) in lawn.holes:
                row += "2"
            else:
                row += "0"
        rows.append(row)
    return {"w": lawn.width, "h": lawn.height, "rows": rows, "count": len(lawn.cells)}


def bound(lawn):
    """The area floor for a 3 x 3 cutter: first stamp 9, then 3 a step."""
    return round((len(lawn.cells) - 9) / 3)


# ---------------------------------------------------------------- tours


def solution(name):
    return load_tours(name)


def as_lists(tours):
    return [[list(p) for p in tour] for tour in tours]


def entry(lawn_name, lawn, tours, label, check=True):
    if check:
        check_covers(lawn, tours, label)
    return {
        "lawn": lawn_name,
        "tours": as_lists(tours),
        "length": max(length(t) for t in tours),
        "lengths": [length(t) for t in tours],
        "label": label,
    }


def cover_then_tour(toy):
    """The same construction as figures.cover_then_tour."""
    points = [
        (x, y)
        for x in range(1, toy.width + 1, 3)
        for y in range(1, toy.height + 1, 3)
        if toy.stamp(x, y) & toy.cells
    ]

    order = [points.pop(0)]
    while points:
        last = order[-1]
        nearest = min(points, key=lambda p: abs(p[0] - last[0]) + abs(p[1] - last[1]))
        points.remove(nearest)
        order.append(nearest)
    order = figure_two_opt(order)

    corners = []
    for (x0, y0), (x1, y1) in pairwise(closed(order)):
        corners.append((x0, y0))
        if x0 != x1 and y0 != y1:
            corners.append((x1, y0))
    return corners, order


def islands():
    """The order example of explainer.order_matters."""
    left = {(x, y) for x in range(9) for y in range(12)}
    right = {(x, y) for x in range(21, 30) for y in range(12)}
    lawn = Lawn(30, 12, left | right, set())
    rows = [1, 4, 7, 10]

    hopping = []
    for i, y in enumerate(rows):
        ends = [(1, y), (7, y), (22, y), (28, y)]
        hopping.extend(ends if i % 2 == 0 else ends[::-1])

    island_first = []
    for i, y in enumerate(rows):
        island_first.extend([(1, y), (7, y)] if i % 2 == 0 else [(7, y), (1, y)])
    for i, y in enumerate(reversed(rows)):
        island_first.extend([(22, y), (28, y)] if i % 2 == 0 else [(28, y), (22, y)])

    return lawn, hopping, island_first


# ---------------------------------------------------------------- ruin and recreate


def ruin_example():
    """A 12 x 12 lawn mowed in a poor lane order (1, 7, 4, 10), a window
    over the middle lanes, and two rebuilds: one that leaves squares
    unmowed, one in the right order that is shorter."""
    lawn = Lawn.rectangle(12, 12)

    def tour(corners):
        return [corners]

    before = [(1, 1), (10, 1), (10, 7), (1, 7), (1, 4), (10, 4), (10, 10), (1, 10)]
    missing = [(1, 1), (10, 1), (10, 3), (1, 3), (1, 6), (10, 6), (10, 10), (1, 10)]
    better = snake(10, [1, 4, 7, 10])

    low, high = 3, 8

    def in_window(p):
        return low <= p[1] <= high

    def outside(corners):
        return [p for p in unit_points(corners) if not in_window(p)]

    # the rebuilds may only change what is inside the window
    assert outside(before) == outside(missing) == outside(better)
    check_covers(lawn, tour(before), "ruin before")
    check_covers(lawn, tour(better), "ruin better")

    def runs(corners, inside):
        """Runs of points inside (or outside) the window, each with the
        neighbouring point on either side so the pieces join up."""
        points = unit_points(corners)
        n = len(points)
        pieces, run = [], []
        start = next(i for i in range(n) if in_window(points[i]) != inside)
        for step in range(1, n + 1):
            i = (start + step) % n
            p = points[i]
            if in_window(p) == inside:
                if not run:
                    run.append(points[i - 1])
                run.append(p)
            elif run:
                run.append(p)
                pieces.append(run)
                run = []
        if run:
            pieces.append(run)
        return [[list(q) for q in piece] for piece in pieces]

    def missed_with(corners):
        counts = swept_counts(lawn, tour(corners))
        return sorted(lawn.cells - set(counts))

    kept = outside(before)
    covered = set()
    for p in kept:
        covered |= lawn.stamp(*p)
    torn = sorted(lawn.cells - covered)

    gap = missed_with(missing)
    assert gap, "the bad rebuild should leave squares unmowed"

    return {
        "lawn": "ruin",
        "window": [low, high],
        "before": {"corners": [list(p) for p in before], "length": length(before)},
        "kept": runs(before, inside=False),
        "removed": runs(before, inside=True),
        "torn": [list(c) for c in torn],
        "tries": [
            {
                "pieces": runs(missing, inside=True),
                "length": length(missing),
                "missed": [list(c) for c in gap],
            },
            {
                "pieces": runs(better, inside=True),
                "length": length(better),
                "missed": [],
            },
        ],
    }, lawn


# ---------------------------------------------------------------- page


def main(out, standalone=False):
    toy = Lawn.from_instance(TOY / "instances" / "toy_1s3.instance.json")
    park = Lawn.from_instance(TOY / "instances" / "park_1s3.instance.json")
    strip = Lawn.rectangle(12, 5)
    slide_lawn = Lawn(13, 7, {(x, y) for x in range(10) for y in range(6)}, set())
    square12 = Lawn.rectangle(12, 12)
    island_lawn, hopping, island_first = islands()
    ruin, ruin_lawn = ruin_example()

    lawns = {
        "toy": encode(toy),
        "park": encode(park),
        "strip": encode(strip),
        "slide": encode(slide_lawn),
        "square12": encode(square12),
        "islands": encode(island_lawn),
        "ruin": encode(ruin_lawn),
    }
    lawns["toy"]["bound"] = bound(toy)
    lawns["park"]["bound"] = bound(park)

    cover, cover_points = cover_then_tour(toy)

    tours = {
        "sweep": entry("strip", strip, [[(2, 2), (9, 2)]], "one lane", check=False),
        "toy.lanes-h": entry(
            "toy", toy, solution("toy_1s3.lanes-h"), "plain lanes across"
        ),
        "toy.lanes-v": entry(
            "toy", toy, solution("toy_1s3.lanes-v"), "plain lanes up and down"
        ),
        "toy.segments-h": entry(
            "toy", toy, solution("toy_1s3.segments-h"), "segments across"
        ),
        "toy.segments-v": entry(
            "toy", toy, solution("toy_1s3.segments-v"), "segments up and down"
        ),
        "toy.turns": entry("toy", toy, solution("toy_1s3.turns"), "corner moves"),
        "toy.lns": entry("toy", toy, solution("toy_1s3.lns"), "ruin and recreate"),
        "toy2.segments-h": entry(
            "toy", toy, solution("toy_2s3.segments-h"), "one tour, cut in two"
        ),
        "toy2.groups-h": entry("toy", toy, solution("toy_2s3.groups-h"), "groups"),
        "toy2.lns": entry(
            "toy", toy, solution("toy_2s3.lns"), "ruin and recreate, two cutters"
        ),
        "toy.cover": entry("toy", toy, [cover], "cover then tour"),
        "park.lanes-h": entry(
            "park", park, solution("park_1s3.lanes-h"), "plain lanes across"
        ),
        "park.lanes-v": entry(
            "park", park, solution("park_1s3.lanes-v"), "plain lanes up and down"
        ),
        "park.segments-h": entry(
            "park", park, solution("park_1s3.segments-h"), "segments across"
        ),
        "park.segments-v": entry(
            "park", park, solution("park_1s3.segments-v"), "segments up and down"
        ),
        "park.turns": entry("park", park, solution("park_1s3.turns"), "corner moves"),
        "park.lns": entry("park", park, solution("park_1s3.lns"), "ruin and recreate"),
        "slide.before": entry(
            "slide",
            slide_lawn,
            [[(1, 1), (10, 1), (10, 4), (1, 4)]],
            "turn past the edge",
        ),
        "slide.after": entry(
            "slide", slide_lawn, [[(1, 1), (8, 1), (8, 4), (1, 4)]], "turn slid back in"
        ),
        "narrow.three": entry(
            "square12", square12, [snake(10, [1, 4, 7, 10])], "lanes 3 apart"
        ),
        "narrow.two": entry(
            "square12", square12, [snake(10, [1, 3, 5, 7, 9, 10])], "lanes 2 apart"
        ),
        "islands.hop": entry("islands", island_lawn, [hopping], "hop between islands"),
        "islands.first": entry(
            "islands", island_lawn, [island_first], "one island first"
        ),
    }

    operators = json.loads(
        (TOY / "park_1s3.lns-operators.jsonl").read_text().splitlines()[-1]
    )

    data = {
        "lawns": lawns,
        "tours": tours,
        "ruin": ruin,
        "cover_points": [list(p) for p in cover_points],
        "operators": operators,
        "code": code_tour(),
    }

    for name, t in tours.items():
        print(f"{name:18} {t['length']:6}  {t['lengths']}")
    print("toy bound", lawns["toy"]["bound"], "park bound", lawns["park"]["bound"])
    print(
        "ruin: before",
        ruin["before"]["length"],
        "torn",
        len(ruin["torn"]),
        "tries",
        [(t["length"], len(t["missed"])) for t in ruin["tries"]],
    )

    page = (HERE / "template.html").read_text(encoding="utf-8")
    # the formatter may put a space after the marker, so match either way
    payload = json.dumps(data, separators=(",", ":"))
    page, found = re.subn(r"/\*DATA\*/\s*null", lambda _: payload, page)
    if found != 1:
        sys.exit(f"template.html must hold the data marker once, found {found}")
    if standalone:
        head = (
            '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, '
            'viewport-fit=cover">\n</head>\n<body>\n'
        )
        page = head + page + "\n</body>\n</html>\n"
    Path(out).write_text(page, encoding="utf-8")
    print("wrote", out, len(page) // 1024, "KB")


# ---------------------------------------------------------------- code tour

ROOT = HERE.parents[2]
SOURCE = (".rs", ".py")


def source_files(path: Path) -> list[Path]:
    """The source files at `path`: the file itself, or every one below it."""
    if path.is_file():
        return [path]
    return sorted(
        p for p in path.rglob("*") if p.suffix in SOURCE and "target" not in p.parts
    )


def size(rel: str) -> dict:
    """Files and lines at a repository path; a missing path stops the build,
    so the page never describes code that is gone."""
    path = ROOT / rel
    if not path.exists():
        sys.exit(f"code.json names {rel}, which does not exist")
    files = source_files(path)
    lines = sum(len(f.read_text(encoding="utf-8").splitlines()) for f in files)
    return {"files": len(files), "lines": lines}


def code_tour() -> dict:
    """The code boxes: code.json with every Rust path checked and measured."""
    spec = json.loads((HERE / "code.json").read_text(encoding="utf-8"))

    crates = []
    for crate in spec["crates"]:
        manifest = (ROOT / crate["path"] / "Cargo.toml").read_text(encoding="utf-8")
        dependencies = manifest.split("[dependencies]")[1].split("\n[")[0]
        uses = sorted(
            {
                re.match(r"mow-[a-z]+", line)[0]
                for line in dependencies.splitlines()
                if line.startswith("mow-")
            }
        )
        crates.append({**crate, **size(crate["path"] + "/src"), "uses": uses})

    rust = [{**entry, **size(entry["path"])} for entry in spec["rust"]]
    # each Python module's Rust home today, measured, so chapters 1 to 7 can
    # show the Rust files that hold the ideas they tell
    python = [{**entry, "today_size": size(entry["today"])} for entry in spec["python"]]

    every = [p for c in crates for p in source_files(ROOT / c["path"] / "src")]
    totals = {
        "crates": len(crates),
        "files": len(every),
        "lines": sum(len(p.read_text(encoding="utf-8").splitlines()) for p in every),
        "python_files": len(spec["python"]),
        "python_lines": sum(e["lines"] for e in spec["python"]),
    }
    print("code tour:", totals)
    return {"python": python, "crates": crates, "rust": rust, "totals": totals}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--standalone"]
    if len(args) != 1:
        sys.exit("usage: build.py OUT.html [--standalone]")
    main(args[0], standalone="--standalone" in sys.argv[1:])
