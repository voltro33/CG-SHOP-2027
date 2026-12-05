//! Rings of a set of blocks, outermost first, each contour traced in order.
//!
//! A block's depth is its distance (eight neighbours, so diagonal steps
//! count one) to the nearest block outside the set: ring `d` is every block
//! of depth `d`, what peeling `d - 1` rings off leaves on the edge. One
//! breadth first pass finds every depth, so peeling costs linear time.
//!
//! Each contour of a ring (the outer edge of a piece, or the edge of a hole)
//! is followed by Moore neighbour tracing over the blocks of depth `d` or
//! more: keep the outside on one hand and step to the next block round the
//! current one. Every ring block lands on at least one traced cycle; a block
//! no trace reaches starts its own.

use std::collections::{HashMap, HashSet, VecDeque};

use super::Cell;

/// The eight neighbours, clockwise with rows going up.
const AROUND: [Cell; 8] = [
    (1, 0),
    (1, 1),
    (0, 1),
    (-1, 1),
    (-1, 0),
    (-1, -1),
    (0, -1),
    (1, -1),
];

/// The contour cycles of every ring, outermost ring first.
pub(crate) fn rings(set: HashSet<Cell>) -> Vec<Vec<Cell>> {
    peel(&set, u32::MAX).0
}

/// The contour cycles of the outer `laps` rings, outermost first, and the
/// blocks left inside them, sorted.
pub(crate) fn peel(set: &HashSet<Cell>, laps: u32) -> (Vec<Vec<Cell>>, Vec<Cell>) {
    let Some(depths) = Depths::new(set) else {
        return (Vec::new(), Vec::new());
    };

    let mut by_depth: Vec<Vec<Cell>> = Vec::new();
    let mut inner: Vec<Cell> = Vec::new();
    for &c in set {
        let d = depths.get(c);
        if d > laps {
            inner.push(c);
            continue;
        }

        let d = d as usize;
        if by_depth.len() < d {
            by_depth.resize(d, Vec::new());
        }
        by_depth[d - 1].push(c);
    }
    inner.sort_unstable();

    let mut cycles = Vec::new();
    for (i, ring) in by_depth.iter_mut().enumerate() {
        ring.sort_unstable();
        let inside = Inside {
            depths: &depths,
            depth: i as u32 + 1,
        };
        cycles.extend(contours(&inside, ring));
    }

    (cycles, inner)
}

/// The traced contours of one ring. Tracing cuts across a staircase's
/// corners and skips the blocks that touch the outside only diagonally;
/// each of those rides along as a detour from a traced neighbour instead
/// of starting a trace of its own.
fn contours(inside: &Inside, ring: &[Cell]) -> Vec<Vec<Cell>> {
    let mut cycles: Vec<Vec<Cell>> = Vec::new();
    let mut traced: HashSet<Cell> = HashSet::with_capacity(ring.len());
    let mut detours: HashMap<Cell, Vec<Cell>> = HashMap::new();

    loop {
        // trace from every block with an outside edge that no trace reached
        for &start in ring {
            if traced.contains(&start) {
                continue;
            }
            let Some(back) = inside.outside_index(start).filter(|&b| b % 2 == 0) else {
                continue;
            };

            let cycle = trace(inside, start, back);
            traced.extend(cycle.iter().copied());
            cycles.push(cycle);
        }

        // the skipped blocks ride along from a traced neighbour
        let mut lone = None;
        for &c in ring {
            if traced.contains(&c) {
                continue;
            }
            match (0..8).map(|i| step(c, i)).find(|q| traced.contains(q)) {
                Some(q) => detours.entry(q).or_default().push(c),
                None => lone = lone.or(Some(c)),
            }
        }
        for list in detours.values() {
            traced.extend(list.iter().copied());
        }

        // a block with no traced neighbour at all starts a trace of its own
        match lone.filter(|c| !traced.contains(c)) {
            Some(c) => {
                let back = inside
                    .outside_index(c)
                    .expect("a ring block has an outside neighbour");
                let cycle = trace(inside, c, back);
                traced.extend(cycle.iter().copied());
                cycles.push(cycle);
            }
            None => break,
        }
    }

    cycles
        .into_iter()
        .map(|cycle| {
            // a detour can carry detours of its own
            let mut out = Vec::with_capacity(cycle.len());
            for c in cycle {
                let mut stack = vec![c];
                while let Some(d) = stack.pop() {
                    out.push(d);
                    stack.extend(detours.remove(&d).unwrap_or_default().into_iter().rev());
                }
            }
            out
        })
        .collect()
}

/// Every block's depth on a dense grid with a border of outside blocks.
struct Depths {
    row0: i32,
    col0: i32,
    cols: i32,
    rows: i32,
    depth: Vec<u32>,
}

impl Depths {
    fn new(set: &HashSet<Cell>) -> Option<Self> {
        let row0 = set.iter().map(|c| c.0).min()? - 1;
        let col0 = set.iter().map(|c| c.1).min()? - 1;
        let rows = set.iter().map(|c| c.0).max()? - row0 + 2;
        let cols = set.iter().map(|c| c.1).max()? - col0 + 2;

        let mut grid = Self {
            row0,
            col0,
            cols,
            rows,
            depth: vec![0; (rows * cols) as usize],
        };

        // u32::MAX marks a set block whose depth is not known yet
        for &c in set {
            let i = grid.index(c);
            grid.depth[i] = u32::MAX;
        }

        let mut queue: VecDeque<Cell> = set
            .iter()
            .copied()
            .filter(|&c| (0..8).any(|i| grid.get(step(c, i)) == 0))
            .collect();
        for &c in &queue {
            let i = grid.index(c);
            grid.depth[i] = 1;
        }

        while let Some(c) = queue.pop_front() {
            let d = grid.get(c);
            for i in 0..8 {
                let q = step(c, i);
                if grid.get(q) == u32::MAX {
                    let j = grid.index(q);
                    grid.depth[j] = d + 1;
                    queue.push_back(q);
                }
            }
        }

        Some(grid)
    }

    fn index(&self, (r, c): Cell) -> usize {
        ((r - self.row0) * self.cols + (c - self.col0)) as usize
    }

    /// 0 outside the set (and off the grid).
    fn get(&self, (r, c): Cell) -> u32 {
        let (r, c) = (r - self.row0, c - self.col0);
        match (0..self.rows).contains(&r) && (0..self.cols).contains(&c) {
            true => self.depth[(r * self.cols + c) as usize],
            false => 0,
        }
    }
}

/// The blocks of depth `depth` or more: what is left after peeling.
struct Inside<'a> {
    depths: &'a Depths,
    depth: u32,
}

impl Inside<'_> {
    fn contains(&self, c: Cell) -> bool {
        self.depths.get(c) >= self.depth
    }

    /// The first neighbour of `c` outside, as an index into [`AROUND`],
    /// edge neighbours before corner ones so the trace starts on a clear edge.
    fn outside_index(&self, c: Cell) -> Option<usize> {
        [0, 2, 4, 6, 1, 3, 5, 7]
            .into_iter()
            .find(|&i| !self.contains(step(c, i)))
    }
}

fn step((r, c): Cell, i: usize) -> Cell {
    (r + AROUND[i].0, c + AROUND[i].1)
}

/// The index of `to` among the neighbours of `from`.
fn index_of(from: Cell, to: Cell) -> usize {
    let d = (to.0 - from.0, to.1 - from.1);
    AROUND.iter().position(|&a| a == d).expect("neighbours")
}

/// Moore neighbour tracing from `start`, whose neighbour `back` is outside:
/// the blocks in order until the trace comes back to `start` the way it
/// began (Jacob's stopping rule). A start whose only outside neighbours are
/// corners can enter a loop that never comes back to it, so the trace also
/// stops at the first move it has made before.
fn trace(inside: &Inside, start: Cell, back: usize) -> Vec<Cell> {
    let mut cycle = vec![start];
    let Some(first) = next(inside, start, step(start, back)) else {
        return cycle; // a lone block
    };

    let mut moves: HashSet<(Cell, Cell)> = HashSet::new();
    let mut state = first;
    while moves.insert(state) {
        let (to, behind) = state;
        if to == start && next(inside, start, behind) == Some(first) {
            break;
        }

        cycle.push(to);
        state = next(inside, to, behind).expect("a block reached from the set has a neighbour in it");
    }

    cycle
}

/// Round `cur` clockwise from its outside neighbour `back`: the first block
/// inside, and the outside block checked just before it.
fn next(inside: &Inside, cur: Cell, back: Cell) -> Option<(Cell, Cell)> {
    let from = index_of(cur, back);

    (1..=8).map(|k| (from + k) % 8).find_map(|i| {
        let q = step(cur, i);
        inside.contains(q).then(|| (q, step(cur, (i + 7) % 8)))
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rect(rows: i32, cols: i32) -> HashSet<Cell> {
        (0..rows).flat_map(|r| (0..cols).map(move |c| (r, c))).collect()
    }

    fn covers(cycles: &[Vec<Cell>], set: &HashSet<Cell>) -> bool {
        let seen: HashSet<Cell> = cycles.iter().flatten().copied().collect();
        set.iter().all(|c| seen.contains(c))
    }

    #[test]
    fn a_rectangle_peels_into_nested_rings() {
        let set = rect(6, 8);
        let cycles = rings(set.clone());

        assert!(covers(&cycles, &set));
        // rings of 6 x 8, 4 x 6 and 2 x 4: perimeters 24, 16 and 8
        let lengths: Vec<usize> = cycles.iter().map(Vec::len).collect();
        assert_eq!(lengths, vec![24, 16, 8]);
    }

    #[test]
    fn peeling_some_laps_leaves_the_inside() {
        let set = rect(6, 8);

        let (cycles, inner) = peel(&set, 1);
        assert_eq!(cycles.iter().map(Vec::len).collect::<Vec<_>>(), vec![24]);
        assert_eq!(inner.len(), 4 * 6);
        assert_eq!(inner[0], (1, 1));

        let (none, all) = peel(&set, 0);
        assert!(none.is_empty());
        assert_eq!(all.len(), set.len());
    }

    #[test]
    fn the_outer_ring_steps_between_neighbours() {
        let cycles = rings(rect(5, 5));
        let outer = &cycles[0];

        for (a, b) in outer.iter().zip(outer.iter().cycle().skip(1)) {
            assert!((a.0 - b.0).abs() <= 1 && (a.1 - b.1).abs() <= 1, "{a:?} -> {b:?}");
        }
    }

    #[test]
    fn a_hole_gets_its_own_contour() {
        let mut set = rect(7, 7);
        set.remove(&(3, 3));
        let cycles = rings(set.clone());

        assert!(covers(&cycles, &set));
        // outer edge, then the ring round the hole (which is also the second ring)
        assert!(cycles.len() >= 2);
    }

    #[test]
    fn thin_and_lone_blocks_are_covered() {
        let set: HashSet<Cell> = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (5, 5)]
            .into_iter()
            .collect();
        let cycles = rings(set.clone());

        assert!(covers(&cycles, &set));
        assert!(cycles.iter().any(|c| c == &vec![(5, 5)]));
    }

    #[test]
    fn a_round_lawn_with_holes_is_covered_without_retracing() {
        // a disk with a round hole and a slit: staircase edges everywhere
        let mut set: HashSet<Cell> = HashSet::new();
        for r in -20..=20i32 {
            for c in -20..=20i32 {
                let hole = (r - 5).pow(2) + c * c <= 9;
                let slit = r == -10 && c > 0;
                if r * r + c * c <= 400 && !hole && !slit {
                    set.insert((r, c));
                }
            }
        }

        let cycles = rings(set.clone());

        assert!(covers(&cycles, &set));
        let points: usize = cycles.iter().map(Vec::len).sum();
        assert!(
            points < set.len() * 5 / 4,
            "{points} points for {} blocks",
            set.len()
        );
    }
}
