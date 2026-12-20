"""Terminal Tables and Matplotlib Gantt Chart Visualization."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tabulate import tabulate

COLORS = {
    "P1": "#2563eb",
    "P2": "#16a34a",
    "P3": "#9333ea",
    "P4": "#ea580c",
    "P5": "#0891b2",
    "CS": "#f59e0b",
    "IDLE": "#cbd5e1",
}


def print_gantt_text(results):
    """Print each algorithm's Gantt timeline in the terminal."""
    for r in results:
        blocks = [f" {lbl}({s}-{e}) " for lbl, s, e in r["timeline"]]
        print(f"\n{r['name']}:\n|" + "|".join(blocks) + "|")


def print_comparison_table(results):
    """Print a side-by-side comparison table across all algorithms."""
    print("\n=== Algorithm Comparison ===")
    headers = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util", "Switches", "CS Ov%"]
    rows = [
        [
            r["name"],
            f"{r['avg_wait']:.2f}",
            f"{r['avg_tat']:.2f}",
            f"{r['avg_resp']:.2f}",
            r["makespan"],
            f"{r['cpu_util']:.1f}%",
            r["switches"],
            f"{r['cs_pct']:.1f}%",
        ]
        for r in results
    ]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def print_overhead_table(sweep_results):
    """Print how increasing context-switch overhead affects performance."""
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    headers = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util"]
    rows = [
        [r["name"], r["cs_overhead"], r["switches"], r["makespan"], f"{r['avg_wait']:.2f}", f"{r['cpu_util']:.1f}%"]
        for r in sweep_results
    ]
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def draw_gantt_chart(results, filename="gantt_chart.png"):
    """Draw and save a color-coded Gantt chart using matplotlib."""
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for row, res in enumerate(results):
        for label, start, end in res["timeline"]:
            dur = end - start
            ax.barh(row, dur, left=start, height=0.55, color=COLORS.get(label, "#475569"), edgecolor="white")
            text_color = "black" if label in ("CS", "IDLE") else "white"
            ax.text(start + dur / 2, row, label, ha="center", va="center", color=text_color, fontsize=8, fontweight="bold")

    ax.set_yticks(range(len(results)))
    ax.set_yticklabels([r["name"] for r in results])
    ax.invert_yaxis()
    ax.set_xlabel("Time (CPU ticks)")
    ax.set_title(f"CPU Scheduling Gantt Chart (CS Overhead = {results[0]['cs_overhead']})")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"\nSaved visual Gantt chart to: {filename}")
