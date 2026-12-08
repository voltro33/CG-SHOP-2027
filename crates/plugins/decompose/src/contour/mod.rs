//! Contour peeling: drive round the lawn's edge, then round the edge of
//! what is left, ring inside ring, until nothing is left.
//!
//! 1. Blocks: the largest rectangle inside the cutter, as for spanning tree
//!    coverage. A block is needed if it holds lawn.
//! 2. Peel: the needed blocks with a block outside the set among their eight
//!    neighbours are the outer ring; each of its contours is traced as a
//!    cycle ([`trace`]). The ring is removed and the next one peeled.
//! 3. The rings are spliced into one closed walk, stops that mow nothing on
//!    their own are dropped, and the straight runs come back as segments in
//!    walk order (keep them in order with the `Fixed` orderer).
//!
//! Several grid phases (and both block shapes of a cutter like the plus)
//! are tried; the shortest closed walk wins.

pub(crate) mod trace;

use std::collections::HashSet;

use mow_core::{Decomposer, Point, Problem, Segment, SolveError};
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};

use crate::stc::block::Block;
use crate::stc::idle::drop_idle;
use crate::stc::join::join;
use crate::stc::{closed_length, straight_runs};

use trace::rings;

const STEP: &str = "contour";
const DEFAULT_PHASES: u32 = 8;

/// A block as `(row, col)`.
pub(crate) type Cell = (i32, i32);

/// Contour peeling, tried at `phases` grid phases per block shape: the first
/// at the lawn's corner, the rest at random offsets from `seed`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ContourPeel {
    pub phases: u32,
    pub seed: u64,
}

impl ContourPeel {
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
                    _ => (rng.gen_range(0..block.width), rng.gen_range(0..block.height)),
                };

                let walk = drop_idle(problem, &peeled(problem, block, shift));
                let length = closed_length(&walk);
                if best.as_ref().map_or(true, |(b, _)| length < *b) {
                    best = Some((length, walk));
                }
            }
        }

        best.map(|(_, walk)| walk).unwrap_or_default()
    }
}

impl Default for ContourPeel {
    fn default() -> Self {
        Self::new()
    }
}

impl Decomposer for ContourPeel {
    /// `contour`, then each knob that differs from its default.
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

/// The anchors of every needed block, ring by ring, spliced into one walk.
fn peeled(problem: &Problem, block: Block, shift: (i32, i32)) -> Vec<Point> {
    let grid = Grid::new(problem, block, shift);

    let cycles: Vec<Vec<Point>> = rings(grid.needed(problem))
        .into_iter()
        .map(|cycle| cycle.into_iter().map(|c| grid.anchor(c)).collect())
        .collect();

    join(cycles, block.width.max(block.height))
}

/// Blocks laid on the lawn from its lower left corner, moved back by a
/// phase shift.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Grid {
    pub block: Block,
    x0: i32,
    y0: i32,
}

impl Grid {
    pub fn new(problem: &Problem, block: Block, (px, py): (i32, i32)) -> Self {
        let r = problem.region_bounds();
        Self {
            block,
            x0: r.x_min - px,
            y0: r.y_min - py,
        }
    }

    /// Every block that holds lawn, as `(row, col)`.
    pub fn needed(&self, problem: &Problem) -> HashSet<Cell> {
        let (bw, bh) = (self.block.width, self.block.height);
        let (x0, y0) = (self.x0, self.y0);

        problem
            .region()
            .runs()
            .flat_map(|run| {
                let row = (run.y - y0).div_euclid(bh);
                let first = (run.x_min - x0).div_euclid(bw);
                let last = (run.x_max - x0).div_euclid(bw);
                (first..=last).map(move |col| (row, col))
            })
            .collect()
    }

    /// The cutter position that puts its block rectangle on block
    /// `(row, col)`, which starts at `(x0 + width col, y0 + height row)`.
    pub fn anchor(&self, (row, col): Cell) -> Point {
        let b = self.block;
        Point::new(
            self.x0 + b.width * col - b.corner.x,
            self.y0 + b.height * row - b.corner.y,
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testing::{problem, rectangle, square, sweeps_every_cell, x_cutter};

    #[test]
    fn the_segments_sweep_the_whole_lawn() {
        for (cutter, lawn) in [
            (square(3), rectangle(20, 11)),
            (square(5), rectangle(7, 31)),
            (x_cutter(), rectangle(9, 9)),
        ] {
            let p = problem(&lawn, &cutter);
            let segments = ContourPeel::new().decompose(&p).unwrap();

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

        let segments = ContourPeel { phases: 3, seed: 7 }.decompose(&p).unwrap();

        assert!(sweeps_every_cell(&p, &segments));
    }

    #[test]
    fn a_square_lawn_is_rings_not_much_longer_than_lanes() {
        // 30 x 30 with a 3 x 3 cutter: lanes drive about 300 steps
        let p = problem(&rectangle(30, 30), &square(3));

        let length = closed_length(&ContourPeel::new().walk(&p));

        assert!(length <= 400, "{length}");
    }

    #[test]
    fn the_label_names_changed_knobs() {
        assert_eq!(ContourPeel::new().label(), "contour");
        assert_eq!(
            ContourPeel { phases: 2, seed: 5 }.label(),
            "contour/phases=2/seed=5"
        );
    }
}
