# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Learning project: Monte Carlo simulations that compare simulated estimates with exact theoretical results. Tick off tasks in `PROJECT_PLAN.md` when they are done.

## Rules

- Use snake_case (PEP 8).
- Keep the existing probability math (formulas, estimators, transition probabilities, payouts) unless the user asks to change it.
- Explain every change in plain language, including the probability or Python concept behind it, because the user is learning.
- Don't change the strategy logic in `interesting_problem_simulation.py`.
- Always save plots to `images/` with `plt.savefig("images/<name>.png")` and `plt.close()`. Only call `plt.show()` after asking y/n (see `get_yes_no()` in `card_simulation.py` / `dice_simulation.py`), so piped runs never open a window.

## Conventions

- Scripts are standalone and interactive; there are no tests and no shared module. Run them from the repo root (plots save to a relative `images/` path). To skip the prompts, pipe answers in: `printf '7\n10000\n' | python3 dice_simulation.py`.
- `dice_simulation.py`, `card_simulation.py`, `gamblers_ruin_simulation.py`, `markov_chain_simulation.py` and `interesting_problem_simulation.py` follow the reference layout: `main()` behind a `__main__` guard, plus `get_int_input()` for input validation that re-asks. The other scripts still run at import time; copy this pattern when updating them.
- `card_simulation.py` asks for an optional seed after the run count (Enter = random). Any optimization must keep the seeded benchmark in `benchmarks/card_simulation_benchmark.md` printing identical counts.
- In `card_simulation.py`, the exact calculation `theoretical_probability()` loops over all 1,712,304 possible boards (about 60 s), so it only runs if the user answers `y` to the "Calculate exact odds?" prompt. Piped input that ends before that prompt counts as `n`, so the benchmark command still works unchanged.
- In `card_simulation.py`, `monte_carlo()` returns four values: the three counts plus Hand 1's running win % after every run. `images/card_convergence.png` is always saved (even on the benchmark run); the window opens only on `y` to "Show the convergence plot?".
- `gamblers_ruin_simulation.py` is a roulette game: bet on red every spin until the goal or $0. Inputs in order: start, goal, bet, wheel (1 = fair 18/36, 2 = European 18/37, 3 = American 18/38), games, then the y/n plot prompt. Example: `printf '10\n20\n1\n3\n10000\n' | python3 gamblers_ruin_simulation.py` (American, $1 bets, exact 25.85%; with a $10 bet it is 47.37%).
- In `gamblers_ruin_simulation.py`, start must be less than the goal and both must be multiples of the bet (otherwise `get_bet()` explains and re-asks). The exact answer works in bet units (`start // bet`, `goal // bet`): fair wheel `start / goal`, otherwise `(q**(goal - start) - q**goal) / (1 - q**goal)` with `q = p / (1 - p)` (q < 1, so big goals like 5000 → 10000 with $1 bets don't overflow). The fair wheel needs its own branch because q = 1 there. The sample game shown spin by spin is extra and not counted in the results. The plot is saved to `images/gamblers_ruin_convergence.png`.
- `markov_chain_simulation.py` is a bankroll Markov chain: levels 0 Broke, 1 Low, 2 Medium, 3 High, 4 Goal (0 and 4 are absorbing). Inputs in order: starting level (1-3), max rounds, games, then the y/n plot prompt. Example: `printf '1\n100\n100000\n' | python3 markov_chain_simulation.py`. With max_rounds 100 the exact goal chance is 20.17% from Low, 70.59% from Medium, 95.80% from High.
- In `markov_chain_simulation.py`, the chances live twice: in `transition()` (used by the simulation) and in `TRANSITION_CHANCES` (used by the exact answer). Keep them in sync. `exact_probabilities()` starts with 100% on the starting level and moves probability between levels once per round, up to max_rounds, in plain Python (no numpy). Exact average rounds = the sum of the "still playing" share (Low + Medium + High) before each round. The sample game shown round by round is extra and not counted in the results. The plot is saved to `images/markov_chain_convergence.png`.
- `interesting_problem_simulation.py` is a card clue game: 13 clubs face down (J, Q, K = 0, Ace-10 = 1-10), pick two and win their product; each $1 clue reveals the difference between two cards. Inputs in order: games per strategy, then the y/n plot prompt. Example: `printf '100000\n' | python3 interesting_problem_simulation.py`. Exact EVs: $16.92 no clues, $13.07 one clue, $12.75 two clues.
- In `interesting_problem_simulation.py`, the strategy rules live twice: in the strategy functions (used by the simulation, don't change them) and in `one_clue_pick()` / `two_clue_pick()` (used by the exact answer and the sample round). Keep them in sync. `exact_expected_values()` averages the profit over every ordered choice of positions with `itertools.permutations` (156, 17,160 and 154,440 choices). The sample round is extra and not counted in the results. The plot is saved to `images/interesting_problem_convergence.png`.
