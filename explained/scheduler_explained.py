"""EXPLAINED VERSION of scheduler.py — Every single line has a plain-English comment!

Built directly on the super-simple parallel-list style (`names`, `arrival`, `burst`, `priority`),
extended to support all 6 algorithms, context-switch overhead, response time, and Gantt charts.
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


# Adds a (label, start, end) block to the Gantt chart list.
def add_gantt(gantt, label, start, end):
    # If the previous block had the SAME label (and isn't "CS") and ended right when this one starts...
    if len(gantt) > 0 and label != "CS" and gantt[-1][0] == label and gantt[-1][2] == start:
        # ...merge them into one continuous bar by extending the previous end time!
        gantt[-1] = (label, gantt[-1][1], end)
    else:
        # Otherwise append a brand-new block to the Gantt chart.
        gantt.append((label, start, end))


# Main simulation function: takes the algorithm name and 4 simple parallel lists.
def simulate(algorithm, names, arrival, burst, priority, quantum=4, cs_overhead=0):
    n = len(names)                # Total number of processes
    remaining = list(burst)       # Copy of burst times so we can subtract ticks as they run
    first_start = [-1] * n        # Stores the very first tick each process gets the CPU (-1 = not yet)
    ready_queue = []              # Indices (0, 1, 2...) of processes currently waiting for the CPU
    gantt = []                    # List of (label, start, end) blocks used to draw the Gantt chart

    time = 0                      # Current CPU clock (starts at tick 0)
    finished = 0                  # How many processes have completely finished so far
    switches = 0                  # Total number of context switches between different processes
    last = -1                     # Index of the last process that ran (-1 means nobody ran yet)
    total_tat = 0                 # Running sum of Turnaround Times (used for average at the end)
    total_wt = 0                  # Running sum of Waiting Times (used for average at the end)
    total_rt = 0                  # Running sum of Response Times (used for average at the end)

    # Put any processes that arrive right at time 0 into the ready queue.
    for i in range(n):
        if arrival[i] == 0:
            ready_queue.append(i)

    # Keep running the CPU until all `n` processes have finished.
    while finished < n:
        # 1) CHOOSE THE NEXT PROCESS from the ready queue
        if len(ready_queue) > 0:
            # Start by picking the first process in the ready queue (used directly by FCFS & Round-Robin).
            current = ready_queue[0]
            # Check all waiting processes to see if another one beats `current` under this algorithm.
            for i in ready_queue:
                # Non-preemptive SJF picks the smallest original burst time.
                if algorithm == "SJF" and burst[i] < burst[current]:
                    current = i
                # Preemptive SJF (SRTF) picks the smallest remaining time.
                elif algorithm == "SRTF" and remaining[i] < remaining[current]:
                    current = i
                # Priority (both non-preemptive & preemptive) picks the smallest priority number.
                elif algorithm in ("Priority", "Priority (Preemptive)") and priority[i] < priority[current]:
                    current = i
            # Remove the chosen process from the ready queue so it moves onto the CPU.
            ready_queue.remove(current)

            # 2) CONTEXT SWITCH: if a different process ran right before this one...
            if last != -1 and last != current:
                # ...count 1 context switch...
                switches += 1
                # ...and if context-switch overhead is > 0, spend `cs_overhead` ticks switching!
                if cs_overhead > 0:
                    # Record a "CS" block on the Gantt timeline.
                    add_gantt(gantt, "CS", time, time + cs_overhead)
                    # Advance time tick-by-tick during CS so we don't miss any arriving processes.
                    for step in range(cs_overhead):
                        time += 1
                        for i in range(n):
                            if arrival[i] == time:
                                ready_queue.append(i)
            # Remember this process as the latest one on the CPU.
            last = current

            # If this is the very first time `current` runs on the CPU, save its start tick.
            if first_start[current] == -1:
                first_start[current] = time

            # 3) DECIDE HOW LONG THIS PROCESS WILL RUN
            run_time = remaining[current]     # FCFS, SJF, Priority: run straight until finished
            if algorithm == "Round-Robin" and run_time > quantum:
                run_time = quantum            # Round-Robin: cap turn length at `quantum` ticks
            if algorithm in ("SRTF", "Priority (Preemptive)"):
                run_time = 1                  # Preemptive modes: run 1 tick, then re-check queue!
        else:
            # Nobody is waiting in the ready queue, so the CPU sits IDLE for 1 tick.
            current = -1
            run_time = 1

        # 4) RUN ONE TICK AT A TIME and add any processes arriving at each tick
        start_tick = time                     # Remember when this turn started (for Gantt chart)
        for step in range(run_time):
            time += 1                         # Advance CPU clock by 1 tick
            for i in range(n):                # Check if any process arrives at this exact tick
                if arrival[i] == time:
                    ready_queue.append(i)

        # Record this block on the Gantt timeline (either "IDLE" or the process's name).
        if current == -1:
            add_gantt(gantt, "IDLE", start_tick, time)
        else:
            add_gantt(gantt, names[current], start_tick, time)

        # 5) AFTER RUNNING: either put back in ready_queue or finish & compute its metrics
        if current != -1:
            # Subtract the ticks it just ran from its remaining burst time.
            remaining[current] -= run_time

            if remaining[current] > 0:
                # Still has work left! Put it back in the ready queue:
                if algorithm in ("SRTF", "Priority (Preemptive)"):
                    # Put at FRONT so it keeps running on ties instead of needlessly switching.
                    ready_queue.insert(0, current)
                else:
                    # Round-Robin: put at BACK of the queue so everyone else gets a turn.
                    ready_queue.append(current)
            else:
                # Process just finished! Calculate its Turnaround, Waiting, and Response times:
                tat = time - arrival[current]                # Turnaround = finish - arrival
                wt = tat - burst[current]                    # Waiting = turnaround - burst
                rt = first_start[current] - arrival[current] # Response = first_start - arrival
                total_tat += tat                             # Add to turnaround sum
                total_wt += wt                               # Add to waiting sum
                total_rt += rt                               # Add to response sum
                finished += 1                                # One more process completed!

    # Label Round-Robin with its quantum (e.g., "Round-Robin (q=4)"); keep other names as-is.
    title = f"Round-Robin (q={quantum})" if algorithm == "Round-Robin" else algorithm
    total_cs = switches * cs_overhead  # Total ticks spent on context switching

    # Return a summary dictionary used by `app.py` (GUI) and `charts.py`.
    return {
        "name": title,                                      # Algorithm display name
        "timeline": gantt,                                  # Gantt blocks [(label, start, end), ...]
        "avg_wait": round(total_wt / n, 2),                 # Average Waiting Time
        "avg_tat": round(total_tat / n, 2),                 # Average Turnaround Time
        "avg_resp": round(total_rt / n, 2),                 # Average Response Time
        "makespan": time,                                   # Total completion time from t=0
        "switches": switches,                               # Total context switches
        "cs_overhead": cs_overhead,                         # CS cost per switch (ticks)
        "cpu_util": round((sum(burst) / time) * 100, 1),    # % of time doing useful CPU work
        "cs_pct": round((total_cs / time) * 100, 1),        # % of time spent context switching
    }
