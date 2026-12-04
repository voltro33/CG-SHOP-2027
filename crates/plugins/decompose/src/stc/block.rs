//! The block: the largest rectangle inside the cutter. A cutter standing on
//! a block's anchor mows the whole block, whatever its shape around it.

use mow_core::{Cutter, Point};

/// A `width x height` rectangle of cutter cells whose lower left cell sits
/// at `corner`, relative to the cutter's center.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct Block {
    pub width: i32,
    pub height: i32,
    pub corner: Point,
}

impl Block {
    /// The largest-area rectangle inside `cutter`; ties keep the first found,
    /// scanning corners left to right, then bottom to top.
    pub fn largest(cutter: &Cutter) -> Self {
        let cells = cutter.cells();
        let b = cutter.bounds();

        let mut best = Self {
            width: 1,
            height: 1,
            corner: cutter.offsets()[0],
        };
        let mut best_area = 0;

        for x in b.x_min..=b.x_max {
            for y in b.y_min..=b.y_max {
                if !cells.contains(Point::new(x, y)) {
                    continue;
                }

                // grow rows up from (x, y), keeping the narrowest row so far
                let mut narrowest = i32::MAX;
                for height in 1..=(b.y_max - y + 1) {
                    let row = y + height - 1;
                    let width = (0..)
                        .take_while(|&w| cells.contains(Point::new(x + w, row)))
                        .count() as i32;

                    narrowest = narrowest.min(width);
                    if narrowest == 0 {
                        break;
                    }

                    if narrowest * height > best_area {
                        best_area = narrowest * height;
                        best = Self {
                            width: narrowest,
                            height,
                            corner: Point::new(x, y),
                        };
                    }
                }
            }
        }

        best
    }

    /// The largest block, and the largest lying the other way if its shape
    /// differs (a plus has both).
    pub fn shapes(cutter: &Cutter) -> Vec<Self> {
        let first = Self::largest(cutter);
        let turned = Self::largest(&cutter.transposed()).transposed();

        match (turned.width, turned.height) == (first.width, first.height) {
            true => vec![first],
            false => vec![first, turned],
        }
    }

    const fn transposed(self) -> Self {
        Self {
            width: self.height,
            height: self.width,
            corner: self.corner.transposed(),
        }
    }
}

#[cfg(test)]
mod tests {
    use mow_core::BitGrid;

    use super::*;
    use crate::testing::{square, x_cutter};

    fn cutter(cells: &[(i32, i32)]) -> Cutter {
        let points: Vec<Point> = cells.iter().map(|&c| c.into()).collect();
        Cutter::new(BitGrid::from_cells(&points).unwrap().unwrap()).unwrap()
    }

    #[test]
    fn a_square_cutter_is_its_own_block() {
        let block = Block::largest(&cutter(&square(5)));

        assert_eq!((block.width, block.height), (5, 5));
        assert_eq!(block.corner, Point::new(-2, -2));
    }

    #[test]
    fn an_x_cutter_has_a_single_cell_block() {
        let block = Block::largest(&cutter(&x_cutter()));

        assert_eq!(block.width * block.height, 1);
    }

    #[test]
    fn a_plus_gives_both_bars() {
        // a plus with arms 2 long and 1 wide, and a 3 x 1 bar each way
        let plus: Vec<(i32, i32)> = (-2..=2)
            .map(|x| (x, 0))
            .chain([(0, -2), (0, -1), (0, 1), (0, 2)])
            .collect();
        let shapes = Block::shapes(&cutter(&plus));

        let dims: Vec<(i32, i32)> = shapes.iter().map(|b| (b.width, b.height)).collect();
        assert_eq!(dims, vec![(5, 1), (1, 5)]);
    }
}
