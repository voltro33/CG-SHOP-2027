//! Crossover by window: a second solution of the same instance (the donor)
//! lends its pieces inside the ruined window, so the hole is swept the way
//! the donor swept it rather than by fresh lanes.
//!
//! This is the crossover of a hybrid genetic search (Vidal et al. 2012) cut
//! down to one window: the child keeps the parent outside the window and
//! takes the donor inside it, and the usual reconnect, repair and corner
//! cuts make it one closed tour again. Each straight run of a donor piece
//! becomes one stop; runs that met in the donor share an end, so cheapest
//! insertion puts them back next to each other.

use mow_core::Point;
use mow_polish::{cut_pieces, Window};

use crate::cycle::Stop;

/// The stops of every donor piece inside `window`, one per straight run.
/// Empty if no donor tour passes through the window.
pub fn donor_stops(donor: &[Vec<Point>], window: Window) -> Vec<Stop> {
    let mut stops = Vec::new();

    for tour in donor {
        let n = tour.len();
        let Some(pieces) = cut_pieces(tour, window) else {
            continue;
        };

        for piece in pieces {
            let run: Vec<Point> = (0..=piece.steps(n))
                .map(|t| tour[(piece.first + t) % n])
                .collect();
            stops.extend(straight_runs(&run));
        }
    }

    stops
}

/// A path of unit steps as its straight runs, corner to corner. A single
/// point is one stop standing still.
fn straight_runs(path: &[Point]) -> Vec<Stop> {
    let corners = corners(path);
    if corners.len() == 1 {
        return vec![Stop {
            entry: corners[0],
            exit: corners[0],
        }];
    }

    corners
        .windows(2)
        .map(|w| Stop {
            entry: w[0],
            exit: w[1],
        })
        .collect()
}

/// The first point, every point where the direction turns, and the last.
fn corners(path: &[Point]) -> Vec<Point> {
    let mut out = vec![path[0]];

    for i in 1..path.len().saturating_sub(1) {
        let (a, b, c) = (path[i - 1], path[i], path[i + 1]);
        let straight = (a.x == b.x && b.x == c.x) || (a.y == b.y && b.y == c.y);
        if !straight {
            out.push(b);
        }
    }

    if path.len() > 1 {
        out.push(path[path.len() - 1]);
    }

    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn pts(raw: &[(i32, i32)]) -> Vec<Point> {
        raw.iter().map(|&p| p.into()).collect()
    }

    #[test]
    fn a_path_splits_at_its_turns() {
        let path = pts(&[(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2)]);
        let stops = straight_runs(&path);

        let ends: Vec<(Point, Point)> = stops.iter().map(|s| (s.entry, s.exit)).collect();
        assert_eq!(
            ends,
            vec![
                ((0, 0).into(), (2, 0).into()),
                ((2, 0).into(), (2, 2).into()),
                ((2, 2).into(), (1, 2).into()),
            ]
        );
    }

    #[test]
    fn one_point_is_one_standing_stop() {
        let stops = straight_runs(&pts(&[(4, 4)]));
        assert_eq!(stops.len(), 1);
        assert_eq!(stops[0].entry, stops[0].exit);
    }

    #[test]
    fn only_the_pieces_inside_the_window_are_lent() {
        // a 10 x 4 ring of unit steps
        let mut ring: Vec<Point> = (0..10).map(|x| Point::new(x, 0)).collect();
        ring.extend((1..4).map(|y| Point::new(9, y)));
        ring.extend((0..9).rev().map(|x| Point::new(x, 3)));
        ring.extend((1..3).rev().map(|y| Point::new(0, y)));

        let window = Window::new(2, -1, 5, 1);
        let stops = donor_stops(&[ring], window);

        assert_eq!(stops.len(), 1);
        assert!(stops
            .iter()
            .all(|s| window.contains(s.entry) && window.contains(s.exit)));
        assert!(donor_stops(&[], window).is_empty());
    }
}
