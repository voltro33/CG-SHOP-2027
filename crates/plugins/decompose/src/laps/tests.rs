use super::*;
use crate::testing::{problem, rectangle, square, sweeps_every_cell, x_cutter};

#[test]
fn the_segments_sweep_the_whole_lawn() {
    for (cutter, lawn) in [
        (square(3), rectangle(20, 11)),
        (square(5), rectangle(7, 31)),
        (x_cutter(), rectangle(9, 9)),
        (square(3), rectangle(4, 4)),
    ] {
        let p = problem(&lawn, &cutter);
        let segments = BoundaryLaps::new().decompose(&p).unwrap();

        assert!(sweeps_every_cell(&p, &segments));
    }
}

#[test]
fn an_l_shaped_lawn_with_a_hole_is_swept_at_any_lap_count() {
    let mut lawn = rectangle(24, 6);
    lawn.extend((6..30).map(|y| (y, 0, 5)));
    lawn.retain(|&(y, _, _)| y != 3);
    lawn.extend([(3, 0, 8), (3, 16, 23)]);
    let p = problem(&lawn, &square(3));

    for laps in [0, 1, 2, 5] {
        let segments = BoundaryLaps {
            laps,
            phases: 3,
            seed: 7,
        }
        .decompose(&p)
        .unwrap();

        assert!(sweeps_every_cell(&p, &segments), "laps={laps}");
    }
}

#[test]
fn a_rectangle_is_one_lap_and_lanes_inside_it() {
    // 30 x 18 with a 3 x 3 cutter: a ring of 28 blocks, lanes inside
    let p = problem(&rectangle(30, 18), &square(3));

    let segments = BoundaryLaps {
        laps: 1,
        phases: 1,
        seed: 0,
    }
    .decompose(&p)
    .unwrap();

    assert!(sweeps_every_cell(&p, &segments));
    // the ring's four sides plus a few lanes, not one segment per block
    assert!(segments.len() <= 12, "{}", segments.len());
}

#[test]
fn no_laps_is_plain_lanes() {
    let p = problem(&rectangle(30, 18), &square(3));

    let segments = BoundaryLaps {
        laps: 0,
        phases: 1,
        seed: 0,
    }
    .decompose(&p)
    .unwrap();

    assert!(sweeps_every_cell(&p, &segments));
    assert_eq!(segments.len(), 6);
}

#[test]
fn an_x_cutter_lanes_a_whole_cutter_apart() {
    // the X's largest block is one cell, but its lanes are three rows tall
    let p = problem(&rectangle(30, 30), &x_cutter());

    let segments = BoundaryLaps::new().decompose(&p).unwrap();

    assert!(sweeps_every_cell(&p, &segments));
    let swept: u64 = segments.iter().map(|s| s.start().l1(s.end())).sum();
    assert!(swept < 30 * 30 / 2, "{swept}");
}

#[test]
fn the_label_names_changed_knobs() {
    assert_eq!(BoundaryLaps::new().label(), "laps");
    assert_eq!(
        BoundaryLaps {
            laps: 2,
            phases: 3,
            seed: 5
        }
        .label(),
        "laps/laps=2/phases=3/seed=5"
    );
}
