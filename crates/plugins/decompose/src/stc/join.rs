//! Separate cycles (separate lawn pieces) spliced into one closed walk.
//!
//! The largest cycle is the trunk. Each other cycle, largest first, is
//! entered from the walk point nearest to it, driven all the way round, and
//! left the way it was entered. A bucket grid finds the nearest point, so a
//! large lawn with many pieces does not cost walk length times cycle length.

use std::collections::HashMap;

use mow_core::Point;

/// One closed walk through every point of every cycle.
pub(crate) fn join(mut cycles: Vec<Vec<Point>>, spacing: i32) -> Vec<Point> {
    cycles.sort_by_key(|c| std::cmp::Reverse(c.len()));
    let mut cycles = cycles.into_iter();
    let Some(trunk) = cycles.next() else {
        return Vec::new();
    };

    let mut walk = Linked::new(trunk, spacing.max(1) * 16);
    for cycle in cycles {
        walk.splice(cycle);
    }

    walk.into_walk()
}

/// The walk as a linked list, so splicing never shifts indices.
struct Linked {
    points: Vec<Point>,
    next: Vec<usize>,
    buckets: HashMap<(i32, i32), Vec<usize>>,
    size: i32,
}

impl Linked {
    fn new(cycle: Vec<Point>, size: i32) -> Self {
        let n = cycle.len();
        let mut walk = Self {
            points: Vec::with_capacity(n),
            next: Vec::with_capacity(n),
            buckets: HashMap::new(),
            size,
        };

        for (i, p) in cycle.into_iter().enumerate() {
            walk.push(p, (i + 1) % n);
        }

        walk
    }

    fn push(&mut self, p: Point, next: usize) -> usize {
        let id = self.points.len();
        self.points.push(p);
        self.next.push(next);
        self.buckets.entry(self.bucket(p)).or_default().push(id);
        id
    }

    fn bucket(&self, p: Point) -> (i32, i32) {
        (p.x.div_euclid(self.size), p.y.div_euclid(self.size))
    }

    /// Walk point `a` to cycle point `c` closest together: `a`, then the
    /// cycle from `c` round to `c` again, then back to `a`.
    fn splice(&mut self, cycle: Vec<Point>) {
        let Some((a, c)) = cycle
            .iter()
            .enumerate()
            .filter_map(|(c, &q)| self.nearest(q).map(|(a, d)| (d, a, c)))
            .min()
            .map(|(_, a, c)| (a, c))
        else {
            return;
        };

        let after = self.next[a];
        let rotated: Vec<Point> = cycle[c..].iter().chain(&cycle[..c]).copied().collect();

        let mut prev = a;
        for p in rotated.iter().copied().chain([rotated[0], self.points[a]]) {
            let id = self.push(p, after);
            self.next[prev] = id;
            prev = id;
        }
    }

    /// The nearest walk point to `q` and its distance, searching rings of
    /// buckets outwards until no closer point can be left.
    fn nearest(&self, q: Point) -> Option<(usize, u64)> {
        let (bx, by) = self.bucket(q);
        let mut best: Option<(u64, usize)> = None;

        for r in 0..=i32::MAX / 2 {
            for (dx, dy) in ring(r) {
                let Some(ids) = self.buckets.get(&(bx + dx, by + dy)) else {
                    continue;
                };
                for &id in ids {
                    let d = self.points[id].l1(q);
                    if best.map_or(true, |(bd, bid)| (d, id) < (bd, bid)) {
                        best = Some((d, id));
                    }
                }
            }

            // points in later rings are more than r buckets away
            if let Some((d, _)) = best {
                if d <= r as u64 * self.size as u64 {
                    break;
                }
            }
        }

        best.map(|(d, id)| (id, d))
    }

    fn into_walk(self) -> Vec<Point> {
        let mut walk = Vec::with_capacity(self.points.len());
        let mut id = 0;
        loop {
            walk.push(self.points[id]);
            id = self.next[id];
            if id == 0 {
                return walk;
            }
        }
    }
}

/// The bucket offsets at Chebyshev distance exactly `r`.
fn ring(r: i32) -> Vec<(i32, i32)> {
    if r == 0 {
        return vec![(0, 0)];
    }

    let mut out = Vec::with_capacity(8 * r as usize);
    for d in -r..=r {
        out.extend([(d, -r), (d, r)]);
    }
    for d in -r + 1..r {
        out.extend([(-r, d), (r, d)]);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn square_at(x: i32, y: i32) -> Vec<Point> {
        [(0, 0), (1, 0), (1, 1), (0, 1)]
            .iter()
            .map(|&(a, b)| Point::new(x + a, y + b))
            .collect()
    }

    #[test]
    fn one_cycle_comes_back_as_it_was() {
        assert_eq!(join(vec![square_at(0, 0)], 1), square_at(0, 0));
    }

    #[test]
    fn a_far_cycle_is_entered_from_the_nearest_point() {
        let big: Vec<Point> = (0..6)
            .map(|x| Point::new(x, 0))
            .chain((0..6).rev().map(|x| Point::new(x, 1)))
            .collect();
        let walk = join(vec![square_at(100, 0), big.clone()], 1);

        // every point of both cycles, plus the way back in and out
        assert_eq!(walk.len(), big.len() + 4 + 2);
        for p in big.iter().chain(&square_at(100, 0)) {
            assert!(walk.contains(p));
        }

        // entered from (5, 0) or (5, 1), the trunk's nearest end
        let entry = walk.iter().position(|p| p.x == 100).unwrap();
        assert_eq!(walk[entry - 1].x, 5);
    }

    #[test]
    fn rings_have_eight_r_offsets() {
        assert_eq!(ring(0).len(), 1);
        assert_eq!(ring(3).len(), 24);
    }
}
