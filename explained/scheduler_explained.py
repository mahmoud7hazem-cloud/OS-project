"""EXPLAINED VERSION of scheduler.py — Every line has a plain-English comment!

Use this file to study or prepare for a presentation/viva.
It is 100% identical in logic to ../scheduler.py.
"""

# List of all 6 CPU scheduling algorithms supported by our simulator.
ALGORITHMS = [
    "FCFS",                   # First-Come, First-Served (Non-Preemptive)
    "SJF",                    # Shortest Job First (Non-Preemptive)
    "SRTF",                   # Shortest Remaining Time First (Preemptive SJF)
    "Priority",               # Priority Scheduling (Non-Preemptive; 0 = highest)
    "Priority (Preemptive)",  # Priority Scheduling (Preemptive; 0 = highest)
    "Round-Robin",            # Round-Robin time-sharing (Preemptive; fixed quantum)
]


# Sort key helper: compares arrival time first, and breaks ties using PID ("P1" < "P2").
def arrival_order(process):
    return (process["arrival"], process["pid"])


# Finds the waiting process with the smallest value of `field` ("remaining" or "priority").
def find_best(ready_queue, field):
    best = ready_queue[0]  # Start by assuming the first waiting process is the best
    for p in ready_queue:
        # Compare by chosen field first, then break ties by arrival time, then PID.
        if (p[field], p["arrival"], p["pid"]) < (best[field], best["arrival"], best["pid"]):
            best = p
    return best


# Chooses the next process to run on the CPU AND removes it from ready_queue.
def pick_next(ready_queue, mode):
    # FCFS and Round-Robin both use FIFO (First-In, First-Out): take index 0 from the front.
    if mode in ("FCFS", "Round-Robin"):
        return ready_queue.pop(0)
    # SJF/SRTF compare remaining CPU time; Priority modes compare priority number.
    field = "remaining" if mode in ("SJF", "SRTF") else "priority"
    best = find_best(ready_queue, field)
    ready_queue.remove(best)  # Remove chosen process from ready queue so it moves to CPU
    return best


# Decides whether the currently running process should be interrupted (preempted).
def should_preempt(running, ready_queue, mode, used_quantum, quantum):
    # Round-Robin preempts as soon as the process uses its full time quantum.
    if mode == "Round-Robin":
        return used_quantum == quantum
    # SRTF preempts if someone waiting has strictly less remaining burst time.
    if mode == "SRTF" and ready_queue:
        return find_best(ready_queue, "remaining")["remaining"] < running["remaining"]
    # Preemptive Priority preempts if someone waiting has a strictly better (smaller) priority.
    if mode == "Priority (Preemptive)" and ready_queue:
        return find_best(ready_queue, "priority")["priority"] < running["priority"]
    # Non-preemptive modes (FCFS, SJF, Priority) never preempt.
    return False


# Records a (label, start, end) block on the Gantt timeline, merging consecutive ticks of the same process.
def add_segment(timeline, label, start, end):
    if timeline and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)  # Extend previous block's end time
    else:
        timeline.append((label, start, end))          # Start a brand-new block


# Main simulation engine: runs one algorithm tick by tick and returns its timeline + metrics.
def simulate(processes, mode, quantum=4, cs_overhead=0):
    # Make fresh copies of every process dict so each algorithm starts with clean counters.
    procs = [{**p, "remaining": p["burst"], "start": -1, "finish": -1} for p in processes]
    # Sort processes by arrival time so we can admit them in chronological order.
    procs.sort(key=arrival_order)

    ready_queue, timeline = [], []                    # Waiting queue and Gantt timeline blocks
    time = idx = done = switches = used_quantum = 0   # Clock, arrival pointer, finished count, switches, RR counter
    running = last_pid = None                         # Currently running process & last PID for switch detection

    # Keep ticking the CPU until every process has finished.
    while done < len(procs):
        # STEP 1: Admit all processes that have arrived by current `time`.
        while idx < len(procs) and procs[idx]["arrival"] <= time:
            ready_queue.append(procs[idx])
            idx += 1

        # STEP 2: Check if the currently running process must be preempted.
        if running and should_preempt(running, ready_queue, mode, used_quantum, quantum):
            ready_queue.append(running)  # Put interrupted process back in the ready queue
            running = None               # Free the CPU so Step 3 picks who runs next

        # STEP 3: If CPU is free, dispatch the next ready process (or fast-forward IDLE).
        if running is None:
            if not ready_queue:
                # Nobody is waiting: jump the clock forward to the next arriving process.
                next_arrival = procs[idx]["arrival"]
                add_segment(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = pick_next(ready_queue, mode)  # Pick next process according to the algorithm
            used_quantum = 0                        # Reset Round-Robin quantum counter

            # Switching from one process to a DIFFERENT process counts as a context switch!
            if last_pid is not None and last_pid != running["pid"]:
                switches += 1
                if cs_overhead > 0:
                    add_segment(timeline, "CS", time, time + cs_overhead)  # Record CS block on Gantt chart
                    time += cs_overhead                                    # Advance clock by CS cost
                    # Admit any processes that arrived while the CPU was busy context-switching.
                    while idx < len(procs) and procs[idx]["arrival"] <= time:
                        ready_queue.append(procs[idx])
                        idx += 1

            # Record first execution time (used to calculate Response Time).
            if running["start"] == -1:
                running["start"] = time
            last_pid = running["pid"]

        # STEP 4: Execute the running process for 1 CPU tick.
        add_segment(timeline, running["pid"], time, time + 1)
        running["remaining"] -= 1
        used_quantum += 1
        time += 1

        # STEP 5: If remaining burst hits 0, mark process finished and free the CPU.
        if running["remaining"] == 0:
            running["finish"] = time
            done += 1
            running = None

    # --- Calculate Final Performance Metrics ---
    n = len(procs)
    total_tat = sum(p["finish"] - p["arrival"] for p in procs)   # Turnaround = Finish - Arrival
    total_burst = sum(p["burst"] for p in procs)                 # Total useful CPU burst time
    total_wait = total_tat - total_burst                         # Waiting = Turnaround - Burst
    total_resp = sum(p["start"] - p["arrival"] for p in procs)   # Response = First Start - Arrival
    total_cs = switches * cs_overhead                            # Total ticks spent context switching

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
