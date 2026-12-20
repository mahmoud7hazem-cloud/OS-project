"""EXPLAINED VERSION of charts.py — Every single line has a plain-English comment!

Use this file to study or prepare for a presentation/viva.
It is 100% identical in logic to ../charts.py.
"""

import matplotlib               # Main Python plotting library
matplotlib.use("Agg")           # Use non-window backend so charts save cleanly to PNG on any OS
import matplotlib.pyplot as plt # Standard plotting interface (figures, axes, barh, savefig)
import pandas as pd             # Turns lists of result dicts into clean tables (DataFrames)
import seaborn as sns           # High-level styling & charting built on top of matplotlib
from tabulate import tabulate   # Formats DataFrames into neat rounded terminal tables

# Apply seaborn's clean whitegrid theme and soft color palette to every chart automatically.
sns.set_theme(style="whitegrid", palette="Set2")

# Fixed color dictionary so each process keeps the same color across all Gantt rows.
COLORS = {
    "P1": "#3b82f6",  # Blue for P1
    "P2": "#10b981",  # Green for P2
    "P3": "#8b5cf6",  # Purple for P3
    "P4": "#f97316",  # Orange for P4
    "P5": "#06b6d4",  # Cyan for P5
    "CS": "#fbbf24",  # Amber/Yellow for Context Switch blocks
    "IDLE": "#cbd5e1",# Light gray for CPU Idle blocks
}


# Prints each algorithm's Gantt timeline as plain text in the terminal.
def print_gantt_text(results):
    # Loop over each algorithm's result dictionary.
    for r in results:
        # Start an empty string to build the timeline row.
        line = ""
        # Loop over every (label, start, end) block in that algorithm's timeline.
        for label, start, end in r["timeline"]:
            # Append a formatted block like "| P1(0-8) ".
            line += f"| {label}({start}-{end}) "
        # Print the algorithm name followed by the complete timeline with a closing "|".
        print(f"\n{r['name']}:\n{line}|")


# Prints a side-by-side comparison table of all algorithms in the terminal.
def print_comparison_table(results):
    # Print a section title.
    print("\n=== Algorithm Comparison ===")
    # Convert `results` into a pandas DataFrame and keep only the 8 metric columns we want.
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    # Rename the column headers to nice human-readable titles.
    df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    # Print the DataFrame as a rounded box table without pandas row numbers (0, 1, 2...).
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


# Prints how increasing Context-Switch Overhead (0, 1, 2) affects every algorithm.
def print_overhead_table(sweep_results):
    # Print a section title.
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    # Convert sweep results into a pandas DataFrame and pick the 6 key columns.
    df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    # Give the columns clean display titles.
    df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    # Print the formatted table in the terminal.
    print(tabulate(df, headers="keys", tablefmt="rounded_outline", showindex=False))


# Draws a horizontal color-coded Gantt chart for all algorithms and saves it as a PNG image.
def draw_gantt_chart(results, filename="gantt_chart.png"):
    # Create a new figure (12 inches wide x 4.8 inches tall) and one plotting area (`ax`).
    fig, ax = plt.subplots(figsize=(12, 4.8))

    # Loop through each algorithm along with its row number (0, 1, 2, ...).
    for row, res in enumerate(results):
        # Loop through every (label, start, end) execution block for this algorithm.
        for label, start, end in res["timeline"]:
            # Calculate how wide (long) this block is in CPU ticks.
            dur = end - start
            # Look up the color for this label (fallback to gray if a new PID like P6 is added).
            color = COLORS.get(label, "#64748b")
            # Draw a horizontal bar on `row`, starting at `start`, with width `dur`.
            ax.barh(row, dur, left=start, height=0.55, color=color, edgecolor="white")
            # Use black text on light CS/IDLE bars and white text on darker process bars.
            text_color = "black" if label in ("CS", "IDLE") else "white"
            # Put the label text right in the center of the bar.
            ax.text(start + dur / 2, row, label, ha="center", va="center", color=text_color, fontsize=8, fontweight="bold")

    # Place one Y-axis tick for each algorithm row (0..len-1).
    ax.set_yticks(range(len(results)))
    # Label each Y-axis tick with the corresponding algorithm name in bold.
    ax.set_yticklabels([r["name"] for r in results], fontweight="bold")
    # Flip the Y-axis so the first algorithm (FCFS) appears at the TOP instead of the bottom.
    ax.invert_yaxis()
    # Add an X-axis label showing time units.
    ax.set_xlabel("Time (CPU Ticks)")
    # Add a bold title showing the context-switch overhead used in this run.
    ax.set_title(f"CPU Process Scheduling — Gantt Chart (CS Overhead = {results[0]['cs_overhead']})", fontweight="bold")
    # Remove the top and right chart borders for a clean modern look.
    sns.despine()

    # Automatically adjust spacing so labels never get cut off.
    plt.tight_layout()
    # Save the finished figure as a crisp 150-DPI PNG image.
    plt.savefig(filename, dpi=150)
    # Close the figure to free memory.
    plt.close(fig)
    # Print a confirmation message showing where the file was saved.
    print(f"\nSaved Gantt chart to: {filename}")


# Draws a 2-panel comparison image: (Left) Wait vs Turnaround bars, (Right) CS Overhead curve.
def draw_comparison_charts(results, sweep_results, filename="comparison_charts.png"):
    # Create 1 row with 2 side-by-side subplots (`ax1` on the left, `ax2` on the right).
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    # --- LEFT CHART: Waiting Time vs. Turnaround Time ---
    # Put algorithm name, avg_wait, and avg_tat into a small DataFrame.
    df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat"]]
    # Reshape ("melt") the table so seaborn can plot Wait & TAT side-by-side using `hue="Metric"`.
    df = df.melt(id_vars="name", var_name="Metric", value_name="Ticks")
    # Rename the raw column keys into nice legend labels.
    df["Metric"] = df["Metric"].replace({"avg_wait": "Avg Waiting", "avg_tat": "Avg Turnaround"})

    # Draw the grouped horizontal bar chart on the left subplot (`ax1`).
    sns.barplot(data=df, x="Ticks", y="name", hue="Metric", palette=["#3b82f6", "#8b5cf6"], ax=ax1)
    # Give extra space on the right side of the X-axis so the legend fits cleanly.
    ax1.set_xlim(0, 29)
    # Place the legend in the open space on the center-right.
    ax1.legend(loc="center right")
    # Set chart title and axis labels.
    ax1.set_title("Waiting vs. Turnaround Time (Lower is Better)", fontweight="bold")
    ax1.set_xlabel("Time (CPU Ticks)")
    ax1.set_ylabel("")  # Hide redundant Y-axis label since algorithm names are self-explanatory

    # --- RIGHT CHART: CPU Utilization vs. Context-Switch Overhead ---
    # Convert the overhead sweep list into a DataFrame.
    sweep_df = pd.DataFrame(sweep_results)
    # Draw one line per algorithm (`hue="name"`) with circular dots at each CS cost.
    sns.lineplot(data=sweep_df, x="cs_overhead", y="cpu_util", hue="name", marker="o", linewidth=2.5, ax=ax2)
    # Show only whole numbers (0, 1, 2) on the X-axis instead of decimals like 0.5.
    ax2.set_xticks([0, 1, 2])
    # Set Y-axis range from 50% to 105% so the drop in CPU utilization is easy to see.
    ax2.set_ylim(50, 105)
    # Set title, axis labels, and legend title.
    ax2.set_title("Impact of Context-Switch Overhead", fontweight="bold")
    ax2.set_xlabel("Context-Switch Overhead (Ticks)")
    ax2.set_ylabel("CPU Utilization (%)")
    ax2.legend(title="Algorithm")

    # Remove top/right borders on both subplots.
    sns.despine()
    # Adjust layout spacing cleanly.
    plt.tight_layout()
    # Save the 2-panel image as a PNG file.
    plt.savefig(filename, dpi=150)
    # Close the figure to free memory.
    plt.close(fig)
    # Confirm where the image was saved.
    print(f"Saved comparison charts to: {filename}")
