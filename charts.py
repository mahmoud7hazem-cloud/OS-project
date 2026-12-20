"""Clean Terminal Tables (`tabulate`) and Modern Charts (`matplotlib`)."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from tabulate import tabulate

PALETTE = ["#3b82f6", "#10b981", "#8b5cf6", "#f97316", "#06b6d4", "#ec4899", "#eab308"]


def _style_axis(ax):
    """Apply a clean, modern look to any matplotlib chart."""
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors="#334155", labelsize=9)
    ax.grid(axis="x", linestyle="--", color="#e2e8f0", zorder=0)


def print_gantt_text(results):
    """Print each algorithm's Gantt timeline in the terminal."""
    for r in results:
        blocks = [f" {lbl}({s}-{e}) " for lbl, s, e in r["timeline"]]
        print(f"\n{r['name']}:\n|" + "|".join(blocks) + "|")


def print_comparison_table(results):
    """Print a sleek side-by-side comparison table."""
    print("\n=== Algorithm Comparison ===")
    headers = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util", "Switches", "CS Ov%"]
    rows = [
        [r["name"], f"{r['avg_wait']:.2f}", f"{r['avg_tat']:.2f}", f"{r['avg_resp']:.2f}",
         r["makespan"], f"{r['cpu_util']:.1f}%", r["switches"], f"{r['cs_pct']:.1f}%"]
        for r in results
    ]
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


def print_overhead_table(sweep_results):
    """Print how increasing context-switch overhead affects performance."""
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    headers = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util"]
    rows = [
        [r["name"], r["cs_overhead"], r["switches"], r["makespan"], f"{r['avg_wait']:.2f}", f"{r['cpu_util']:.1f}%"]
        for r in sweep_results
    ]
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


def draw_gantt_chart(results, filename="gantt_chart.png"):
    """Save a modern, color-coded Gantt chart with legend and summary stats."""
    # Automatically assign one color per unique process ID
    pids = sorted({lbl for r in results for lbl, _, _ in r["timeline"] if lbl not in ("CS", "IDLE")})
    colors = {pid: PALETTE[i % len(PALETTE)] for i, pid in enumerate(pids)}

    fig, ax = plt.subplots(figsize=(13, 5.2), facecolor="#f8fafc")
    _style_axis(ax)

    max_time = max(r["makespan"] for r in results)
    for row, res in enumerate(results):
        for label, start, end in res["timeline"]:
            dur = end - start
            if label == "CS":
                ax.barh(row, dur, left=start, height=0.56, color="#fde68a", edgecolor="#d97706", hatch="///", linewidth=1, zorder=3)
                ax.text(start + dur / 2, row, "CS", ha="center", va="center", color="#78350f", fontsize=7.5, fontweight="bold", zorder=4)
            elif label == "IDLE":
                ax.barh(row, dur, left=start, height=0.56, color="#e2e8f0", edgecolor="#94a3b8", hatch="...", linewidth=1, zorder=3)
            else:
                ax.barh(row, dur, left=start, height=0.56, color=colors[label], edgecolor="white", linewidth=1.4, zorder=3)
                ax.text(start + dur / 2, row, label, ha="center", va="center", color="white", fontsize=8.5, fontweight="bold", zorder=4)

        # Clean summary badge on the right of each row
        summary = f"Wait {res['avg_wait']:.1f}  |  Util {res['cpu_util']:.0f}%  |  CS {res['switches']}"
        ax.text(max_time + 1.0, row, summary, va="center", ha="left", fontsize=8.5, color="#475569")

    ax.set_xlim(0, max_time + 10.5)
    ax.set_xticks(range(0, max_time + 1, 5))
    ax.set_yticks(range(len(results)))
    ax.set_yticklabels([r["name"] for r in results], fontsize=9.5, fontweight="bold", color="#0f172a")
    ax.invert_yaxis()
    ax.set_xlabel("Time (CPU Ticks)", fontsize=10, fontweight="bold", color="#334155", labelpad=8)
    ax.set_title(f"CPU Process Scheduling — Gantt Chart  (CS Overhead = {results[0]['cs_overhead']} tick)",
                 fontsize=13, fontweight="bold", color="#0f172a", pad=32)

    # Top legend
    legend_items = [mpatches.Patch(color=colors[pid], label=pid) for pid in pids]
    legend_items.append(mpatches.Patch(facecolor="#fde68a", edgecolor="#d97706", hatch="///", label="Context Switch (CS)"))
    ax.legend(handles=legend_items, loc="upper center", bbox_to_anchor=(0.45, 1.10),
              ncol=len(legend_items), frameon=False, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(filename, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"\nSaved Gantt chart to: {filename}")


def draw_comparison_charts(results, sweep_results, filename="comparison_charts.png"):
    """Save a 2-panel visual report: Avg Wait/TAT bars + CS Overhead curve."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0), facecolor="#f8fafc")
    _style_axis(ax1)
    _style_axis(ax2)

    # --- Panel 1: Avg Waiting Time vs. Avg Turnaround Time ---
    names = [r["name"] for r in results]
    waits = [r["avg_wait"] for r in results]
    tats = [r["avg_tat"] for r in results]
    y = range(len(names))

    b1 = ax1.barh([i - 0.18 for i in y], waits, height=0.34, color="#3b82f6", label="Avg Waiting", zorder=3)
    b2 = ax1.barh([i + 0.18 for i in y], tats, height=0.34, color="#8b5cf6", label="Avg Turnaround", zorder=3)
    ax1.bar_label(b1, fmt="%.1f", padding=4, fontsize=8, color="#1e3a8a")
    ax1.bar_label(b2, fmt="%.1f", padding=4, fontsize=8, color="#4c1d95")

    ax1.set_yticks(list(y))
    ax1.set_yticklabels(names, fontsize=9, fontweight="bold", color="#0f172a")
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(tats) * 1.18)
    ax1.set_xlabel("Time (CPU Ticks)", fontsize=9.5, fontweight="bold", color="#334155")
    ax1.set_title("Waiting vs. Turnaround Time (Lower is Better)", fontsize=11, fontweight="bold", color="#0f172a", pad=26)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=2)

    # --- Panel 2: CPU Utilization vs. Context-Switch Overhead ---
    ax2.grid(axis="y", linestyle="--", color="#e2e8f0", zorder=0)
    algo_names = list(dict.fromkeys(r["name"] for r in sweep_results))
    cs_ticks = sorted({r["cs_overhead"] for r in sweep_results})

    for i, name in enumerate(algo_names):
        pts = [r for r in sweep_results if r["name"] == name]
        ax2.plot([p["cs_overhead"] for p in pts], [p["cpu_util"] for p in pts],
                 marker="o", linewidth=2.2, markersize=6, color=PALETTE[i % len(PALETTE)], label=name, zorder=3)

    ax2.set_xticks(cs_ticks)
    ax2.set_ylim(50, 105)
    ax2.set_xlabel("Context-Switch Overhead (Ticks)", fontsize=9.5, fontweight="bold", color="#334155")
    ax2.set_ylabel("CPU Utilization (%)", fontsize=9.5, fontweight="bold", color="#334155")
    ax2.set_title("Impact of Context-Switch Overhead", fontsize=11, fontweight="bold", color="#0f172a", pad=10)
    ax2.legend(frameon=False, fontsize=8.5, loc="lower left")

    plt.tight_layout(pad=2.0)
    plt.savefig(filename, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved comparison charts to: {filename}")
