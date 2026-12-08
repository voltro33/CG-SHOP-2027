//! The segments in list order, each driven whichever way makes the links
//! shortest: for a decomposer whose list order is already the tour, such as
//! spanning tree coverage.

use mow_core::{Budget, Closure, Order, Orderer, Segment, SolveError, Visit};

/// Keeps the list order and picks every direction by a dynamic program over
/// the two ways of driving each segment. Exact for that order, in linear time.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct Fixed;

impl Orderer for Fixed {
    fn label(&self) -> String {
        "fixed".to_owned()
    }

    fn order(&self, segments: &[Segment], closure: Closure, _budget: Budget) -> Result<Order, SolveError> {
        Ok(fixed(segments, closure))
    }
}

/// The shortest directions for `segments` in list order.
pub fn fixed(segments: &[Segment], closure: Closure) -> Order {
    if segments.is_empty() {
        return Order::identity(0);
    }

    let firsts: &[bool] = match closure {
        Closure::Closed => &[false, true],
        Closure::Open => &[false],
    };

    let best = firsts
        .iter()
        .map(|&first| directions(segments, closure, first))
        .min_by_key(|(cost, _)| *cost)
        .map(|(_, reversed)| reversed)
        .expect("at least one start");

    let visits = best
        .into_iter()
        .enumerate()
        .map(|(i, reversed)| Visit {
            segment: i as u32,
            reversed,
        })
        .collect();

    Order::new(visits, segments.len()).expect("every segment once, in order")
}

/// The cheapest directions with the first segment fixed one way (or free,
/// for an open order), and their link length.
fn directions(segments: &[Segment], closure: Closure, first: bool) -> (u64, Vec<bool>) {
    let n = segments.len();
    let open = closure == Closure::Open;
    let exit = |i: usize, r: bool| segments[i].ends(r).1;
    let entry = |i: usize, r: bool| segments[i].ends(r).0;

    // cost[r]: the cheapest links up to segment i driven reversed = r
    let mut cost = [0u64, 0u64];
    if !open {
        cost[usize::from(!first)] = u64::MAX;
    }
    let mut from: Vec<[bool; 2]> = vec![[false; 2]; n];

    for (i, back) in from.iter_mut().enumerate().skip(1) {
        let mut next = [u64::MAX; 2];
        for r in [false, true] {
            for p in [false, true] {
                if cost[usize::from(p)] == u64::MAX {
                    continue;
                }
                let c = cost[usize::from(p)] + exit(i - 1, p).l1(entry(i, r));
                if c < next[usize::from(r)] {
                    next[usize::from(r)] = c;
                    back[usize::from(r)] = p;
                }
            }
        }
        cost = next;
    }

    let close = |r: bool| match open {
        true => 0,
        false => exit(n - 1, r).l1(entry(0, first)),
    };
    let last = [false, true]
        .into_iter()
        .filter(|&r| cost[usize::from(r)] != u64::MAX)
        .min_by_key(|&r| cost[usize::from(r)] + close(r))
        .expect("a reachable last segment");
    let total = cost[usize::from(last)] + close(last);

    let mut reversed = vec![false; n];
    reversed[n - 1] = last;
    for i in (1..n).rev() {
        reversed[i - 1] = from[i][usize::from(reversed[i])];
    }

    (total, reversed)
}

#[cfg(test)]
mod tests {
    use std::time::Duration;

    use mow_core::Point;

    use super::*;

    fn h(y: i32, a: i32, b: i32) -> Segment {
        Segment::horizontal(y, a, b).unwrap()
    }

    #[test]
    fn lanes_in_order_come_out_as_a_snake() {
        let segments: Vec<Segment> = (0..4).map(|y| h(y, 0, 5)).collect();
        let budget = Budget::new(Duration::ZERO, 0);

        let order = Fixed.order(&segments, Closure::Open, budget).unwrap();
        let points = order.waypoints(&segments);

        // each lane starts where the last one ended
        for pair in points.chunks(2).collect::<Vec<_>>().windows(2) {
            assert_eq!(pair[0][1].x, pair[1][0].x);
        }
    }

    #[test]
    fn a_closed_ring_keeps_its_order_and_closes_short() {
        // the four sides of a square, listed round it
        let segments = vec![
            h(0, 0, 4),
            Segment::vertical(4, 1, 3).unwrap(),
            h(4, 0, 4),
            Segment::vertical(0, 1, 3).unwrap(),
        ];

        let order = fixed(&segments, Closure::Closed);
        let points = order.waypoints(&segments);
        let length: u64 = points
            .iter()
            .zip(points.iter().cycle().skip(1))
            .map(|(a, b)| a.l1(*b))
            .sum();

        assert_eq!(length, 16);
        assert_eq!(
            order.visits().iter().map(|v| v.segment).collect::<Vec<_>>(),
            vec![0, 1, 2, 3]
        );
        assert!(points.contains(&Point::new(4, 4)));
    }

    #[test]
    fn no_segments_is_an_empty_order() {
        assert!(fixed(&[], Closure::Closed).is_empty());
    }
}
