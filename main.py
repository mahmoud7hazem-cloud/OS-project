"""Main script to run and compare CPU scheduling algorithms.

Edit the settings or process list below and run:
    python3 main.py
"""

from algorithms import (
    Process,
    fcfs,
    priority_non_preemptive,
    priority_preemptive,
    round_robin,
    sjf_non_preemptive,
    sjf_preemptive,
)
from visualize import (
    print_comparison_table,
    print_gantt_text,
    print_overhead_table,
    print_process_table,
    save_gantt_chart,
    save_overhead_chart,
)

# --- Simulation Settings (change these to experiment!) ---
TIME_QUANTUM = 4
CS_OVERHEAD = 1  # Try 0, 1, or 2 ticks


def get_sample_processes():
    """Define the sample processes (lower priority number = higher priority)."""
    return [
        Process(pid="P1", arrival=0, burst=8, priority=2),
        Process(pid="P2", arrival=1, burst=4, priority=3),
        Process(pid="P3", arrival=2, burst=9, priority=1),
        Process(pid="P4", arrival=3, burst=5, priority=2),
        Process(pid="P5", arrival=4, burst=2, priority=0),
    ]


def run_all_algorithms(processes, quantum, cs_overhead):
    """Run all 6 scheduling algorithms on the same processes."""
    return [
        fcfs(processes, cs_overhead=cs_overhead),
        sjf_non_preemptive(processes, cs_overhead=cs_overhead),
        sjf_preemptive(processes, cs_overhead=cs_overhead),
        priority_non_preemptive(processes, cs_overhead=cs_overhead),
        priority_preemptive(processes, cs_overhead=cs_overhead),
        round_robin(processes, quantum=quantum, cs_overhead=cs_overhead),
    ]


def main():
    processes = get_sample_processes()

    print("=== CPU Process Scheduling Simulation ===")
    print(f"Processes: {len(processes)} | Round-Robin Quantum: {TIME_QUANTUM} | CS Overhead: {CS_OVERHEAD} tick(s)")

    # 1. Run all algorithms and print each Gantt timeline + process table
    results = run_all_algorithms(processes, TIME_QUANTUM, CS_OVERHEAD)
    for res in results:
        print_gantt_text(res)
        print_process_table(res)

    # 2. Print side-by-side comparison table
    print_comparison_table(results)

    # 3. Analyze how increasing context-switch overhead (0, 1, 2) affects performance
    sweep_results = []
    for cs in [0, 1, 2]:
        sweep_results.extend(run_all_algorithms(processes, TIME_QUANTUM, cs))
    print_overhead_table(sweep_results)

    # 4. Save visual charts (PNG images) using matplotlib
    save_gantt_chart(results, filename="gantt_chart.png")
    save_overhead_chart(sweep_results, filename="overhead_impact.png")


if __name__ == "__main__":
    main()
