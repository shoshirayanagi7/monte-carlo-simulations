import os
import random
import statistics
from itertools import permutations

import matplotlib.pyplot as plt

CARD_VALUES = [0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]


def create_hidden_cards():
    """
    Shuffles the 13 club values into unknown positions.
    J, Q, K are represented as 0.
    """
    cards = CARD_VALUES.copy()
    random.shuffle(cards)
    return cards


def no_information_strategy(cards):
    """
    Buy no clues and randomly choose two cards.
    """

    chosen_cards = random.sample(cards, 2)

    payout = chosen_cards[0] * chosen_cards[1]
    information_cost = 0

    return payout - information_cost


def one_clue_strategy(cards):
    """
    Buy one $1 difference clue.

    This is only a simple heuristic strategy,
    NOT necessarily the optimal strategy.
    """

    positions = random.sample(range(13), 4)

    card_a = positions[0]
    card_b = positions[1]
    card_c = positions[2]
    card_d = positions[3]

    difference = abs(cards[card_a] - cards[card_b])

    information_cost = 1

    # Simple rule:
    # A large difference suggests A/B contains
    # very different card values.
    #
    # If difference is small, abandon them and
    # choose two new unknown cards.
    if difference >= 6:
        chosen_1 = card_a
        chosen_2 = card_b

    else:
        chosen_1 = card_c
        chosen_2 = card_d

    payout = cards[chosen_1] * cards[chosen_2]

    return payout - information_cost


def two_clue_strategy(cards):
    """
    Buy two difference clues involving three cards.

    Again, this is a fixed heuristic,
    not a mathematically optimal policy.
    """

    positions = random.sample(range(13), 5)

    a = positions[0]
    b = positions[1]
    c = positions[2]
    d = positions[3]
    e = positions[4]

    difference_ab = abs(cards[a] - cards[b])
    difference_ac = abs(cards[a] - cards[c])

    information_cost = 2

    # Simple information-based rule
    if difference_ab >= 6 and difference_ac >= 6:
        chosen_1 = b
        chosen_2 = c

    elif difference_ab >= 6:
        chosen_1 = a
        chosen_2 = b

    elif difference_ac >= 6:
        chosen_1 = a
        chosen_2 = c

    else:
        chosen_1 = d
        chosen_2 = e

    payout = cards[chosen_1] * cards[chosen_2]

    return payout - information_cost


# ---------------------------------------------------------------------------
# Non-random copies of the strategy rules.
# They take the positions as input instead of drawing them at random, so the
# exact calculation can try every possible choice. KEEP THESE IN SYNC with the
# strategy functions above (same >= 6 thresholds, same cards picked).
# ---------------------------------------------------------------------------

def one_clue_pick(cards, positions):
    """
    Same rule as one_clue_strategy(): returns the two positions it keeps.
    """
    a, b, c, d = positions

    if abs(cards[a] - cards[b]) >= 6:
        return a, b
    return c, d


def two_clue_pick(cards, positions):
    """
    Same rule as two_clue_strategy(): returns the two positions it keeps.
    """
    a, b, c, d, e = positions
    difference_ab = abs(cards[a] - cards[b])
    difference_ac = abs(cards[a] - cards[c])

    if difference_ab >= 6 and difference_ac >= 6:
        return b, c
    if difference_ab >= 6:
        return a, b
    if difference_ac >= 6:
        return a, c
    return d, e


def exact_expected_values():
    """
    Calculates each strategy's exact expected profit.

    A random shuffle plus random.sample makes every ordered choice of
    different card positions equally likely, so the exact expected value
    is the average profit over all of them:
      no clues  -> 2 positions:  13 * 12            =     156 choices
      one clue  -> 4 positions:  13 * 12 * 11 * 10  =  17,160 choices
      two clues -> 5 positions:  13 * 12 * 11 * 10 * 9 = 154,440 choices
    """
    cards = CARD_VALUES

    total = 0
    count = 0
    for a, b in permutations(range(13), 2):
        total += cards[a] * cards[b]
        count += 1
    no_info_exact = total / count

    total = 0
    count = 0
    for positions in permutations(range(13), 4):
        chosen_1, chosen_2 = one_clue_pick(cards, positions)
        total += cards[chosen_1] * cards[chosen_2] - 1
        count += 1
    one_clue_exact = total / count

    total = 0
    count = 0
    for positions in permutations(range(13), 5):
        chosen_1, chosen_2 = two_clue_pick(cards, positions)
        total += cards[chosen_1] * cards[chosen_2] - 2
        count += 1
    two_clue_exact = total / count

    return no_info_exact, one_clue_exact, two_clue_exact


def run_simulation(strategy, run_amount):
    """
    Runs one strategy many times and calculates
    estimated expected value and variance.
    Also returns the running average profit after every game (for the plot).
    """

    results = []
    running_averages = []
    total_profit = 0

    for i in range(1, run_amount + 1):
        cards = create_hidden_cards()
        result = strategy(cards)

        results.append(result)
        total_profit += result
        running_averages.append(total_profit / i)

    average_profit = sum(results) / run_amount
    variance = statistics.pvariance(results)

    return average_profit, variance, running_averages


def format_money(amount):
    """
    Writes a dollar amount with the minus sign in front: -$2, not $-2.
    """
    if amount < 0:
        return f"-${-amount}"
    return f"${amount}"


def card_label(cards, position):
    """
    Describes one card as e.g. 'card 4 (= 7)'. Positions are shown from 1.
    """
    return f"card {position + 1} (= {cards[position]})"


def show_sample_round():
    """
    Deals one board and shows what each strategy does with it.
    This round is only an example and is not counted in the results.
    """
    cards = create_hidden_cards()

    print()
    print("Sample round (not counted in the results)")
    print("Hidden board: " + "  ".join(str(value) for value in cards))

    # No clues: just pick two cards.
    a, b = random.sample(range(13), 2)
    profit = cards[a] * cards[b]
    print()
    print("No clues:")
    print(f"  Picks {card_label(cards, a)} and {card_label(cards, b)}")
    print(f"  Profit: {cards[a]} x {cards[b]} = {format_money(profit)}")

    # One clue: ask about A and B, keep them or switch to C and D.
    positions = random.sample(range(13), 4)
    a, b = positions[0], positions[1]
    chosen_1, chosen_2 = one_clue_pick(cards, positions)
    profit = cards[chosen_1] * cards[chosen_2] - 1
    print()
    print("One clue ($1):")
    print(f"  Clue: difference between card {a + 1} and card {b + 1} is "
          f"{abs(cards[a] - cards[b])}")
    print(f"  Picks {card_label(cards, chosen_1)} and {card_label(cards, chosen_2)}")
    print(f"  Profit: {cards[chosen_1]} x {cards[chosen_2]} - $1 = {format_money(profit)}")

    # Two clues: ask about A-B and A-C.
    positions = random.sample(range(13), 5)
    a, b, c = positions[0], positions[1], positions[2]
    chosen_1, chosen_2 = two_clue_pick(cards, positions)
    profit = cards[chosen_1] * cards[chosen_2] - 2
    print()
    print("Two clues ($2):")
    print(f"  Clue 1: difference between card {a + 1} and card {b + 1} is "
          f"{abs(cards[a] - cards[b])}")
    print(f"  Clue 2: difference between card {a + 1} and card {c + 1} is "
          f"{abs(cards[a] - cards[c])}")
    print(f"  Picks {card_label(cards, chosen_1)} and {card_label(cards, chosen_2)}")
    print(f"  Profit: {cards[chosen_1]} x {cards[chosen_2]} - $2 = {format_money(profit)}")


def get_int_input(prompt, min_value, max_value=None):
    """
    Keeps asking until the user types a whole number in the allowed range.
    """
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")
            continue

        if value < min_value or (max_value is not None and value > max_value):
            if max_value is None:
                print(f"Please enter a number that is at least {min_value}.")
            else:
                print(f"Please enter a number between {min_value} and {max_value}.")
            continue

        return value


def get_yes_no(prompt):
    """
    Keeps asking until the user types y or n. Returns True for yes.
    If there is no more input (for example, piped answers ran out), counts as no.
    """
    while True:
        try:
            answer = input(prompt).strip().lower()
        except EOFError:
            print()
            return False
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter y or n.")


def print_comparison_table(rows):
    """
    rows: list of (name, simulated EV, exact EV, variance).
    """
    print()
    print(f"{'Strategy':<10} | {'Simulated EV':>12} | {'Exact EV':>8} | "
          f"{'Abs error':>9} | {'Variance':>8}")
    print("-" * 60)

    for name, simulated, exact, variance in rows:
        absolute_error = abs(simulated - exact)
        print(f"{name:<10} | {'$' + format(simulated, '.2f'):>12} | "
              f"{'$' + format(exact, '.2f'):>8} | "
              f"{'$' + format(absolute_error, '.2f'):>9} | {variance:>8.2f}")


def plot_convergence(histories, exact_values, show_plot):
    """
    Plots each strategy's running average profit against its exact value
    and saves the graph to images/interesting_problem_convergence.png.
    """
    names = ["No clues", "One clue", "Two clues"]
    colors = ["royalblue", "darkorange", "seagreen"]

    plt.figure(figsize=(10, 6))

    for name, color, history, exact in zip(names, colors, histories, exact_values):
        game_numbers = range(1, len(history) + 1)
        plt.plot(game_numbers, history, color=color, label=f"{name} (simulated)")
        plt.axhline(
            y=exact,
            color=color,
            linestyle="--",
            label=f"{name} exact: ${exact:.2f}"
        )

    plt.xlabel("Number of games")
    plt.ylabel("Average profit ($)")
    plt.title("Monte Carlo Convergence: Average Profit per Strategy")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    os.makedirs("images", exist_ok=True)
    save_path = "images/interesting_problem_convergence.png"
    plt.savefig(save_path)
    if show_plot:
        plt.show()
    plt.close()

    print()
    print(f"Convergence plot saved to {save_path}")


def main():
    print("This is a Monte Carlo Card Clue Game")
    print("The 13 clubs are shuffled face down (J, Q and K count as 0, "
          "Ace to 10 as 1 to 10).")
    print("You turn over two cards and win their values multiplied together.")
    print("For $1 each you can buy a clue: the difference between two cards' values.")

    show_sample_round()

    print()
    run_amount = get_int_input("How many games per strategy?: ", 1)

    no_info_ev, no_info_variance, no_info_history = run_simulation(
        no_information_strategy,
        run_amount
    )

    one_clue_ev, one_clue_variance, one_clue_history = run_simulation(
        one_clue_strategy,
        run_amount
    )

    two_clue_ev, two_clue_variance, two_clue_history = run_simulation(
        two_clue_strategy,
        run_amount
    )

    no_info_exact, one_clue_exact, two_clue_exact = exact_expected_values()

    print_comparison_table([
        ("No clues", no_info_ev, no_info_exact, no_info_variance),
        ("One clue", one_clue_ev, one_clue_exact, one_clue_variance),
        ("Two clues", two_clue_ev, two_clue_exact, two_clue_variance),
    ])

    print()
    show_plot = get_yes_no("Show the plot? (y/n): ")
    plot_convergence(
        [no_info_history, one_clue_history, two_clue_history],
        [no_info_exact, one_clue_exact, two_clue_exact],
        show_plot
    )


if __name__ == "__main__":
    main()
