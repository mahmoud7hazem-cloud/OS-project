"""Simple CPU Process Scheduling Simulator.

Algorithms:
  - FCFS                  (Non-Preemptive)
  - SJF                   (Non-Preemptive)
  - SRTF                  (Preemptive SJF)
  - Priority              (Non-Preemptive, lower number = higher priority)
  - Priority (Preemptive) (Preemptive, lower number = higher priority)
  - Round-Robin           (Preemptive, time quantum)

Install & run:
  pip install -r requirements.txt
  python main.py
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tabulate import tabulate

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

ALGORITHMS = [
    "FCFS",
    "SJF",
    "SRTF",
    "Priority",
    "Priority (Preemptive)",
    "Round-Robin",
]


def pick_next(ready_queue, mode):
    """Choose the next process from the ready queue according to the algorithm."""
    if mode in ("FCFS", "Round-Robin"):
        return ready_queue.pop(0)
    if mode in ("SJF", "SRTF"):
        best = min(ready_queue, key=lambda p: (p["remaining"], p["arrival"], p["pid"]))
    else:  # Priority / Priority (Preemptive)
        best = min(ready_queue, key=lambda p: (p["priority"], p["arrival"], p["pid"]))
    ready_queue.remove(best)
    return best


def add_segment(timeline, label, start, end):
    """Add a (label, start, end) block to the Gantt chart timeline."""
    if timeline and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


def simulate(processes, mode, quantum=4, cs_overhead=0):
    """Simulate one CPU scheduling algorithm tick by tick."""
    # Make fresh copies sorted by arrival time
    procs = [
        {**p, "remaining": p["burst"], "start": -1, "finish": -1}
        for p in sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    ]

    ready_queue = []
    timeline = []
    time = 0
    idx = 0
    done = 0
    running = None
    last_pid = None
    switches = 0
    used_quantum = 0

    while done < len(procs):
        # 1. Add all processes that have arrived by current time
        while idx < len(procs) and procs[idx]["arrival"] <= time:
            ready_queue.append(procs[idx])
            idx += 1

        # 2. Check if the running process should be preempted
        if running is not None:
            if mode == "Round-Robin" and used_quantum == quantum:
                ready_queue.append(running)
                running = None
            elif mode == "SRTF" and any(p["remaining"] < running["remaining"] for p in ready_queue):
                ready_queue.append(running)
                running = None
            elif mode == "Priority (Preemptive)" and any(p["priority"] < running["priority"] for p in ready_queue):
                ready_queue.append(running)
                running = None

        # 3. If CPU is free, pick the next process (or wait if IDLE)
        if running is None:
            if not ready_queue:
                next_arrival = procs[idx]["arrival"]
                add_segment(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = pick_next(ready_queue, mode)
            used_quantum = 0

            # Apply context switch if changing to a different process
            if last_pid is not None and last_pid != running["pid"]:
                switches += 1
                if cs_overhead > 0:
                    add_segment(timeline, "CS", time, time + cs_overhead)
                    time += cs_overhead
                    while idx < len(procs) and procs[idx]["arrival"] <= time:
                        ready_queue.append(procs[idx])
                        idx += 1

            if running["start"] == -1:
                running["start"] = time
            last_pid = running["pid"]

        # 4. Run the current process for 1 CPU tick
        add_segment(timeline, running["pid"], time, time + 1)
        running["remaining"] -= 1
        used_quantum += 1
        time += 1

        # 5. Mark process as finished if burst is complete
        if running["remaining"] == 0:
            running["finish"] = time
            done += 1
            running = None

    # Calculate performance metrics
    for p in procs:
        p["turnaround"] = p["finish"] - p["arrival"]
        p["waiting"] = p["turnaround"] - p["burst"]
        p["response"] = p["start"] - p["arrival"]

    n = len(procs)
    total_burst = sum(p["burst"] for p in procs)
    total_cs = switches * cs_overhead
    title = f"Round-Robin (q={quantum})" if mode == "Round-Robin" else mode

    return {
        "name": title,
        "timeline": timeline,
        "avg_wait": sum(p["waiting"] for p in procs) / n,
        "avg_tat": sum(p["turnaround"] for p in procs) / n,
        "avg_resp": sum(p["response"] for p in procs) / n,
        "makespan": time,
        "switches": switches,
        "cs_overhead": cs_overhead,
        "cpu_util": (total_burst / time) * 100,
        "cs_pct": (total_cs / time) * 100,
    }


def draw_gantt_chart(results, filename="gantt_chart.png"):
    """Draw and save a color-coded Gantt chart using matplotlib."""
    colors = {"P1": "#2563eb", "P2": "#16a34a", "P3": "#9333ea", "P4": "#ea580c", "P5": "#0891b2",
              "CS": "#f59e0b", "IDLE": "#cbd5e1"}

    fig, ax = plt.subplots(figsize=(11, 4.5))
    for row, res in enumerate(results):
        for label, start, end in res["timeline"]:
            dur = end - start
            ax.barh(row, dur, left=start, height=0.55, color=colors.get(label, "#475569"), edgecolor="white")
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


def main():
    # 1. Run all 6 algorithms and show their Gantt timelines
    results = [simulate(PROCESSES, algo, TIME_QUANTUM, CS_OVERHEAD) for algo in ALGORITHMS]
    for r in results:
        blocks = [f" {lbl}({s}-{e}) " for lbl, s, e in r["timeline"]]
        print(f"\n{r['name']}:\n|" + "|".join(blocks) + "|")

    # 2. Show comparison table
    print("\n=== Algorithm Comparison ===")
    headers = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util", "Switches", "CS Ov%"]
    rows = [[r["name"], f"{r['avg_wait']:.2f}", f"{r['avg_tat']:.2f}", f"{r['avg_resp']:.2f}",
             r["makespan"], f"{r['cpu_util']:.1f}%", r["switches"], f"{r['cs_pct']:.1f}%"] for r in results]
    print(tabulate(rows, headers=headers, tablefmt="grid"))

    # 3. Compare Context-Switch Overhead (CS = 0, 1, 2)
    print("\n=== Context-Switch Overhead Impact (CS = 0, 1, 2) ===")
    sweep_rows = []
    for cs in (0, 1, 2):
        for algo in ALGORITHMS:
            r = simulate(PROCESSES, algo, TIME_QUANTUM, cs)
            sweep_rows.append([r["name"], cs, r["switches"], r["makespan"], f"{r['avg_wait']:.2f}", f"{r['cpu_util']:.1f}%"])
    print(tabulate(sweep_rows, headers=["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util"], tablefmt="grid"))

    # 4. Save Gantt chart image
    draw_gantt_chart(results)


if __name__ == "__main__":
    main()
