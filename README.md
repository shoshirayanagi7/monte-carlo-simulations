# Monte Carlo Simulations

A learning project about probability. Each script plays a random game many times (a Monte Carlo simulation), then compares the simulated answer with the exact answer worked out with math. The more games you play, the closer the two get. Every script saves a chart of this to `images/`.

## Install

You need Python 3 and matplotlib:

```
pip install matplotlib
```

## Run

Run each script from the repo root (the charts save to `images/`):

```
python3 dice_simulation.py
```

The scripts ask questions as they go. To skip the questions, pipe the answers in, as in the commands below. If the input runs out before the "Show the plot? (y/n)" question, the answer counts as no, and the chart is still saved.

The results below come from single runs of these commands. The simulated numbers will be a little different each time.

---

## 1. Dice sum (`dice_simulation.py`)

Roll two dice and estimate the chance of a chosen sum. The exact answer comes from counting: 6 of the 36 equally likely rolls add up to 7, so the chance is 6/36.

```
printf '7\n10000\n' | python3 dice_simulation.py
```

| Sum 7, 10,000 rolls | Simulated | Exact  |
|---------------------|-----------|--------|
| Chance              | 16.82%    | 16.67% |

![Dice convergence](images/dice_convergence.png)

## 2. Poker hands (`card_simulation.py`)

Enter two Texas Hold'em starting hands. The script deals random five-card boards from the rest of the deck (without replacement) and counts who wins. If you answer `y` to "Calculate exact odds?", it checks all 1,712,304 possible boards, which takes about a minute. You can also enter a seed to get the same run again.

```
printf 'ACE\nSPADES\nKING\nSPADES\nTWO\nHEARTS\nTWO\nCLUBS\n10000\n42\ny\n' | python3 card_simulation.py
```

| A♠K♠ vs 2♥2♣, 10,000 boards, seed 42 | Simulated | Exact  |
|--------------------------------------|-----------|--------|
| A♠K♠ wins                            | 50.74%    | 49.77% |
| 2♥2♣ wins                            | 48.79%    | 49.60% |
| Tie                                  | 0.47%     | 0.63%  |

![Card convergence](images/card_convergence.png)

## 3. Roulette / gambler's ruin (`gamblers_ruin_simulation.py`)

Bet on red every spin until you reach your goal or run out of money. The green pockets tilt each spin slightly towards the house. Over a long game that small edge adds up, and you win much less often than on a fair wheel. The exact answer is the classic gambler's ruin formula, counted in bets.

You choose the wheel: 1 = fair (18/36 red), 2 = European (18/37), 3 = American (18/38).

```
printf '10\n20\n1\n3\n10000\n' | python3 gamblers_ruin_simulation.py
```

| $10 to $20, $1 bets, American wheel, 10,000 games | Simulated | Exact  |
|---------------------------------------------------|-----------|--------|
| Chance of reaching $20                            | 25.87%    | 25.85% |

On a fair wheel the same game would be 50%. Betting $10 instead of $1 raises the American-wheel chance to 47.37%, because fewer spins give the house edge less time to work.

![Roulette convergence](images/gamblers_ruin_convergence.png)

## 4. Bankroll Markov chain (`markov_chain_simulation.py`)

Your bankroll moves between five levels: Broke, Low, Medium, High and Goal. Each round, the next level depends only on the current one (that is what makes it a Markov chain). Broke and Goal are absorbing: once you get there, you stay. The exact answer moves the probabilities from level to level, one round at a time.

```
printf '1\n100\n100000\n' | python3 markov_chain_simulation.py
```

| Start at Low, up to 100 rounds, 100,000 games | Simulated | Exact  |
|-----------------------------------------------|-----------|--------|
| Reach the goal                                | 20.05%    | 20.17% |
| Go broke                                      | 79.95%    | 79.83% |
| Average rounds played                         | 2.52      | 2.52   |

![Markov chain convergence](images/markov_chain_convergence.png)

## 5. Card clue game (`interesting_problem_simulation.py`)

The 13 clubs lie face down (J, Q, K = 0; Ace to 10 = 1 to 10). You pick two cards and win their product. For $1 you can buy a clue: the difference between two cards. Is the clue worth its price? The exact expected values come from checking every ordered choice of cards with `itertools.permutations`.

```
printf '100000\n' | python3 interesting_problem_simulation.py
```

| 100,000 games per strategy | Simulated EV | Exact EV |
|----------------------------|--------------|----------|
| No clues                   | $17.01       | $16.92   |
| One clue                   | $13.11       | $13.07   |
| Two clues                  | $12.80       | $12.75   |

With these strategies, the clues don't pay for themselves: playing with no clues has the highest expected value.

![Clue game convergence](images/interesting_problem_convergence.png)
