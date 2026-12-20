"""Simple CPU Process Scheduling Simulator.

Supports 6 algorithms:
  - FCFS                  (Non-Preemptive)
  - SJF                   (Non-Preemptive)
  - SRTF                  (Preemptive SJF)
  - Priority              (Non-Preemptive, 0 = highest priority)
  - Priority (Preemptive) (Preemptive, 0 = highest priority)
  - Round-Robin           (Preemptive, fixed time quantum)
"""

ALGORITHMS = [
    "FCFS",
    "SJF",
    "SRTF",
    "Priority",
    "Priority (Preemptive)",
    "Round-Robin",
]


def arrival_order(process):
    """Sort key: arrival time first, then PID."""
    return (process["arrival"], process["pid"])


def find_best(ready_queue, field):
    """Return the ready process with the smallest value of `field` ('remaining' or 'priority')."""
    best = ready_queue[0]
    for p in ready_queue:
        if (p[field], p["arrival"], p["pid"]) < (best[field], best["arrival"], best["pid"]):
            best = p
    return best


def pick_next(ready_queue, mode):
    """Pick and remove the next process from the ready queue."""
    if mode in ("FCFS", "Round-Robin"):
        return ready_queue.pop(0)
    field = "remaining" if mode in ("SJF", "SRTF") else "priority"
    best = find_best(ready_queue, field)
    ready_queue.remove(best)
    return best


def should_preempt(running, ready_queue, mode, used_quantum, quantum):
    """Decide whether the running process should give up the CPU."""
    if mode == "Round-Robin":
        return used_quantum == quantum
    if mode == "SRTF" and ready_queue:
        return find_best(ready_queue, "remaining")["remaining"] < running["remaining"]
    if mode == "Priority (Preemptive)" and ready_queue:
        return find_best(ready_queue, "priority")["priority"] < running["priority"]
    return False


def add_segment(timeline, label, start, end):
    """Append a (label, start, end) block to the Gantt timeline, merging consecutive ticks."""
    if timeline and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


def simulate(processes, mode, quantum=4, cs_overhead=0):
    """Run one CPU scheduling algorithm tick by tick and return metrics."""
    procs = [{**p, "remaining": p["burst"], "start": -1, "finish": -1} for p in processes]
    procs.sort(key=arrival_order)

    ready_queue, timeline = [], []
    time = idx = done = switches = used_quantum = 0
    running = last_pid = None

    while done < len(procs):
        # 1. Admit all processes that have arrived by `time`
        while idx < len(procs) and procs[idx]["arrival"] <= time:
            ready_queue.append(procs[idx])
            idx += 1

        # 2. Preempt the running process if required by the algorithm
        if running and should_preempt(running, ready_queue, mode, used_quantum, quantum):
            ready_queue.append(running)
            running = None

        # 3. Dispatch next process (or fast-forward IDLE)
        if running is None:
            if not ready_queue:
                next_arrival = procs[idx]["arrival"]
                add_segment(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = pick_next(ready_queue, mode)
            used_quantum = 0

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

        # 5. Finish process when remaining burst hits 0
        if running["remaining"] == 0:
            running["finish"] = time
            done += 1
            running = None

    # Calculate performance metrics
    n = len(procs)
    total_tat = sum(p["finish"] - p["arrival"] for p in procs)
    total_burst = sum(p["burst"] for p in procs)
    total_wait = total_tat - total_burst
    total_resp = sum(p["start"] - p["arrival"] for p in procs)
    total_cs = switches * cs_overhead

    return {
        "name": f"Round-Robin (q={quantum})" if mode == "Round-Robin" else mode,
        "timeline": timeline,
        "avg_wait": round(total_wait / n, 2),
        "avg_tat": round(total_tat / n, 2),
        "avg_resp": round(total_resp / n, 2),
        "makespan": time,
        "switches": switches,
        "cs_overhead": cs_overhead,
        "cpu_util": round((total_burst / time) * 100, 1),
        "cs_pct": round((total_cs / time) * 100, 1),
    }
