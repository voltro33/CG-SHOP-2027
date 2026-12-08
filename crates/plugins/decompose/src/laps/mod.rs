//! Boundary laps: drive round the lawn's edge once (or a few times, ring
//! inside ring), then sweep what is left inside with straight lanes.
//!
//! Lanes that run to the lawn's edge overshoot it at every end, and on a
//! sparse lawn with a big cutter that is a third of the tour. Here the
//! lanes stop where the laps begin, and the laps run along the edge, so
//! their own overshoot is only sideways.
//!
//! 1. Blocks: the largest rectangle inside the cutter, as for spanning tree
//!    coverage; a block is needed if it holds lawn.
//! 2. The outer `laps` rings of needed blocks are traced as cycles, as in
//!    contour peeling.
//! 3. Ring stops that mow nothing the other ring stops do not are dropped,
//!    and the rings come back as their straight runs.
//! 4. What the rings leave unmowed is cut into lanes a whole cutter apart,
//!    by lane segments (rows or columns) or mixed lanes, whichever is
//!    estimated shortest. The lanes end where the unmowed lawn ends, which
//!    is at the rings, not past the lawn's edge.
//!
//! The segments are not in tour order: an orderer links them.
//!
//! Several grid phases (and both block shapes of a cutter like the plus)
//! are tried; the one with the shortest estimate wins: the segments' length
//! plus a link per segment.

use std::collections::HashSet;

use mow_core::{Axis, BitGrid, Decomposer, Point, Problem, Segment, SolveError};
use rand::rngs::SmallRng;
use rand::{Rng, SeedableRng};

use crate::contour::trace::peel;
use crate::contour::{Cell, Grid};
use crate::stc::block::Block;
use crate::stc::idle::drop_idle;
use crate::stc::straight_runs;
use crate::{LaneSegments, MixedLanes};

const STEP: &str = "laps";
const DEFAULT_LAPS: u32 = 1;
const DEFAULT_PHASES: u32 = 8;

/// Laps round the edge, then lanes inside, tried at `phases` grid phases
/// per block shape: the first at the lawn's corner, the rest at random
/// offsets from `seed`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BoundaryLaps {
    pub laps: u32,
    pub phases: u32,
    pub seed: u64,
}

impl BoundaryLaps {
    pub const fn new() -> Self {
        Self {
            laps: DEFAULT_LAPS,
            phases: DEFAULT_PHASES,
            seed: 0,
        }
    }

    /// The segments of the phase and shape with the shortest estimate.
    fn best(&self, problem: &Problem) -> Result<Option<Vec<Segment>>, SolveError> {
        let mut rng = SmallRng::seed_from_u64(self.seed);
        let mut best: Option<(u64, Vec<Segment>)> = None;

        for block in Block::shapes(problem.cutter()) {
            for phase in 0..self.phases.max(1) {
                let shift = match phase {
                    0 => (0, 0),
                    _ => (rng.gen_range(0..block.width), rng.gen_range(0..block.height)),
                };

                let grid = Grid::new(problem, block, shift);
                let segments = lapped(problem, grid, self.laps)?;
                let cost = estimate(problem, &segments);
                if best.as_ref().map_or(true, |(b, _)| cost < *b) {
                    best = Some((cost, segments));
                }
            }
        }

        Ok(best.map(|(_, segments)| segments))
    }
}

impl Default for BoundaryLaps {
    fn default() -> Self {
        Self::new()
    }
}

impl Decomposer for BoundaryLaps {
    /// `laps`, then each knob that differs from its default.
    fn label(&self) -> String {
        let mut label = STEP.to_owned();
        if self.laps != DEFAULT_LAPS {
            label += &format!("/laps={}", self.laps);
        }
        if self.phases != DEFAULT_PHASES {
            label += &format!("/phases={}", self.phases);
        }
        if self.seed != 0 {
            label += &format!("/seed={}", self.seed);
        }
        label
    }

    fn decompose(&self, problem: &Problem) -> Result<Vec<Segment>, SolveError> {
        self.best(problem)?.ok_or_else(|| SolveError::Unsupported {
            step: STEP,
            reason: "no blocks".to_owned(),
        })
    }
}

/// The ring stops of the outer `laps` rings on `grid`, as straight runs,
/// then lanes over the lawn they leave unmowed.
fn lapped(problem: &Problem, grid: Grid, laps: u32) -> Result<Vec<Segment>, SolveError> {
    let (rings, _) = peel(&grid.needed(problem), laps);

    // a block on two rings (a thin neck) stays on the first only
    let mut seen: HashSet<Cell> = HashSet::new();
    let rings: Vec<Vec<Point>> = rings
        .iter()
        .map(|ring| {
            ring.iter()
                .filter(|&&c| seen.insert(c))
                .map(|&c| grid.anchor(c))
                .collect()
        })
        .collect();

    let all: Vec<Point> = rings.iter().flatten().copied().collect();
    let kept: HashSet<Point> = drop_idle(problem, &all).into_iter().collect();

    let mut segments = Vec::new();
    let mut residual = problem.region().clone();
    for ring in &rings {
        let ring: Vec<Point> = ring.iter().copied().filter(|p| kept.contains(p)).collect();
        for &p in &ring {
            for &o in problem.cutter().offsets() {
                residual.remove(Point::new(p.x + o.x, p.y + o.y));
            }
        }
        segments.extend(straight_runs(&ring)?);
    }

    segments.extend(inside(problem, residual)?);
    Ok(segments)
}

/// Lanes over `residual`, the lawn the rings leave unmowed: the cheapest by
/// [`estimate`] of row lanes, column lanes and mixed lanes.
fn inside(problem: &Problem, residual: BitGrid) -> Result<Vec<Segment>, SolveError> {
    if residual.is_empty() {
        return Ok(Vec::new());
    }
    let rest = Problem::new(problem.uid(), residual, problem.cutter().clone(), problem.k())?;

    let options: [&dyn Decomposer; 3] = [
        &LaneSegments::new(Axis::Horizontal),
        &LaneSegments::new(Axis::Vertical),
        &MixedLanes::new(),
    ];

    let mut best: Option<(u64, Vec<Segment>)> = None;
    for option in options {
        let segments = option.decompose(&rest)?;
        let cost = estimate(&rest, &segments);
        if best.as_ref().map_or(true, |(b, _)| cost < *b) {
            best = Some((cost, segments));
        }
    }

    Ok(best.map(|(_, segments)| segments).unwrap_or_default())
}

/// The segments' length plus one link per segment, a cutter's reach long:
/// what a tour through them costs if every link is a turn to the next lane.
fn estimate(problem: &Problem, segments: &[Segment]) -> u64 {
    let c = problem.cutter().bounds();
    let link = u64::from(c.width().max(c.height()));

    segments.iter().map(|s| s.start().l1(s.end()) + link).sum()
}

#[cfg(test)]
mod tests;
