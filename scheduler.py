"""Super-Simple CPU Process Scheduling Simulator.

Algorithms:
  - FCFS                  (Non-Preemptive)
  - SJF                   (Non-Preemptive)
  - SRTF                  (Preemptive SJF)
  - Priority              (Non-Preemptive; smaller number = higher priority)
  - Priority (Preemptive) (Preemptive; smaller number = higher priority)
  - Round-Robin           (Preemptive; uses time quantum)
"""

ALGORITHMS = [
    "FCFS",
    "SJF",
    "SRTF",
    "Priority",
    "Priority (Preemptive)",
    "Round-Robin",
]


def add_gantt(gantt, label, start, end):
    """Add a (label, start, end) block, merging back-to-back ticks of the same process."""
    if len(gantt) > 0 and label != "CS" and gantt[-1][0] == label and gantt[-1][2] == start:
        gantt[-1] = (label, gantt[-1][1], end)
    else:
        gantt.append((label, start, end))


def simulate(algorithm, names, arrival, burst, priority, quantum=4, cs_overhead=0):
    """Simulate one scheduling algorithm using simple parallel lists."""
    n = len(names)
    remaining = list(burst)       # time each process still needs
    first_start = [-1] * n        # first time each process touches the CPU
    ready_queue = []
    gantt = []

    time = 0
    finished = 0
    switches = 0
    last = -1                     # last process that used the CPU
    total_tat = 0
    total_wt = 0
    total_rt = 0

    # Add processes that arrive at time 0
    for i in range(n):
        if arrival[i] == 0:
            ready_queue.append(i)

    while finished < n:
        # 1) Choose the next process from the ready queue
        if len(ready_queue) > 0:
            current = ready_queue[0]          # FCFS and Round-Robin: first in queue
            for i in ready_queue:
                if algorithm == "SJF" and burst[i] < burst[current]:
                    current = i
                elif algorithm == "SRTF" and remaining[i] < remaining[current]:
                    current = i
                elif algorithm in ("Priority", "Priority (Preemptive)") and priority[i] < priority[current]:
                    current = i
            ready_queue.remove(current)

            # 2) Context switch (and add CS overhead ticks if cs_overhead > 0)
            if last != -1 and last != current:
                switches += 1
                if cs_overhead > 0:
                    add_gantt(gantt, "CS", time, time + cs_overhead)
                    for step in range(cs_overhead):
                        time += 1
                        for i in range(n):
                            if arrival[i] == time:
                                ready_queue.append(i)
            last = current

            if first_start[current] == -1:
                first_start[current] = time

            # 3) Decide how long this process will run
            run_time = remaining[current]     # FCFS, SJF, Priority: run until finished
            if algorithm == "Round-Robin" and run_time > quantum:
                run_time = quantum
            if algorithm in ("SRTF", "Priority (Preemptive)"):
                run_time = 1                  # Preemptive: run 1 tick, then re-check queue
        else:
            current = -1                      # CPU is idle
            run_time = 1

        # 4) Run one tick at a time and admit newly arrived processes
        start_tick = time
        for step in range(run_time):
            time += 1
            for i in range(n):
                if arrival[i] == time:
                    ready_queue.append(i)

        # Record on Gantt chart
        if current == -1:
            add_gantt(gantt, "IDLE", start_tick, time)
        else:
            add_gantt(gantt, names[current], start_tick, time)

        # 5) After running: re-queue if unfinished, or record final metrics
        if current != -1:
            remaining[current] -= run_time

            if remaining[current] > 0:
                if algorithm in ("SRTF", "Priority (Preemptive)"):
                    ready_queue.insert(0, current)  # keep at front so ties don't preempt
                else:
                    ready_queue.append(current)     # Round-Robin: back of the queue
            else:
                tat = time - arrival[current]       # turnaround time
                wt = tat - burst[current]           # waiting time
                rt = first_start[current] - arrival[current]  # response time
                total_tat += tat
                total_wt += wt
                total_rt += rt
                finished += 1

    title = f"Round-Robin (q={quantum})" if algorithm == "Round-Robin" else algorithm
    total_cs = switches * cs_overhead

    return {
        "name": title,
        "timeline": gantt,
        "avg_wait": round(total_wt / n, 2),
        "avg_tat": round(total_tat / n, 2),
        "avg_resp": round(total_rt / n, 2),
        "makespan": time,
        "switches": switches,
        "cs_overhead": cs_overhead,
        "cpu_util": round((sum(burst) / time) * 100, 1),
        "cs_pct": round((total_cs / time) * 100, 1),
    }
