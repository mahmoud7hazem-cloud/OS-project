"""CPU Process Scheduling Simulation Engine.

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
    """Add a (label, start, end) block to the Gantt timeline."""
    if timeline and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


def simulate(processes, mode, quantum=4, cs_overhead=0):
    """Simulate one CPU scheduling algorithm tick by tick."""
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
