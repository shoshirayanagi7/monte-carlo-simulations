import os
import random
import matplotlib.pyplot as plt

# States
# 0 = Broke
# 1 = Low bankroll
# 2 = Medium bankroll
# 3 = High bankroll
# 4 = Goal reached

STATE_NAMES = ["Broke", "Low", "Medium", "High", "Goal"]

# The same chances that transition() uses, written as a table:
# TRANSITION_CHANCES[from_state][to_state] = probability.
# Broke (0) and Goal (4) are absorbing: once there, you stay there.
TRANSITION_CHANCES = {
    0: {0: 1.0},
    1: {0: 0.50, 1: 0.30, 2: 0.20},
    2: {1: 0.20, 2: 0.40, 3: 0.40},
    3: {2: 0.10, 3: 0.30, 4: 0.60},
    4: {4: 1.0},
}


def transition(current_state):
    """
    Chooses the next state based only on the current state.
    """
    roll = random.random()

    if current_state == 0:
        return 0

    elif current_state == 1:
        if roll < 0.50:
            return 0
        elif roll < 0.80:
            return 1
        else:
            return 2

    elif current_state == 2:
        if roll < 0.20:
            return 1
        elif roll < 0.60:
            return 2
        else:
            return 3

    elif current_state == 3:
        if roll < 0.10:
            return 2
        elif roll < 0.40:
            return 3
        else:
            return 4

    elif current_state == 4:
        return 4


def run_once(starting_state, max_rounds):
    """
    Runs one Markov chain simulation.
    Stops if the player goes broke, reaches the goal,
    or reaches the maximum number of rounds.
    """

    current_state = starting_state
    rounds = 0

    while current_state != 0 and current_state != 4 and rounds < max_rounds:
        current_state = transition(current_state)
        rounds += 1

    return current_state, rounds


def monte_carlo(starting_state, max_rounds, run_amount):
    """
    Repeats the Markov chain many times and records results.
    Also returns the running goal percentage after every game.
    """

    broke_count = 0
    goal_count = 0
    unfinished_count = 0
    total_rounds = 0
    goal_history = []  # goal % after game 1, 2, ..., run_amount

    for i in range(1, run_amount + 1):
        final_state, rounds = run_once(starting_state, max_rounds)

        total_rounds += rounds

        if final_state == 0:
            broke_count += 1

        elif final_state == 4:
            goal_count += 1

        else:
            unfinished_count += 1

        goal_history.append(goal_count / i * 100)

    broke_probability = (broke_count / run_amount) * 100
    goal_probability = (goal_count / run_amount) * 100
    unfinished_probability = (unfinished_count / run_amount) * 100

    average_rounds = total_rounds / run_amount

    return (
        broke_probability,
        goal_probability,
        unfinished_probability,
        average_rounds,
        goal_history
    )


def exact_probabilities(starting_state, max_rounds):
    """
    Calculates the exact answer by tracking how much probability
    sits on each of the five levels, one round at a time.
    Returns broke %, goal %, not-finished % and the exact average rounds.
    """
    # Before round 1, all of the probability (100%) is on the starting level.
    level_chances = [0.0] * 5
    level_chances[starting_state] = 1.0

    average_rounds = 0.0

    for _ in range(max_rounds):
        # A round is played only by games still on Low, Medium or High,
        # so this share adds to the expected number of rounds.
        average_rounds += level_chances[1] + level_chances[2] + level_chances[3]

        # Each level hands its share on to the levels it can move to.
        next_chances = [0.0] * 5
        for from_state in range(5):
            for to_state, chance in TRANSITION_CHANCES[from_state].items():
                next_chances[to_state] += level_chances[from_state] * chance
        level_chances = next_chances

    broke_probability = level_chances[0] * 100
    goal_probability = level_chances[4] * 100
    unfinished_probability = (level_chances[1] + level_chances[2] + level_chances[3]) * 100

    return broke_probability, goal_probability, unfinished_probability, average_rounds


def print_intro():
    """
    Explains the game and shows the chance of moving between levels.
    """
    print("MARKOV CHAIN CASINO SIMULATION")
    print()
    print("You start a casino night with a Low, Medium or High bankroll.")
    print("Each round your bankroll level can drop, stay the same, or rise,")
    print("and the chance depends only on where you are now.")
    print("The game ends when you go Broke or reach the Goal, or when you hit the round limit.")
    print()
    print("Chance of moving from one level to another each round:")
    print("From \\ To".ljust(10) + "".join(f"{name:>8}" for name in STATE_NAMES))
    for from_state in (1, 2, 3):
        row = f"{STATE_NAMES[from_state]:<10}"
        for to_state in range(5):
            chance = TRANSITION_CHANCES[from_state].get(to_state)
            row += f"{'-':>8}" if chance is None else f"{chance * 100:>7.0f}%"
        print(row)
    print()


def play_sample_game(starting_state, max_rounds):
    """
    Plays one extra game and prints it round by round.
    This game is only an example and is not counted in the results.
    """
    print()
    print("SAMPLE GAME (not counted in the results)")
    current_state = starting_state
    rounds = 0
    print(f"Start: {STATE_NAMES[current_state]}")

    while current_state != 0 and current_state != 4 and rounds < max_rounds:
        next_state = transition(current_state)
        rounds += 1
        print(f"Round {rounds}: {STATE_NAMES[current_state]} -> {STATE_NAMES[next_state]}")
        current_state = next_state

    if current_state == 0:
        print(f"Went broke after {rounds} rounds.")
    elif current_state == 4:
        print(f"Reached the goal after {rounds} rounds.")
    else:
        print(f"Still on {STATE_NAMES[current_state]} after the {max_rounds}-round limit.")


def print_comparison(simulated, exact, run_amount):
    """
    Prints simulated vs exact results side by side.
    """
    labels = ["Going broke", "Reaching goal", "Not finished"]

    print()
    print(f"RESULTS ({run_amount:,} simulated games)")
    print(f"{'Outcome':<15} | {'Simulated %':>11} | {'Exact %':>8} | {'Difference':>10}")
    print("-" * 54)
    for label, sim_value, exact_value in zip(labels, simulated[:3], exact[:3]):
        difference = abs(sim_value - exact_value)
        print(f"{label:<15} | {sim_value:>11.2f} | {exact_value:>8.2f} | {difference:>10.2f}")

    print()
    print(f"Average rounds played: simulated {simulated[3]:.2f}, exact {exact[3]:.2f}")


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


def plot_convergence(goal_history, exact_goal, starting_state, show_plot):
    """
    Plots the running goal percentage against the exact answer
    and saves the graph to images/markov_chain_convergence.png.
    """
    game_numbers = range(1, len(goal_history) + 1)

    plt.figure(figsize=(10, 6))

    plt.plot(
        game_numbers,
        goal_history,
        label="Simulated goal %",
        color="royalblue"
    )

    plt.axhline(
        y=exact_goal,
        color="red",
        linestyle="--",
        label=f"Exact goal %: {exact_goal:.2f}%"
    )

    plt.xlabel("Number of games")
    plt.ylabel("Chance of reaching the goal (%)")
    plt.title(f"Monte Carlo Convergence: Reaching the Goal from {STATE_NAMES[starting_state]}")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    os.makedirs("images", exist_ok=True)
    save_path = "images/markov_chain_convergence.png"
    plt.savefig(save_path)
    if show_plot:
        plt.show()
    plt.close()

    print()
    print(f"Convergence plot saved to {save_path}")


def main():
    print_intro()

    starting_state = get_int_input("Choose starting level (1 = Low, 2 = Medium, 3 = High): ", 1, 3)
    max_rounds = get_int_input("Maximum number of rounds per game: ", 1)
    run_amount = get_int_input("How many simulations?: ", 1)

    play_sample_game(starting_state, max_rounds)

    *simulated, goal_history = monte_carlo(starting_state, max_rounds, run_amount)
    exact = exact_probabilities(starting_state, max_rounds)

    print_comparison(simulated, exact, run_amount)

    print()
    show_plot = get_yes_no("Show the plot? (y/n): ")
    plot_convergence(goal_history, exact[1], starting_state, show_plot)


if __name__ == "__main__":
    main()
