"""EXPLAINED VERSION of main.py — Every single line has a plain-English comment!

Use this file to study or prepare for a presentation/viva.
You can even run it directly:
  python explained/main_explained.py
"""

# Import the table-printing and chart-drawing functions from charts_explained.py.
from charts_explained import (
    draw_comparison_charts,   # Draws the 2-panel comparison PNG (Wait/TAT + Overhead curve)
    draw_gantt_chart,         # Draws the color-coded Gantt chart PNG
    print_comparison_table,   # Prints the side-by-side comparison table in the terminal
    print_gantt_text,         # Prints each algorithm's text Gantt timeline in the terminal
    print_overhead_table,     # Prints the CS = 0, 1, 2 overhead impact table in the terminal
)
# Import the list of 6 algorithm names and the simulate() function from scheduler_explained.py.
from scheduler_explained import ALGORITHMS, simulate

# --- Simulation Settings (change these values to run different experiments!) ---
TIME_QUANTUM = 4   # Maximum CPU ticks a process gets per turn in Round-Robin
CS_OVERHEAD = 1    # Context-switch cost in CPU ticks (try 0, 1, or 2)

# Sample workload: 5 processes with different arrival times, burst lengths, and priorities.
PROCESSES = [
    {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},  # Arrives at t=0, needs 8 ticks, priority 2
    {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},  # Arrives at t=1, needs 4 ticks, priority 3 (lowest)
    {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},  # Arrives at t=2, needs 9 ticks, priority 1
    {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},  # Arrives at t=3, needs 5 ticks, priority 2
    {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},  # Arrives at t=4, needs 2 ticks, priority 0 (highest!)
]


# Main function that coordinates running all simulations and printing/saving outputs.
def main():
    # STEP 1: Create an empty list and run all 6 scheduling algorithms on PROCESSES.
    results = []
    for algo in ALGORITHMS:
        # Simulate one algorithm and append its result dictionary to `results`.
        results.append(simulate(PROCESSES, algo, TIME_QUANTUM, CS_OVERHEAD))

    # STEP 2: Display the text Gantt timelines and the comparison table in the terminal.
    print_gantt_text(results)
    print_comparison_table(results)

    # STEP 3: Sweep context-switch overhead across CS = 0, 1, and 2 ticks to measure its impact.
    sweep_results = []
    for cs in (0, 1, 2):
        for algo in ALGORITHMS:
            # Simulate every algorithm at this CS overhead level and save the result.
            sweep_results.append(simulate(PROCESSES, algo, TIME_QUANTUM, cs))
    # Print the overhead sweep table in the terminal.
    print_overhead_table(sweep_results)

    # STEP 4: Generate and save both visual PNG charts in the current folder.
    draw_gantt_chart(results, filename="gantt_chart.png")
    draw_comparison_charts(results, sweep_results, filename="comparison_charts.png")


# Standard Python guard: only run main() when this file is executed directly (not when imported).
if __name__ == "__main__":
    main()
