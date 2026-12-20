"""Easy, Good-Looking Tables & Charts using `pandas`, `seaborn`, and `tabulate`."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from tabulate import tabulate

# One line makes all charts look clean and modern automatically
sns.set_theme(style="whitegrid", palette="Set2")

PALETTE = ["#3b82f6", "#10b981", "#8b5cf6", "#f97316", "#06b6d4", "#ec4899", "#eab308", "#14b8a6"]


def _get_colors(results):
    """Assign one distinct color to each process ID, plus CS and IDLE colors."""
    pids = []
    for r in results:
        for label, _, _ in r["timeline"]:
            if label not in ("CS", "IDLE") and label not in pids:
                pids.append(label)
    colors = {"CS": "#fbbf24", "IDLE": "#cbd5e1"}
    for i, pid in enumerate(pids):
        colors[pid] = PALETTE[i % len(PALETTE)]
    return colors


def print_gantt_text(results):
    """Print each algorithm's Gantt timeline in the terminal."""
    for r in results:
        line = ""
        for label, start, end in r["timeline"]:
            line += f"| {label}({start}-{end}) "
        print(f"\n{r['name']}:\n{line}|")


def print_comparison_table(results):
    """Print a clean comparison table using pandas + tabulate."""
    print("\n=== Algorithm Comparison ===")
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


def print_overhead_table(sweep_results):
    """Print how increasing context-switch overhead affects performance."""
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


def draw_gantt_chart(results, filename="gantt_chart.png"):
    """Draw a color-coded Gantt chart. Saves to PNG if filename is given, else returns fig."""
    colors = _get_colors(results)
    fig, ax = plt.subplots(figsize=(12, max(3.2, len(results) * 0.8)))

    for row, res in enumerate(results):
        for label, start, end in res["timeline"]:
            dur = end - start
            ax.barh(row, dur, left=start, height=0.55, color=colors[label], edgecolor="white")
            text_color = "black" if label in ("CS", "IDLE") else "white"
            ax.text(start + dur / 2, row, label, ha="center", va="center", color=text_color, fontsize=8, fontweight="bold")

    ax.set_yticks(range(len(results)))
    ax.set_yticklabels([r["name"] for r in results], fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Time (CPU Ticks)")
    ax.set_title(f"CPU Process Scheduling — Gantt Chart (CS Overhead = {results[0]['cs_overhead']})", fontweight="bold")
    sns.despine()
    plt.tight_layout()

    if filename is None:
        return fig

    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"\nSaved Gantt chart to: {filename}")
    return None


def draw_comparison_charts(results, sweep_results, filename="comparison_charts.png"):
    """Draw 2 charts with seaborn: Avg Wait/TAT bars + CS Overhead lines."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    # Chart 1: Waiting vs. Turnaround Time
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat"]]
    df = df.melt(id_vars="name", var_name="Metric", value_name="Ticks")
    df["Metric"] = df["Metric"].replace({"avg_wait": "Avg Waiting", "avg_tat": "Avg Turnaround"})

    sns.barplot(data=df, x="Ticks", y="name", hue="Metric", palette=["#3b82f6", "#8b5cf6"], ax=ax1)
    max_tick = max(df["Ticks"]) if len(df) > 0 else 10
    ax1.set_xlim(0, max(10, max_tick * 1.3))
    ax1.legend(loc="center right")
    ax1.set_title("Waiting vs. Turnaround Time (Lower is Better)", fontweight="bold")
    ax1.set_xlabel("Time (CPU Ticks)")
    ax1.set_ylabel("")

    # Chart 2: CPU Utilization vs. Context-Switch Overhead
    sweep_df = pd.DataFrame(sweep_results)
    sns.lineplot(data=sweep_df, x="cs_overhead", y="cpu_util", hue="name", marker="o", linewidth=2.5, ax=ax2)
    ax2.set_xticks([0, 1, 2])
    ax2.set_ylim(max(0, min(sweep_df["cpu_util"]) - 15), 105)
    ax2.set_title("Impact of Context-Switch Overhead", fontweight="bold")
    ax2.set_xlabel("Context-Switch Overhead (Ticks)")
    ax2.set_ylabel("CPU Utilization (%)")
    ax2.legend(title="Algorithm")

    sns.despine()
    plt.tight_layout()

    if filename is None:
        return fig

    plt.savefig(filename, dpi=150)
    plt.close(fig)
    print(f"Saved comparison charts to: {filename}")
    return None
