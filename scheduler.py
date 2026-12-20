"""Simple CPU Process Scheduling Simulator (Beginner-Friendly Python).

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
    """Used to sort processes by arrival time (and PID if tied)."""
    return (process["arrival"], process["pid"])


def find_shortest(ready_queue):
    """Return the ready process with the smallest remaining CPU time."""
    best = ready_queue[0]
    for p in ready_queue:
        if (p["remaining"], p["arrival"], p["pid"]) < (best["remaining"], best["arrival"], best["pid"]):
            best = p
    return best


def find_highest_priority(ready_queue):
    """Return the ready process with the highest priority (lowest number)."""
    best = ready_queue[0]
    for p in ready_queue:
        if (p["priority"], p["arrival"], p["pid"]) < (best["priority"], best["arrival"], best["pid"]):
            best = p
    return best


def pick_next(ready_queue, mode):
    """Pick and remove the next process from the ready queue."""
    if mode == "FCFS" or mode == "Round-Robin":
        return ready_queue.pop(0)

    if mode == "SJF" or mode == "SRTF":
        best = find_shortest(ready_queue)
    else:
        best = find_highest_priority(ready_queue)

    ready_queue.remove(best)
    return best


def should_preempt(running, ready_queue, mode, used_quantum, quantum):
    """Decide whether the currently running process should give up the CPU."""
    if mode == "Round-Robin":
        return used_quantum == quantum

    if mode == "SRTF" and len(ready_queue) > 0:
        return find_shortest(ready_queue)["remaining"] < running["remaining"]

    if mode == "Priority (Preemptive)" and len(ready_queue) > 0:
        return find_highest_priority(ready_queue)["priority"] < running["priority"]

    return False


def add_segment(timeline, label, start, end):
    """Add a (label, start, end) block to the Gantt timeline."""
    if len(timeline) > 0 and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        prev_start = timeline[-1][1]
        timeline[-1] = (label, prev_start, end)
    else:
        timeline.append((label, start, end))


def simulate(processes, mode, quantum=4, cs_overhead=0):
    """Run one CPU scheduling algorithm tick by tick and return metrics."""
    # Make clean copies so each algorithm starts fresh
    procs = []
    for p in processes:
        procs.append({
            "pid": p["pid"],
            "arrival": p["arrival"],
            "burst": p["burst"],
            "priority": p["priority"],
            "remaining": p["burst"],
            "start": -1,
            "finish": -1,
        })
    procs.sort(key=arrival_order)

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
        if running is not None and should_preempt(running, ready_queue, mode, used_quantum, quantum):
            ready_queue.append(running)
            running = None

        # 3. If CPU is free, pick the next process (or wait if IDLE)
        if running is None:
            if len(ready_queue) == 0:
                next_arrival = procs[idx]["arrival"]
                add_segment(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = pick_next(ready_queue, mode)
            used_quantum = 0

            # Count a context switch if we changed to a different process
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

        # 5. Mark process as finished when burst hits 0
        if running["remaining"] == 0:
            running["finish"] = time
            done += 1
            running = None

    # Calculate performance metrics
    total_wait = 0
    total_tat = 0
    total_resp = 0
    total_burst = 0

    for p in procs:
        turnaround = p["finish"] - p["arrival"]
        waiting = turnaround - p["burst"]
        response = p["start"] - p["arrival"]
        total_wait += waiting
        total_tat += turnaround
        total_resp += response
        total_burst += p["burst"]

    n = len(procs)
    total_cs = switches * cs_overhead
    title = f"Round-Robin (q={quantum})" if mode == "Round-Robin" else mode

    return {
        "name": title,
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
