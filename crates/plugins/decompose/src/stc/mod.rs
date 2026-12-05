//! Spanning tree coverage: one closed walk around a spanning tree of the
//! lawn, the Rust port of the scratchpad `stc_tour.py`.
//!
//! 1. Blocks: the largest rectangle inside the cutter ([`block`]). A cutter
//!    standing on a block's anchor mows the whole block.
//! 2. Mega cells of 2 x 2 blocks; a mega cell is needed if it holds lawn.
//! 3. A random spanning tree of the needed mega cells, and the cycle around
//!    it through every block ([`tree`]). Separate pieces are spliced into
//!    one walk ([`join`]).
//! 4. Stops that mow nothing on their own are dropped ([`idle`]).
//!
//! Several grid phases (and both block shapes of a cutter like the plus)
//! are tried; the shortest closed walk wins. Its straight runs come back as
//! segments in walk order, so the order must keep them in that order (the
//! `Fixed` orderer of `mow-order`).

pub(crate) mod block;
pub(crate) mod idle;
pub(crate) mod join;
mod tree;

use mow_core::{Axis, Decomposer, Point, Problem, Segment, SolveError};
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};

use block::Block;
use idle::drop_idle;
use join::join;
use tree::{circumnavigate, spanning_tree, Cell};

const STEP: &str = "stc";
const DEFAULT_PHASES: u32 = 8;

/// Spanning tree coverage, tried at `phases` grid phases per block shape:
/// the first at the lawn's corner, the rest at random offsets from `seed`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SpanningTree {
    pub phases: u32,
    pub seed: u64,
}

impl SpanningTree {
    pub const fn new() -> Self {
        Self {
            phases: DEFAULT_PHASES,
            seed: 0,
        }
    }

    /// The shortest closed walk over every phase and shape.
    pub fn walk(&self, problem: &Problem) -> Vec<Point> {
        let mut rng = SmallRng::seed_from_u64(self.seed);
        let mut best: Option<(u64, Vec<Point>)> = None;

        for block in Block::shapes(problem.cutter()) {
            for phase in 0..self.phases.max(1) {
                let shift = match phase {
                    0 => (0, 0),
                    _ => (
                        rng.gen_range(0..2 * block.width),
                        rng.gen_range(0..2 * block.height),
                    ),
                };

                let walk = drop_idle(problem, &around_tree(problem, block, shift, &mut rng));
                let length = closed_length(&walk);
                if best.as_ref().map_or(true, |(b, _)| length < *b) {
                    best = Some((length, walk));
                }
            }
        }

        best.map(|(_, walk)| walk).unwrap_or_default()
    }
}

impl Default for SpanningTree {
    fn default() -> Self {
        Self::new()
    }
}

impl Decomposer for SpanningTree {
    /// `stc`, then each knob that differs from its default.
    fn label(&self) -> String {
        let mut label = STEP.to_owned();
        if self.phases != DEFAULT_PHASES {
            label += &format!("/phases={}", self.phases);
        }
        if self.seed != 0 {
            label += &format!("/seed={}", self.seed);
        }
        label
    }

    fn decompose(&self, problem: &Problem) -> Result<Vec<Segment>, SolveError> {
        let walk = self.walk(problem);
        if walk.is_empty() {
            return Err(SolveError::Unsupported {
                step: STEP,
                reason: "no block walk".to_owned(),
            });
        }

        straight_runs(&walk)
    }
}

/// The anchors of every block of the needed mega cells, in the order the
/// cycle around a random spanning tree visits them.
fn around_tree(problem: &Problem, block: Block, (px, py): (i32, i32), rng: &mut SmallRng) -> Vec<Point> {
    let (bw, bh) = (block.width, block.height);
    let r = problem.region_bounds();
    let (x0, y0) = (r.x_min - px, r.y_min - py);

    let mut needed: Vec<Cell> = problem
        .region()
        .runs()
        .flat_map(|run| {
            let row = (run.y - y0).div_euclid(2 * bh);
            let first = (run.x_min - x0).div_euclid(2 * bw);
            let last = (run.x_max - x0).div_euclid(2 * bw);
            (first..=last).map(move |col| (row, col))
        })
        .collect();
    needed.sort_unstable();
    needed.dedup();

    // a block (row, col) starts at (x0 + bw col, y0 + bh row); its anchor
    // puts the cutter's block rectangle on it
    let anchor =
        |(row, col): Cell| Point::new(x0 + bw * col - block.corner.x, y0 + bh * row - block.corner.y);

    let cycles: Vec<Vec<Point>> = circumnavigate(&needed, &spanning_tree(&needed, rng))
        .into_iter()
        .map(|cycle| cycle.into_iter().map(anchor).collect())
        .collect();

    join(cycles, 2 * bw.max(bh))
}

pub(crate) fn closed_length(walk: &[Point]) -> u64 {
    walk.iter()
        .zip(walk.iter().cycle().skip(1))
        .map(|(a, b)| a.l1(*b))
        .sum()
}

/// The walk as segments: each maximal run of points going one way along
/// one row or column, in walk order. A lone point is a segment of length 0.
pub(crate) fn straight_runs(walk: &[Point]) -> Result<Vec<Segment>, SolveError> {
    let mut walk: Vec<Point> = walk.to_vec();
    walk.dedup();

    let mut segments = Vec::new();
    let mut start = 0;
    while start < walk.len() {
        let mut end = start;
        let step = walk.get(start + 1).and_then(|&b| direction(walk[start], b));
        if step.is_some() {
            while end + 1 < walk.len() && direction(walk[end], walk[end + 1]) == step {
                end += 1;
            }
        }

        segments.push(segment(walk[start], walk[end])?);
        start = end + 1;
    }

    Ok(segments)
}

/// The unit direction from `a` to `b` if they share a row or a column.
fn direction(a: Point, b: Point) -> Option<(i32, i32)> {
    match (a.x == b.x, a.y == b.y) {
        (true, false) => Some((0, (b.y - a.y).signum())),
        (false, true) => Some(((b.x - a.x).signum(), 0)),
        _ => None,
    }
}

pub(crate) fn segment(a: Point, b: Point) -> Result<Segment, SolveError> {
    let segment = match a.y == b.y {
        true => Segment::new(Axis::Horizontal, a.y, a.x.min(b.x), a.x.max(b.x)),
        false => Segment::new(Axis::Vertical, a.x, a.y.min(b.y), a.y.max(b.y)),
    };
    Ok(segment?)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testing::{problem, rectangle, square, sweeps_every_cell, x_cutter};

    #[test]
    fn runs_split_at_turns_and_reversals() {
        let walk: Vec<Point> = [(0, 0), (2, 0), (4, 0), (4, 3), (1, 3), (6, 3), (6, 9)]
            .iter()
            .map(|&p| p.into())
            .collect();

        let runs: Vec<(Point, Point)> = straight_runs(&walk)
            .unwrap()
            .iter()
            .map(|s| (s.start(), s.end()))
            .collect();

        assert_eq!(
            runs,
            vec![
                (Point::new(0, 0), Point::new(4, 0)),
                (Point::new(1, 3), Point::new(4, 3)),
                (Point::new(6, 3), Point::new(6, 9)),
            ]
        );
    }

    #[test]
    fn the_segments_sweep_the_whole_lawn() {
        for (cutter, lawn) in [
            (square(3), rectangle(20, 11)),
            (square(5), rectangle(7, 31)),
            (x_cutter(), rectangle(9, 9)),
        ] {
            let p = problem(&lawn, &cutter);
            let segments = SpanningTree::new().decompose(&p).unwrap();

            assert!(sweeps_every_cell(&p, &segments));
        }
    }

    #[test]
    fn an_l_shaped_lawn_with_a_hole_is_swept() {
        let mut lawn = rectangle(24, 6);
        lawn.extend((6..30).map(|y| (y, 0, 5)));
        lawn.retain(|&(y, _, _)| y != 3);
        lawn.extend([(3, 0, 8), (3, 16, 23)]);
        let p = problem(&lawn, &square(3));

        let segments = SpanningTree { phases: 3, seed: 7 }.decompose(&p).unwrap();

        assert!(sweeps_every_cell(&p, &segments));
    }

    #[test]
    fn the_label_names_changed_knobs() {
        assert_eq!(SpanningTree::new().label(), "stc");
        assert_eq!(SpanningTree { phases: 2, seed: 5 }.label(), "stc/phases=2/seed=5");
    }
}
