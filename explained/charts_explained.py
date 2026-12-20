"""EXPLAINED VERSION of charts.py — Every line has a plain-English comment!

Use this file to study or prepare for a presentation/viva.
It is 100% identical in logic to ../charts.py.
"""

import matplotlib               # Main Python plotting library
matplotlib.use("Agg")           # Use non-window backend so charts render cleanly in Streamlit
import matplotlib.pyplot as plt # Standard plotting interface (figures, axes, barh)
import pandas as pd             # Turns lists of result dicts into DataFrames for seaborn
import seaborn as sns           # High-level styling & charting built on top of matplotlib

# Apply seaborn's clean whitegrid theme and soft color palette to every chart automatically.
sns.set_theme(style="whitegrid", palette="Set2")

# Distinct colors assigned automatically to processes (P1, P2, P3, ...).
PALETTE = ["#3b82f6", "#10b981", "#8b5cf6", "#f97316", "#06b6d4", "#ec4899", "#eab308", "#14b8a6"]


# Helper that assigns one unique color to every process ID, plus CS (amber) and IDLE (gray).
def _get_colors(results):
    pids = []
    for r in results:
        for label, _, _ in r["timeline"]:
            if label not in ("CS", "IDLE") and label not in pids:
                pids.append(label)
    colors = {"CS": "#fbbf24", "IDLE": "#cbd5e1"}
    for i, pid in enumerate(pids):
        colors[pid] = PALETTE[i % len(PALETTE)]
    return colors


# Draws and returns a color-coded Gantt chart figure for Streamlit.
def draw_gantt_chart(results):
    colors = _get_colors(results)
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
    return fig


# Draws and returns a 2-panel comparison figure: (Left) Wait vs TAT bars, (Right) CS Overhead curve.
def draw_comparison_charts(results, sweep_results):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    # --- LEFT CHART: Waiting Time vs. Turnaround Time ---
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat"]].melt(
        id_vars="name", var_name="Metric", value_name="Ticks"
    )
    df["Metric"] = df["Metric"].replace({"avg_wait": "Avg Waiting", "avg_tat": "Avg Turnaround"})

    sns.barplot(data=df, x="Ticks", y="name", hue="Metric", palette=["#3b82f6", "#8b5cf6"], ax=ax1)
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
    ax2.set_ylim(max(0, min(sweep_df["cpu_util"]) - 15), 105)
    ax2.set_title("Impact of Context-Switch Overhead", fontweight="bold")
    ax2.set_xlabel("Context-Switch Overhead (Ticks)")
    ax2.set_ylabel("CPU Utilization (%)")
    ax2.legend(title="Algorithm")

    sns.despine()
    plt.tight_layout()
    return fig
