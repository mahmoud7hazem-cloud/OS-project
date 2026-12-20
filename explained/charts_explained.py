"""EXPLAINED VERSION of charts.py — Every single line has a plain-English comment!

Use this file to study or prepare for a presentation/viva.
It is 100% identical in logic to ../charts.py.
"""

import matplotlib               # Main Python plotting library
matplotlib.use("Agg")           # Use non-window backend so charts work cleanly everywhere
import matplotlib.pyplot as plt # Standard plotting interface (figures, axes, barh, savefig)
import pandas as pd             # Turns lists of result dicts into clean tables (DataFrames)
import seaborn as sns           # High-level styling & charting built on top of matplotlib
from tabulate import tabulate   # Formats DataFrames into neat rounded terminal tables

# Apply seaborn's clean whitegrid theme and soft color palette to every chart automatically.
sns.set_theme(style="whitegrid", palette="Set2")

# Color palette used to automatically color any number of processes (P1, P2, P3, ...).
PALETTE = ["#3b82f6", "#10b981", "#8b5cf6", "#f97316", "#06b6d4", "#ec4899", "#eab308", "#14b8a6"]


# Helper that assigns one unique color to every process ID found in the results.
def _get_colors(results):
    # Collect every unique process name (skipping CS and IDLE).
    pids = []
    for r in results:
        for label, _, _ in r["timeline"]:
            if label not in ("CS", "IDLE") and label not in pids:
                pids.append(label)
    # Always use yellow/amber for Context Switches and light gray for CPU Idle.
    colors = {"CS": "#fbbf24", "IDLE": "#cbd5e1"}
    # Give each process a distinct color from PALETTE (wrapping around if > 8 processes).
    for i, pid in enumerate(pids):
        colors[pid] = PALETTE[i % len(PALETTE)]
    return colors


# Prints each algorithm's Gantt timeline as plain text in the terminal.
def print_gantt_text(results):
    for r in results:
        line = ""
        for label, start, end in r["timeline"]:
            line += f"| {label}({start}-{end}) "
        print(f"\n{r['name']}:\n{line}|")


# Prints a side-by-side comparison table of all algorithms in the terminal.
def print_comparison_table(results):
    print("\n=== Algorithm Comparison ===")
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


# Prints how increasing Context-Switch Overhead (0, 1, 2) affects every algorithm.
def print_overhead_table(sweep_results):
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


# Draws a color-coded Gantt chart. If filename is None, returns the figure for Streamlit GUI!
def draw_gantt_chart(results, filename="gantt_chart.png"):
    # Get one color per PID plus CS and IDLE.
    colors = _get_colors(results)
    # Create a figure sized automatically based on how many algorithms are selected.
    fig, ax = plt.subplots(figsize=(12, max(3.2, len(results) * 0.8)))

    # Draw horizontal bars for every (label, start, end) block on each algorithm row.
    for row, res in enumerate(results):
        for label, start, end in res["timeline"]:
            dur = end - start
            ax.barh(row, dur, left=start, height=0.55, color=colors[label], edgecolor="white")
            text_color = "black" if label in ("CS", "IDLE") else "white"
            ax.text(start + dur / 2, row, label, ha="center", va="center", color=text_color, fontsize=8, fontweight="bold")

    # Label the Y-axis with algorithm names and flip so the first algorithm sits at the top.
    ax.set_yticks(range(len(results)))
    ax.set_yticklabels([r["name"] for r in results], fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Time (CPU Ticks)")
    ax.set_title(f"CPU Process Scheduling — Gantt Chart (CS Overhead = {results[0]['cs_overhead']})", fontweight="bold")
    sns.despine()
    plt.tight_layout()

    # If called from Streamlit (`filename=None`), return the figure object to display in the GUI.
    if filename is None:
        return fig

    # Otherwise save as PNG and close to free memory.
    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"\nSaved Gantt chart to: {filename}")
    return None


# Draws a 2-panel comparison image: (Left) Wait vs Turnaround bars, (Right) CS Overhead curve.
def draw_comparison_charts(results, sweep_results, filename="comparison_charts.png"):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    # --- LEFT CHART: Waiting Time vs. Turnaround Time ---
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat"]]
    df = df.melt(id_vars="name", var_name="Metric", value_name="Ticks")
    df["Metric"] = df["Metric"].replace({"avg_wait": "Avg Waiting", "avg_tat": "Avg Turnaround"})

    sns.barplot(data=df, x="Ticks", y="name", hue="Metric", palette=["#3b82f6", "#8b5cf6"], ax=ax1)
    # Automatically scale X-axis width so the legend always has clean breathing room.
    max_tick = max(df["Ticks"]) if len(df) > 0 else 10
    ax1.set_xlim(0, max(10, max_tick * 1.3))
    ax1.legend(loc="center right")
    ax1.set_title("Waiting vs. Turnaround Time (Lower is Better)", fontweight="bold")
    ax1.set_xlabel("Time (CPU Ticks)")
    ax1.set_ylabel("")

    # --- RIGHT CHART: CPU Utilization vs. Context-Switch Overhead ---
    sweep_df = pd.DataFrame(sweep_results)
    sns.lineplot(data=sweep_df, x="cs_overhead", y="cpu_util", hue="name", marker="o", linewidth=2.5, ax=ax2)
    ax2.set_xticks([0, 1, 2])
    # Automatically scale Y-axis bottom so lines stay well-framed even at high CS costs.
    ax2.set_ylim(max(0, min(sweep_df["cpu_util"]) - 15), 105)
    ax2.set_title("Impact of Context-Switch Overhead", fontweight="bold")
    ax2.set_xlabel("Context-Switch Overhead (Ticks)")
    ax2.set_ylabel("CPU Utilization (%)")
    ax2.legend(title="Algorithm")

    sns.despine()
    plt.tight_layout()

    # If called from Streamlit (`filename=None`), return the figure to display in the GUI.
    if filename is None:
        return fig

    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"Saved comparison charts to: {filename}")
    return None
