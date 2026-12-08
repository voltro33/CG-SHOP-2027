# CG:SHOP 2027 solver

A Rust solver for the CG:SHOP 2027 challenge (cover a grid region with k
cutters, shortest longest tour), driven from one terminal menu: `mow`.

---

## Start

You need Rust (1.80+) and Python 3 (for the official verifier and CP-SAT).

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[cpsat]"    # Linux/macOS: .venv/bin/pip
cargo build --release
target/release/mow                         # opens the menu
```

The challenge instances go in `data/instances/` and the solutions live in
`data/rust/`. Both folders are git-ignored.

---

## The menu

Move with ↑↓ and open with Enter. Esc or `q` goes back, and Ctrl+C quits. Each
screen lists its own keys at the bottom.

| Menu            | What it does                                                                                                                                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Dashboard**   | The score, split by k and by cutter family, and the gaps to the lower bounds.                                                                                                                                                  |
| **Instances**   | All 250 instances, each with its best tour drawn in the terminal, its candidates and its job history. Sort with `s`, filter with `k` and `f`, search with `/`. Enter opens one, and from there you can open it in the browser. |
| **Runs**        | Start a pass of `lns`, `turns` or `polish` from a form, then watch it or stop it. A run keeps going after the menu closes.                                                                                                     |
| **Experiments** | A/B test two builds on copies of the same bests, read the report and merge the winner.                                                                                                                                         |
| **Bests**       | Merge the shorter tours from another `best/` folder into `data/rust/best`. Each merge is backed up and can be undone.                                                                                                          |
| **Compare**     | Check two solution folders (or two files), then compare them side by side in the browser.                                                                                                                                      |
| **Submission**  | Pack the bests into a verified zip. It never uploads anything.                                                                                                                                                                 |
| **Story**       | The project, chapter by chapter, as an animated page in the browser.                                                                                                                                                           |

---

## Without the menu

Every menu action is also a command. Run `mow help` to see them all with their
flags. The ones you'll use most:

```bash
mow solve <instance.json> <config> --verify   # one instance, one construction
mow lns --all --seconds 60                    # improve every best
mow compare <folder-a> <folder-b>             # in the browser
```

---

## More

- [`docs/how-it-works.md`](docs/how-it-works.md): the solver step by step, crate
  by crate
- [`docs/python-vs-rust.md`](docs/python-vs-rust.md): the earlier Python solver
  against the Rust one
- `src/cgshop2027_pyutils/`: the official Python utilities (reading, verifying
  and plotting solutions). `example_zip.ipynb` walks through a submission from
  start to finish.
- Tests: `cargo test --workspace --release` and `pytest`

MIT, see `LICENSE`.
