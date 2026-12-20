"""EXPLAINED VERSION of scheduler.py — Every single line has a plain-English comment!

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


# Helper function used by .sort() so processes are sorted by arrival time first, then PID.
def arrival_order(process):
    # Return a tuple: Python compares arrival first, and breaks ties using pid ("P1" < "P2").
    return (process["arrival"], process["pid"])


# Finds and returns the process in ready_queue with the smallest remaining burst time.
def find_shortest(ready_queue):
    # Start by assuming the very first waiting process is the shortest.
    best = ready_queue[0]
    # Loop through every waiting process in the ready queue.
    for p in ready_queue:
        # If process p has smaller remaining time (tie-broken by arrival, then pid)...
        if (p["remaining"], p["arrival"], p["pid"]) < (best["remaining"], best["arrival"], best["pid"]):
            # ...then p becomes our new best (shortest) candidate.
            best = p
    # Return the shortest process we found (does NOT remove it from the queue yet).
    return best


# Finds and returns the process in ready_queue with the highest priority (lowest number).
def find_highest_priority(ready_queue):
    # Start by assuming the first waiting process has the highest priority.
    best = ready_queue[0]
    # Check every process in the ready queue.
    for p in ready_queue:
        # Remember: lower priority number means higher priority (e.g. 0 beats 1).
        if (p["priority"], p["arrival"], p["pid"]) < (best["priority"], best["arrival"], best["pid"]):
            # Update best whenever we find a higher-priority process.
            best = p
    # Return the highest-priority process we found.
    return best


# Chooses the next process to run on the CPU AND removes it from ready_queue.
def pick_next(ready_queue, mode):
    # FCFS and Round-Robin both use FIFO (First-In, First-Out): take index 0 from the front.
    if mode == "FCFS" or mode == "Round-Robin":
        return ready_queue.pop(0)

    # SJF and SRTF both choose the process with the smallest remaining CPU time.
    if mode == "SJF" or mode == "SRTF":
        best = find_shortest(ready_queue)
    # Otherwise it must be Priority or Priority (Preemptive): choose lowest priority number.
    else:
        best = find_highest_priority(ready_queue)

    # Remove the chosen process from the ready queue so it can move to the CPU.
    ready_queue.remove(best)
    # Hand the chosen process back to simulate().
    return best


# Decides whether the currently running process should be interrupted (preempted).
def should_preempt(running, ready_queue, mode, used_quantum, quantum):
    # Round-Robin preempts as soon as the process has used up its full time quantum.
    if mode == "Round-Robin":
        return used_quantum == quantum

    # SRTF preempts if someone in the ready queue has strictly less remaining time.
    if mode == "SRTF" and len(ready_queue) > 0:
        return find_shortest(ready_queue)["remaining"] < running["remaining"]

    # Preemptive Priority preempts if someone in the ready queue has a strictly better priority.
    if mode == "Priority (Preemptive)" and len(ready_queue) > 0:
        return find_highest_priority(ready_queue)["priority"] < running["priority"]

    # Non-preemptive modes (FCFS, SJF, Priority) NEVER preempt — always return False.
    return False


# Records a (label, start, end) block on the Gantt chart timeline.
def add_segment(timeline, label, start, end):
    # If the previous block had the SAME label (and isn't "CS") and ended right when this one starts...
    if len(timeline) > 0 and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        # ...keep the old start time...
        prev_start = timeline[-1][1]
        # ...and extend the previous block's end time (merges 1-tick slices into one bar!).
        timeline[-1] = (label, prev_start, end)
    else:
        # Otherwise start a brand-new block on the timeline.
        timeline.append((label, start, end))


# Main simulation function: runs one scheduling algorithm tick by tick and computes all metrics.
def simulate(processes, mode, quantum=4, cs_overhead=0):
    # Create an empty list to hold fresh copies of the input processes.
    procs = []
    # Copy each process dict so modifying remaining/start/finish doesn't affect other runs.
    for p in processes:
        procs.append({
            "pid": p["pid"],          # Process name (e.g. "P1")
            "arrival": p["arrival"],  # Time when the process enters the system
            "burst": p["burst"],      # Total CPU ticks needed to finish
            "priority": p["priority"],# Priority number (0 = highest)
            "remaining": p["burst"],  # Ticks left to run (starts equal to burst)
            "start": -1,              # First tick on CPU (-1 means "not started yet")
            "finish": -1,             # Tick when process completes (-1 means "not finished yet")
        })
    # Sort processes so we can easily admit them in chronological arrival order.
    procs.sort(key=arrival_order)

    ready_queue = []   # Processes that have arrived and are waiting for the CPU
    timeline = []      # List of (label, start, end) blocks used to draw the Gantt chart
    time = 0           # Current CPU clock (starts at tick 0)
    idx = 0            # Index of the next un-arrived process in `procs`
    done = 0           # How many processes have completely finished so far
    running = None     # Process currently running on the CPU (None = CPU is free)
    last_pid = None    # PID of the most recent process that ran (used to detect context switches)
    switches = 0       # Total number of context switches between different processes
    used_quantum = 0   # How many ticks the current process has used in its current RR turn

    # Keep looping until EVERY process in `procs` has finished.
    while done < len(procs):
        # STEP 1: Admit all processes whose arrival time is <= current CPU clock.
        while idx < len(procs) and procs[idx]["arrival"] <= time:
            # Put the newly arrived process at the back of the ready queue.
            ready_queue.append(procs[idx])
            # Move pointer to the next un-arrived process.
            idx += 1

        # STEP 2: If a process is running, check if the algorithm wants to preempt it now.
        if running is not None and should_preempt(running, ready_queue, mode, used_quantum, quantum):
            # Put the interrupted process back into the ready queue.
            ready_queue.append(running)
            # Mark the CPU as free so Step 3 will pick who runs next.
            running = None

        # STEP 3: If the CPU is free, dispatch the next ready process (or fast-forward IDLE).
        if running is None:
            # If nobody is waiting in the ready queue, the CPU must sit IDLE.
            if len(ready_queue) == 0:
                # Look up when the very next process will arrive.
                next_arrival = procs[idx]["arrival"]
                # Record an IDLE block on the Gantt timeline from now until next_arrival.
                add_segment(timeline, "IDLE", time, next_arrival)
                # Jump the clock forward to next_arrival.
                time = next_arrival
                # Restart the loop so Step 1 admits that arriving process.
                continue

            # Ask the scheduling algorithm which ready process goes on the CPU next.
            running = pick_next(ready_queue, mode)
            # Reset the Round-Robin quantum counter for this fresh turn.
            used_quantum = 0

            # If we are switching from one process to a DIFFERENT process, that's a context switch!
            if last_pid is not None and last_pid != running["pid"]:
                # Increment total context-switch counter by 1.
                switches += 1
                # If context-switch overhead is turned on (> 0 ticks)...
                if cs_overhead > 0:
                    # Record a "CS" block on the Gantt chart for cs_overhead ticks.
                    add_segment(timeline, "CS", time, time + cs_overhead)
                    # Advance the CPU clock by the context-switch cost.
                    time += cs_overhead
                    # Admit any processes that happened to arrive during the context switch.
                    while idx < len(procs) and procs[idx]["arrival"] <= time:
                        ready_queue.append(procs[idx])
                        idx += 1

            # If this is the very first time this process touches the CPU, record its start time.
            if running["start"] == -1:
                running["start"] = time
            # Remember this PID so we can detect the next context switch later.
            last_pid = running["pid"]

        # STEP 4: Execute the running process for 1 CPU tick.
        add_segment(timeline, running["pid"], time, time + 1)  # Draw 1 tick on the Gantt timeline
        running["remaining"] -= 1                              # 1 less tick remaining to finish
        used_quantum += 1                                      # 1 more tick used in current quantum
        time += 1                                              # Advance global CPU clock by 1 tick

        # STEP 5: Check if the running process just finished its entire CPU burst.
        if running["remaining"] == 0:
            # Record the exact tick when it finished.
            running["finish"] = time
            # Increment finished-process counter.
            done += 1
            # Free the CPU so Step 3 picks the next process on the next iteration.
            running = None

    # --- Calculate Final Performance Metrics ---
    total_wait = 0   # Sum of waiting times across all processes
    total_tat = 0    # Sum of turnaround times across all processes
    total_resp = 0   # Sum of response times across all processes
    total_burst = 0  # Sum of useful CPU burst times across all processes

    # Compute Turnaround, Waiting, and Response time for each completed process.
    for p in procs:
        turnaround = p["finish"] - p["arrival"]  # Total time from arrival to completion
        waiting = turnaround - p["burst"]        # Time spent waiting (not running on CPU)
        response = p["start"] - p["arrival"]     # Time from arrival until first CPU execution
        total_wait += waiting                    # Add to waiting sum
        total_tat += turnaround                  # Add to turnaround sum
        total_resp += response                   # Add to response sum
        total_burst += p["burst"]                # Add to useful CPU burst sum

    n = len(procs)                                # Total number of processes
    total_cs = switches * cs_overhead             # Total CPU ticks lost to context switching
    # Label Round-Robin with its quantum (e.g., "Round-Robin (q=4)"); keep other names as-is.
    title = f"Round-Robin (q={quantum})" if mode == "Round-Robin" else mode

    # Return a single summary dictionary containing the timeline and all rounded metrics.
    return {
        "name": title,                                      # Display name of the algorithm
        "timeline": timeline,                               # Gantt chart blocks [(label, start, end), ...]
        "avg_wait": round(total_wait / n, 2),               # Average Waiting Time
        "avg_tat": round(total_tat / n, 2),                 # Average Turnaround Time
        "avg_resp": round(total_resp / n, 2),               # Average Response Time
        "makespan": time,                                   # Total time from t=0 until last finish
        "switches": switches,                               # Number of context switches
        "cs_overhead": cs_overhead,                         # Context-switch cost per switch (ticks)
        "cpu_util": round((total_burst / time) * 100, 1),   # % of makespan doing useful CPU work
        "cs_pct": round((total_cs / time) * 100, 1),        # % of makespan spent on context switches
    }
