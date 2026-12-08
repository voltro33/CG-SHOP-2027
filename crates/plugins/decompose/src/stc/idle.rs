//! Stops that mow nothing on their own are dropped; the walk then cuts
//! straight from the stop before to the stop after.

use mow_core::{Bounds, Point, Problem};

/// The stops of `walk` that still mow some region cell no other kept stop
/// mows, in walk order. One sweep, in walk order, so the kept stops sweep
/// every cell the whole walk swept.
pub(crate) fn drop_idle(problem: &Problem, walk: &[Point]) -> Vec<Point> {
    let Some(mut counts) = Counts::new(problem, walk) else {
        return walk.to_vec();
    };

    for &p in walk {
        counts.add(p, 1);
    }

    let mut kept = Vec::with_capacity(walk.len());
    for &p in walk {
        if counts.mows_alone(p) {
            kept.push(p);
        } else {
            counts.add(p, -1);
        }
    }

    kept
}

/// How many stops sweep each cell of a box around the walk, and which of
/// those cells are region cells.
struct Counts<'a> {
    offsets: &'a [Point],
    frame: Bounds,
    width: usize,
    count: Vec<u32>,
    region: Vec<bool>,
}

impl<'a> Counts<'a> {
    fn new(problem: &'a Problem, walk: &[Point]) -> Option<Self> {
        let c = problem.cutter().bounds();
        let frame = Bounds {
            x_min: walk.iter().map(|p| p.x).min()? + c.x_min,
            y_min: walk.iter().map(|p| p.y).min()? + c.y_min,
            x_max: walk.iter().map(|p| p.x).max()? + c.x_max,
            y_max: walk.iter().map(|p| p.y).max()? + c.y_max,
        };
        let width = frame.width() as usize;
        let cells = width * frame.height() as usize;

        let mut region = vec![false; cells];
        for cell in problem.region().cells().filter(|&q| frame.contains(q)) {
            region[Self::index_in(frame, width, cell)] = true;
        }

        Some(Self {
            offsets: problem.cutter().offsets(),
            frame,
            width,
            count: vec![0; cells],
            region,
        })
    }

    fn index_in(frame: Bounds, width: usize, q: Point) -> usize {
        (q.y - frame.y_min) as usize * width + (q.x - frame.x_min) as usize
    }

    fn cells(&self, p: Point) -> impl Iterator<Item = usize> + '_ {
        self.offsets
            .iter()
            .map(move |o| Self::index_in(self.frame, self.width, p.shifted(o.x, o.y)))
    }

    fn add(&mut self, p: Point, by: i32) {
        let offsets = self.offsets;
        for o in offsets {
            let i = Self::index_in(self.frame, self.width, p.shifted(o.x, o.y));
            self.count[i] = self.count[i].wrapping_add_signed(by);
        }
    }

    fn mows_alone(&self, p: Point) -> bool {
        self.cells(p).any(|i| self.region[i] && self.count[i] == 1)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testing::{problem, rectangle, square};

    #[test]
    fn a_stop_inside_its_neighbours_sweep_is_dropped() {
        // a 9 x 3 strip, a 3 x 3 cutter: stops at x = 1, 4, 7 mow it all
        let p = problem(&rectangle(9, 3), &square(3));
        let walk: Vec<Point> = (1..=7).map(|x| Point::new(x, 1)).collect();

        let kept = drop_idle(&p, &walk);

        assert!(kept.contains(&Point::new(1, 1)));
        assert!(kept.contains(&Point::new(7, 1)));
        assert!(kept.len() < walk.len());

        // the kept stops still sweep every cell
        for y in 0..3 {
            for x in 0..9 {
                assert!(
                    kept.iter().any(|s| (s.x - x).abs() <= 1 && (s.y - y).abs() <= 1),
                    "({x}, {y})"
                );
            }
        }
    }

    #[test]
    fn stops_off_the_lawn_are_dropped() {
        let p = problem(&rectangle(3, 3), &square(3));
        let walk = vec![Point::new(1, 1), Point::new(20, 20)];

        assert_eq!(drop_idle(&p, &walk), vec![Point::new(1, 1)]);
    }
}
