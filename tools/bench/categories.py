"""Lawn categories, a test set drawn from each, and reports by category.

An idea can lose on all 250 lawns and still be the best tool for one kind of
lawn, so every test is read per category. Categories are fixed up front, from
the two things the waste breakdown says matter most: how sparse the lawn is
and how big it is. Within a category the picks spread over k and cutter kind.

    python tools/bench/categories.py pick   [--catalog data/rust/catalog.csv] [--test 4] [--holdout 3] [--seed 2027]
    python tools/bench/categories.py report AFTER_DIR [BEFORE_DIR] [--set test|holdout|all] [--cpu-hours H]

`pick` writes data/bench-categories.csv (every lawn, its category, and which
set it is in), data/bench-test.txt and data/bench-holdout.txt; the two lists
plug into `mow lns --bench FILE` and `mow turns --bench FILE`.

`report` compares the tours in AFTER_DIR with BEFORE_DIR (default
data/rust/best), lawn by lawn, and sums the points by category, by k and by
cutter kind. Points are (bound / length)^2 with the catalog's lower bound,
the same as the score.
"""

import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

CATALOG = DATA / "rust" / "catalog.csv"
CATEGORIES = DATA / "bench-categories.csv"
SETS = {"test": DATA / "bench-test.txt", "holdout": DATA / "bench-holdout.txt"}

KINDS = {"s": "square", "l": "diamond", "d": "clipped", "p": "plus", "x": "X"}


def fill_class(fill):
    if fill < 0.35:
        return "sparse"
    if fill < 0.55:
        return "mid"
    return "dense"


def size_class(cells):
    if cells < 50_000:
        return "small"
    if cells < 1_000_000:
        return "medium"
    return "large"


def kind_of(uid):
    # the suffix is k, then the cutter letter, then its size: ..._3x10
    return KINDS[uid.rsplit("_", 1)[1][1]]


def read_catalog(path):
    with Path(path).open() as f:
        rows = list(csv.DictReader(f))

    return [
        {
            "instance": row["instance"],
            "category": f"{fill_class(float(row['fill']))}-{size_class(int(row['cells']))}",
            "k": int(row["k"]),
            "kind": kind_of(row["instance"]),
            "cells": int(row["cells"]),
            "bound": int(row["lower_bound"]),
        }
        for row in rows
    ]


def flag(args, name, default):
    return args[args.index(name) + 1] if name in args else default


# -- pick ---------------------------------------------------------------------


def spread(lawns, rng):
    """The lawns in an order that cycles through k, then cutter kind."""
    by_k = defaultdict(list)
    for lawn in lawns:
        by_k[lawn["k"]].append(lawn)

    queues = []
    for k in sorted(by_k):
        group = by_k[k]
        rng.shuffle(group)

        # within one k, round-robin over the cutter kinds
        by_kind = defaultdict(list)
        for lawn in group:
            by_kind[lawn["kind"]].append(lawn)
        kinds = sorted(by_kind)
        rng.shuffle(kinds)
        queue = []
        while any(by_kind.values()):
            queue.extend(by_kind[kind].pop() for kind in kinds if by_kind[kind])
        queues.append(queue)

    rng.shuffle(queues)
    order = []
    while any(queues):
        order.extend(queue.pop(0) for queue in queues if queue)
    return order


def pick(args):
    catalog = Path(flag(args, "--catalog", CATALOG))
    n_test = int(flag(args, "--test", 4))
    n_holdout = int(flag(args, "--holdout", 3))
    rng = random.Random(int(flag(args, "--seed", 2027)))

    lawns = read_catalog(catalog)
    by_category = defaultdict(list)
    for lawn in lawns:
        by_category[lawn["category"]].append(lawn)

    chosen = {}
    for category in sorted(by_category):
        order = spread(
            sorted(by_category[category], key=lambda lawn: lawn["instance"]), rng
        )

        # small categories still get a holdout: split what there is
        test = min(n_test, max(1, len(order) - n_holdout))
        for lawn in order[:test]:
            chosen[lawn["instance"]] = "test"
        for lawn in order[test : test + n_holdout]:
            chosen[lawn["instance"]] = "holdout"

    with CATEGORIES.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["instance", "category", "k", "kind", "cells", "set"])
        for lawn in sorted(
            lawns, key=lambda lawn: (lawn["category"], lawn["instance"])
        ):
            writer.writerow(
                [
                    lawn["instance"],
                    lawn["category"],
                    lawn["k"],
                    lawn["kind"],
                    lawn["cells"],
                    chosen.get(lawn["instance"], ""),
                ]
            )

    for name, path in SETS.items():
        picked = sorted(uid for uid, s in chosen.items() if s == name)
        header = (
            f"# {name} set by category, written by tools/bench/categories.py pick\n"
        )
        path.write_text(header + "\n".join(picked) + "\n")

    print(f"{'category':16} {'lawns':>5} {'test':>5} {'holdout':>8}")
    for category in sorted(by_category):
        members = [lawn["instance"] for lawn in by_category[category]]
        counts = [sum(chosen.get(m) == s for m in members) for s in SETS]
        print(f"{category:16} {len(members):5} {counts[0]:5} {counts[1]:8}")
    print(f"\nwrote {CATEGORIES.name}, {SETS['test'].name}, {SETS['holdout'].name}")


# -- report -------------------------------------------------------------------


def objective(path):
    tours = json.loads(path.read_text())["tours"]

    def length(tour):
        x, y = tour["x"], tour["y"]
        return sum(abs(x[i] - x[i - 1]) + abs(y[i] - y[i - 1]) for i in range(len(x)))

    return max(length(t) for t in tours)


def read_categories():
    if not CATEGORIES.exists():
        sys.exit("no data/bench-categories.csv yet: run `categories.py pick` first")
    with CATEGORIES.open() as f:
        return {row["instance"]: row for row in csv.DictReader(f)}


def summarise(title, rows, key, cpu_hours):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)

    print(
        f"\n{title:16} {'lawns':>5} {'better':>6} {'worse':>5} {'tied':>4} "
        f"{'points':>8} {'median %':>8}" + ("  pts/cpu h" if cpu_hours else "")
    )
    for name in sorted(groups):
        group = groups[name]
        better = sum(r["after"] < r["before"] for r in group)
        worse = sum(r["after"] > r["before"] for r in group)
        points = sum(r["points"] for r in group)
        changes = sorted(100 * (r["after"] / r["before"] - 1) for r in group)
        median = changes[len(changes) // 2]

        line = (
            f"{name!s:16} {len(group):5} {better:6} {worse:5} {len(group) - better - worse:4} "
            f"{points:+8.4f} {median:+8.2f}"
        )
        if cpu_hours:
            # the cpu hours are spread by lawn count, as an even run spends them
            line += f"  {points / (cpu_hours * len(group) / len(rows)):9.4f}"
        print(line)


def report(args):
    after_dir = Path(args[0])
    before_dir = (
        Path(args[1])
        if len(args) > 1 and not args[1].startswith("--")
        else DATA / "rust" / "best"
    )
    which = flag(args, "--set", "all")
    cpu_hours = float(flag(args, "--cpu-hours", 0))

    categories = read_categories()
    bounds = {lawn["instance"]: lawn["bound"] for lawn in read_catalog(CATALOG)}

    rows = []
    for path in sorted(after_dir.glob("*.solution.json")):
        uid = path.name.removesuffix(".solution.json")
        info = categories.get(uid)
        before_path = before_dir / path.name
        if info is None or not before_path.exists():
            continue
        if which != "all" and info["set"] != which:
            continue

        before, after = objective(before_path), objective(path)
        bound = bounds[uid]
        rows.append(
            {
                "instance": uid,
                "category": info["category"],
                "k": int(info["k"]),
                "kind": info["kind"],
                "before": before,
                "after": after,
                "points": (bound / after) ** 2 - (bound / before) ** 2,
            }
        )

    if not rows:
        sys.exit("no lawns in common between the two folders")

    print(f"{after_dir}  against  {before_dir}  ({len(rows)} lawns, set {which})")
    summarise("category", rows, lambda r: r["category"], cpu_hours)
    summarise("k", rows, lambda r: r["k"], cpu_hours)
    summarise("cutter", rows, lambda r: r["kind"], cpu_hours)
    summarise("all", rows, lambda _: "all", cpu_hours)


def main(args):
    if not args or args[0] not in ("pick", "report"):
        sys.exit(__doc__)
    if args[0] == "pick":
        pick(args[1:])
    else:
        report(args[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
