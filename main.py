"""Entry point for the CPU Process Scheduling Simulator.

Install & run:
  pip install -r requirements.txt
  python main.py
"""

from charts import (
    draw_comparison_charts,
    draw_gantt_chart,
    print_comparison_table,
    print_gantt_text,
    print_overhead_table,
)
from scheduler import ALGORITHMS, simulate

# --- Settings (edit these freely!) ---
TIME_QUANTUM = 4
CS_OVERHEAD = 1  # Context-switch cost in CPU ticks (try 0, 1, or 2)

PROCESSES = [
    {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},
    {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},
    {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},
    {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},
    {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},  # 0 = highest priority
]


def main():
    # 1. Run all 6 scheduling algorithms
    results = []
    for algo in ALGORITHMS:
        results.append(simulate(PROCESSES, algo, TIME_QUANTUM, CS_OVERHEAD))

    # 2. Show Gantt timelines and comparison table
    print_gantt_text(results)
    print_comparison_table(results)

    # 3. Analyze context-switch overhead impact (CS = 0, 1, 2)
    sweep_results = []
    for cs in (0, 1, 2):
        for algo in ALGORITHMS:
            sweep_results.append(simulate(PROCESSES, algo, TIME_QUANTUM, cs))
    print_overhead_table(sweep_results)

    # 4. Save visual charts
    draw_gantt_chart(results, filename="gantt_chart.png")
    draw_comparison_charts(results, sweep_results, filename="comparison_charts.png")


if __name__ == "__main__":
    main()
