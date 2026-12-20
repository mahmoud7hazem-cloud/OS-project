"""Tables and Gantt Chart Visualization using `tabulate` and `matplotlib`."""

import matplotlib
matplotlib.use("Agg")  # Allows saving charts cleanly even without a GUI window
import matplotlib.pyplot as plt
from tabulate import tabulate

COLORS = ["#2563eb", "#16a34a", "#9333ea", "#ea580c", "#0891b2", "#db2777", "#ca8a04"]


def print_gantt_text(result):
    """Print a simple, easy-to-read Gantt timeline in the terminal."""
    print(f"\n{result['name']} (CS overhead={result['cs_overhead']}, switches={result['context_switches']}):")
    blocks = [f" {label} ({start}-{end}) " for label, start, end in result["timeline"]]
    print("|" + "|".join(blocks) + "|")


def print_process_table(result):
    """Print per-process Waiting, Turnaround, and Response times."""
    headers = ["PID", "Arrival", "Burst", "Priority", "Start", "Finish", "Waiting", "Turnaround", "Response"]
    rows = [
        [p["pid"], p["arrival"], p["burst"], p["priority"], p["start"], p["finish"], p["waiting"], p["turnaround"], p["response"]]
        for p in result["processes"]
    ]
    print(tabulate(rows, headers=headers, tablefmt="grid"))
    print(
        f"Avg Wait: {result['avg_waiting']:.2f} | Avg Turnaround: {result['avg_turnaround']:.2f} | "
        f"Avg Response: {result['avg_response']:.2f} | CPU Util: {result['cpu_utilization']:.1f}%"
    )


def print_comparison_table(results):
    """Print a side-by-side comparison table across all scheduling algorithms."""
    print("\n=== Algorithm Comparison ===")
    headers = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Overhead %"]
    rows = [
        [
            r["name"],
            f"{r['avg_waiting']:.2f}",
            f"{r['avg_turnaround']:.2f}",
            f"{r['avg_response']:.2f}",
            r["makespan"],
            f"{r['cpu_utilization']:.1f}%",
            r["context_switches"],
            f"{r['overhead_pct']:.1f}%",
        ]
        for r in results
    ]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def print_overhead_table(sweep_results):
    """Print how increasing context-switch overhead affects every algorithm."""
    print("\n=== Context-Switch Overhead Impact ===")
    headers = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %", "CS Overhead %"]
    rows = [
        [
            r["name"],
            r["cs_overhead"],
            r["context_switches"],
            r["makespan"],
            f"{r['avg_waiting']:.2f}",
            f"{r['cpu_utilization']:.1f}%",
            f"{r['overhead_pct']:.1f}%",
        ]
        for r in sweep_results
    ]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def save_gantt_chart(results, filename="gantt_chart.png"):
    """Draw and save a color-coded Gantt chart for all algorithms using matplotlib."""
    # Assign one color per process ID
    pids = [p["pid"] for p in results[0]["processes"]]
    color_map = {pid: COLORS[i % len(COLORS)] for i, pid in enumerate(pids)}
    color_map["CS"] = "#f59e0b"     # Amber for context switches
    color_map["IDLE"] = "#cbd5e1"   # Light gray for CPU idle

    fig, ax = plt.subplots(figsize=(12, 5))

    for row_index, result in enumerate(results):
        for label, start, end in result["timeline"]:
            duration = end - start
            bar_color = color_map.get(label, "#2563eb")
            ax.barh(row_index, duration, left=start, height=0.55, color=bar_color, edgecolor="white")
            # Show label inside the bar if it fits nicely
            if duration >= 1:
                text_color = "#111111" if label in ("CS", "IDLE") else "white"
                ax.text(
                    start + duration / 2,
                    row_index,
                    label,
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=8,
                    fontweight="bold",
                )

    ax.set_yticks(range(len(results)))
    ax.set_yticklabels([r["name"] for r in results])
    ax.invert_yaxis()  # First algorithm at the top
    ax.set_xlabel("Time (CPU ticks)")
    ax.set_title(f"CPU Process Scheduling — Gantt Chart (CS Overhead = {results[0]['cs_overhead']})")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"\nSaved Gantt chart image to: {filename}")


def save_overhead_chart(sweep_results, filename="overhead_impact.png"):
    """Plot CPU Utilization vs. Context-Switch Overhead for every algorithm."""
    fig, ax = plt.subplots(figsize=(9, 5))

    # Group points by algorithm name
    algorithm_names = []
    for r in sweep_results:
        if r["name"] not in algorithm_names:
            algorithm_names.append(r["name"])

    for i, name in enumerate(algorithm_names):
        points = [r for r in sweep_results if r["name"] == name]
        cs_costs = [p["cs_overhead"] for p in points]
        cpu_utils = [p["cpu_utilization"] for p in points]
        ax.plot(cs_costs, cpu_utils, marker="o", linewidth=2, label=name, color=COLORS[i % len(COLORS)])

    ax.set_xlabel("Context-Switch Overhead (ticks)")
    ax.set_ylabel("CPU Utilization (%)")
    ax.set_title("Impact of Context-Switch Overhead on CPU Utilization")
    ax.set_xticks(sorted(set(r["cs_overhead"] for r in sweep_results)))
    ax.set_ylim(0, 105)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()

    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"Saved overhead impact chart to: {filename}")
