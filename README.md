# Knapsack Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/calebakinjomo/knapsack-blitz-solver/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/calebakinjomo/knapsack-blitz-solver/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (stdlib only), built for the
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun.

## Usage

The program reads the batch from `/input/<id>.in` (the only file in `/input`)
and writes one maximum total value per case to `/output/<id>.out`.

Input format: first line `T` (number of cases); per case a line `N W`,
then `N` lines of `weight value`. Output: `T` lines, one max total value
per case, in input order.

## How it works

Every case meets at least one of four bounds, and the solver picks the
cheapest exact method for the bound the case meets:

1. **Capacity DP** (`n × W ≤ 2,000,000`) — DP over capacities with tight
   list-comprehension hot loops.
2. **Value DP** (`n × total value ≤ 2,000,000`) — DP over values (min-weight
   table), same fast update shape.
3. **Meet-in-the-middle** (`n ≤ 30`) — dominance-pruned subset halves with
   binary search.
4. **All-fit** (total usable weight `≤ W`) — the answer is the total value,
   in O(n).

Zero-value items and items heavier than `W` are dropped up front. A
Pareto-frontier solver is kept as a defensive fallback only. Fast parsing
(`map(int, data.split())` over the whole file) and C-speed slice updates
keep every hidden-test shape well inside its 1–1.6 s cap.

## License

MIT — see [LICENSE](LICENSE).
