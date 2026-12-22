import os
import random
import matplotlib.pyplot as plt


# Each wheel: (name, red pockets, total pockets).
# Fair:     18 red + 18 black                  -> 18/36 = 50%
# European: 18 red + 18 black + green 0        -> 18/37
# American: 18 red + 18 black + green 0 and 00 -> 18/38
WHEELS = {
    1: ("Fair", 18, 36),
    2: ("European", 18, 37),
    3: ("American", 18, 38),
}
RED_POCKETS = 18
BLACK_POCKETS = 18


def spin_wheel(total_pockets):
    """
    Spins the wheel once and returns the colour of the pocket.
    Pockets 0-17 are red, 18-35 are black, and any extra pockets are green.
    """
    pocket = random.randrange(total_pockets)

    if pocket < RED_POCKETS:
        return "red"
    elif pocket < RED_POCKETS + BLACK_POCKETS:
        return "black"
    else:
        return "green"


def run_once(money_start, money_goal, bet, total_pockets, spins_to_show=0):
    """
    Plays one game: bet on red every spin until you reach the goal or go broke.
    Returns ("Win" or "Loss", number of spins).
    If spins_to_show > 0, prints the first few spins.
    """
    money_tracker = money_start
    spin_count = 0

    while money_tracker > 0 and money_tracker < money_goal:
        colour = spin_wheel(total_pockets)
        spin_count += 1

        if colour == "red":
            money_tracker += bet
            outcome = f"win ${bet}"
        else:
            money_tracker -= bet
            outcome = f"lose ${bet}"

        if spin_count <= spins_to_show:
            print(f"  Spin {spin_count:>2}: {colour:<5} - {outcome} -> ${money_tracker}")

    if money_tracker == 0:
        return "Loss", spin_count
    else:
        return "Win", spin_count


def play_sample_game(money_start, money_goal, bet, total_pockets):
    """
    Plays one extra game and prints the first 10 spins.
    This game is only for show; it is not counted in the results.
    """
    spins_to_show = 10

    print(f"\nSample game (first {spins_to_show} spins), starting with ${money_start}:")
    result, spin_count = run_once(money_start, money_goal, bet, total_pockets, spins_to_show)

    if spin_count > spins_to_show:
        print(f"  ... {spin_count - spins_to_show} more spins ...")

    if result == "Win":
        print(f"  Reached the ${money_goal} goal after {spin_count} spins.")
    else:
        print(f"  Went broke after {spin_count} spins.")


def monte_carlo(money_start, money_goal, bet, total_pockets, run_amount):
    """
    Plays many games. Returns the win count, loss count, total spins,
    and the estimated win % after each game.
    """
    loss_count = 0
    win_count = 0
    total_spins = 0
    estimated_probabilities = []  # Stores the estimate after each game

    for i in range(run_amount):
        run_result, spin_count = run_once(money_start, money_goal, bet, total_pockets)
        total_spins += spin_count

        if run_result == "Loss":
            loss_count += 1
        elif run_result == "Win":
            win_count += 1

        # i starts at 0, so i + 1 is the number of completed games.
        current_probability = win_count / (i + 1) * 100
        estimated_probabilities.append(current_probability)

    return win_count, loss_count, total_spins, estimated_probabilities


def estimated_probability(win_count, run_amount):
    """
    Returns the simulated win percentage.
    """
    return win_count / run_amount * 100


def theoretical_probability(money_start, money_goal, bet, red_pockets, total_pockets):
    """
    Returns the exact chance (as a %) of reaching the goal before going broke.
    Money is counted in bets ("units"), because each spin moves it by one bet.
    """
    start_units = money_start // bet
    goal_units = money_goal // bet
    p = red_pockets / total_pockets  # chance of winning one spin

    if start_units == 0:
        # Already broke: you can never win. (The formula also gives 0, but as
        # 0 / negative number, which prints as "-0.00%".)
        return 0.0

    if red_pockets * 2 == total_pockets:
        # Fair wheel (p = 1/2): r would be 1 and the formula below would be 0/0.
        return start_units / goal_units * 100

    # q = p / (1 - p) is below 1 on an unfair wheel, so q ** n shrinks towards 0
    # instead of growing past the largest float (which raised OverflowError for
    # big goals like $10,000 with $1 bets). Same formula as (1 - r**s) / (1 - r**g)
    # with r = 1 / q, just multiplied top and bottom by q ** goal.
    q = p / (1 - p)
    return (q ** (goal_units - start_units) - q ** goal_units) / (1 - q ** goal_units) * 100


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


def get_bet(money_start, money_goal):
    """
    Asks for the bet until both the starting money and the goal are multiples of it.
    """
    while True:
        bet = get_int_input("How much would you like to bet on each spin: ", 1)

        if money_start % bet == 0 and money_goal % bet == 0:
            return bet

        print(
            f"Each spin wins or loses exactly ${bet}, so your money moves in steps of ${bet}.\n"
            f"Starting at ${money_start}, you could never land exactly on $0 or ${money_goal}.\n"
            f"Pick a bet that divides both amounts evenly (a $1 bet always works)."
        )


def plot_convergence(estimated_probabilities, theoretical, money_start, money_goal,
                     bet, wheel_name, show_plot):
    """
    Plots the running win % against the exact answer
    and saves the graph to images/gamblers_ruin_convergence.png.
    """
    game_numbers = range(1, len(estimated_probabilities) + 1)

    plt.figure(figsize=(10, 6))

    plt.plot(
        game_numbers,
        estimated_probabilities,
        color="royalblue",
        label="Estimated win probability"
    )

    plt.axhline(
        y=theoretical,
        color="red",
        linestyle="--",
        label=f"Exact win probability: {theoretical:.2f}%"
    )

    plt.xlabel("Number of completed games")
    plt.ylabel("Win probability (%)")
    plt.title(
        f"Gambler's Ruin on a {wheel_name} Wheel: "
        f"Start ${money_start}, Goal ${money_goal}, Bet ${bet}"
    )
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    os.makedirs("images", exist_ok=True)
    save_path = "images/gamblers_ruin_convergence.png"
    plt.savefig(save_path)
    if show_plot:
        plt.show()
    plt.close()

    print()
    print(f"Convergence plot saved to {save_path}")


def main():
    print("This is a Gambler's Ruin Roulette Simulation")
    print("You start with some money and bet the same amount on red every spin.")
    print("Red pays even money, so each spin you win or lose exactly one bet.")
    print("You keep playing until you reach your goal or go broke.\n")

    money_start = get_int_input("How much money would you like to start with: ", 0)

    while True:
        money_goal = get_int_input("How much money would you like to have in the end: ", 1)
        if money_goal > money_start:
            break
        print(
            f"The goal must be more than your starting money (${money_start}), "
            f"otherwise you have already reached it before the first spin."
        )

    bet = get_bet(money_start, money_goal)

    print("\nWheels:")
    for number, (name, red_pockets, total_pockets) in WHEELS.items():
        print(f"  {number}. {name:<8} - red is {red_pockets}/{total_pockets} "
              f"({red_pockets / total_pockets * 100:.2f}%)")
    wheel_number = get_int_input("Choose a wheel (1-3): ", 1, 3)
    wheel_name, red_pockets, total_pockets = WHEELS[wheel_number]

    run_amount = get_int_input("How many games would you like to simulate: ", 1)

    play_sample_game(money_start, money_goal, bet, total_pockets)

    win_count, loss_count, total_spins, history = monte_carlo(
        money_start, money_goal, bet, total_pockets, run_amount
    )

    estimated = estimated_probability(win_count, run_amount)
    theoretical = theoretical_probability(money_start, money_goal, bet, red_pockets, total_pockets)
    absolute_error = abs(estimated - theoretical)
    average_spins = total_spins / run_amount

    print(f"\nResults from {run_amount} games on the {wheel_name} wheel:")
    print(f"You won {win_count} times")
    print(f"You lost {loss_count} times")
    print(f"Average number of spins per game: {average_spins:.2f}")

    print("\nBased on the simulation,")
    print(f"The probability of a win is {estimated:.2f}%")

    print("\nMathematically,")
    print(f"The probability of a win is {theoretical:.2f}%")
    print(f"Absolute error: {absolute_error:.2f} percentage points")

    print()
    show_plot = get_yes_no("Show the plot? (y/n): ")
    plot_convergence(history, theoretical, money_start, money_goal,
                     bet, wheel_name, show_plot)


if __name__ == "__main__":
    main()
