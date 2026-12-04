//! Spanning tree coverage (Gabriel and Rimon, 2001) on a grid of blocks.
//!
//! Mega cells are 2 x 2 blocks. A spanning tree joins the needed mega cells,
//! and driving around the tree, out along one side of each branch and back
//! along the other, links every block to exactly two others: one cycle per
//! piece of the tree, through every block of every needed mega cell.

use std::collections::{HashMap, HashSet, VecDeque};

use rand::rngs::SmallRng;
use rand::seq::SliceRandom;

/// A mega cell or a block, as `(row, col)`.
pub(crate) type Cell = (i32, i32);

/// A tree edge, its lower end first.
type Edge = (Cell, Cell);

fn edge(a: Cell, b: Cell) -> Edge {
    (a.min(b), a.max(b))
}

/// A random BFS tree (forest) of `needed`: roots in sorted order, the
/// neighbours of each cell shuffled.
pub(crate) fn spanning_tree(needed: &[Cell], rng: &mut SmallRng) -> HashSet<Edge> {
    let lookup: HashSet<Cell> = needed.iter().copied().collect();
    let mut edges = HashSet::new();
    let mut seen = HashSet::with_capacity(needed.len());

    for &root in needed {
        if !seen.insert(root) {
            continue;
        }

        let mut queue = VecDeque::from([root]);
        while let Some((i, j)) = queue.pop_front() {
            let mut around = [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)];
            around.shuffle(rng);

            for q in around {
                if lookup.contains(&q) && seen.insert(q) {
                    edges.insert(edge((i, j), q));
                    queue.push_back(q);
                }
            }
        }
    }

    edges
}

/// The cycles around the tree, each a list of blocks in driving order.
/// Every block of a needed mega cell is on exactly one cycle.
pub(crate) fn circumnavigate(needed: &[Cell], edges: &HashSet<Edge>) -> Vec<Vec<Cell>> {
    let mut links: HashMap<Cell, Vec<Cell>> = HashMap::with_capacity(needed.len() * 4);
    let mut link = |a: Cell, b: Cell| {
        links.entry(a).or_default().push(b);
        links.entry(b).or_default().push(a);
    };

    for &(i, j) in needed {
        // each side: the neighbour, my two blocks on it, the two across
        let sides = [
            (
                (i + 1, j),
                [(2 * i + 1, 2 * j), (2 * i + 1, 2 * j + 1)],
                [(2 * i + 2, 2 * j), (2 * i + 2, 2 * j + 1)],
            ),
            (
                (i - 1, j),
                [(2 * i, 2 * j), (2 * i, 2 * j + 1)],
                [(2 * i - 1, 2 * j), (2 * i - 1, 2 * j + 1)],
            ),
            (
                (i, j + 1),
                [(2 * i, 2 * j + 1), (2 * i + 1, 2 * j + 1)],
                [(2 * i, 2 * j + 2), (2 * i + 1, 2 * j + 2)],
            ),
            (
                (i, j - 1),
                [(2 * i, 2 * j), (2 * i + 1, 2 * j)],
                [(2 * i, 2 * j - 1), (2 * i + 1, 2 * j - 1)],
            ),
        ];

        for (other, mine, across) in sides {
            match edges.contains(&edge((i, j), other)) {
                // a crossing is seen from both mega cells; link it once
                true if (i, j) < other => {
                    link(mine[0], across[0]);
                    link(mine[1], across[1]);
                }
                true => {}
                false => link(mine[0], mine[1]),
            }
        }
    }

    walk_cycles(&links)
}

/// Follows the links from each unseen block, starts in sorted order.
fn walk_cycles(links: &HashMap<Cell, Vec<Cell>>) -> Vec<Vec<Cell>> {
    let mut starts: Vec<Cell> = links.keys().copied().collect();
    starts.sort_unstable();

    let mut seen = HashSet::with_capacity(links.len());
    let mut cycles = Vec::new();

    for start in starts {
        if !seen.insert(start) {
            continue;
        }

        let mut cycle = vec![start];
        let (mut prev, mut cur) = (None, start);
        loop {
            let ends = &links[&cur];
            let next = match prev == Some(ends[0]) {
                true => ends[1],
                false => ends[0],
            };
            if next == start {
                break;
            }

            seen.insert(next);
            cycle.push(next);
            (prev, cur) = (Some(cur), next);
        }

        cycles.push(cycle);
    }

    cycles
}

#[cfg(test)]
mod tests {
    use rand::SeedableRng;

    use super::*;

    fn blocks_of(needed: &[Cell]) -> HashSet<Cell> {
        needed
            .iter()
            .flat_map(|&(i, j)| {
                [
                    (2 * i, 2 * j),
                    (2 * i + 1, 2 * j),
                    (2 * i, 2 * j + 1),
                    (2 * i + 1, 2 * j + 1),
                ]
            })
            .collect()
    }

    #[test]
    fn one_cycle_through_every_block_with_unit_steps() {
        // an L of mega cells with a branch
        let needed = vec![(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (1, 2)];
        let mut rng = SmallRng::seed_from_u64(3);

        let edges = spanning_tree(&needed, &mut rng);
        assert_eq!(edges.len(), needed.len() - 1);

        let cycles = circumnavigate(&needed, &edges);
        assert_eq!(cycles.len(), 1);

        let cycle = &cycles[0];
        let visited: HashSet<Cell> = cycle.iter().copied().collect();
        assert_eq!(visited, blocks_of(&needed));
        assert_eq!(cycle.len(), visited.len());

        for (a, b) in cycle.iter().zip(cycle.iter().cycle().skip(1)) {
            assert_eq!((a.0 - b.0).abs() + (a.1 - b.1).abs(), 1, "{a:?} -> {b:?}");
        }
    }

    #[test]
    fn separate_pieces_give_separate_cycles() {
        let needed = vec![(0, 0), (0, 5)];
        let mut rng = SmallRng::seed_from_u64(0);

        let cycles = circumnavigate(&needed, &spanning_tree(&needed, &mut rng));

        assert_eq!(cycles.len(), 2);
        assert!(cycles.iter().all(|c| c.len() == 4));
    }
}
