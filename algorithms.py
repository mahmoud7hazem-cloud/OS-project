"""CPU Process Scheduling Algorithms (Simple, Step-by-Step Implementation).

Algorithms included:
  1. FCFS (First-Come, First-Served)            - Non-Preemptive
  2. SJF  (Shortest Job First)                  - Non-Preemptive
  3. SRTF (Shortest Remaining Time First)       - Preemptive SJF
  4. Priority Scheduling                        - Non-Preemptive
  5. Priority Scheduling                        - Preemptive
  6. Round-Robin                                - Preemptive (time quantum)

Every algorithm supports context-switch overhead (cs_overhead).
"""

from collections import deque
from copy import deepcopy
from dataclasses import dataclass


@dataclass
class Process:
    """Represents a single process in the operating system."""

    pid: str
    arrival: int
    burst: int
    priority: int = 0  # Lower number = higher priority (0 is highest)

    # Tracked automatically while the simulation runs
    remaining: int = 0
    start_time: int = -1
    finish_time: int = -1

    def __post_init__(self):
        self.remaining = self.burst


class ReadyQueue:
    """Simulates the OS ready queue of processes waiting for the CPU."""

    def __init__(self):
        self.queue = deque()

    def add(self, process):
        """Add a process to the back of the ready queue."""
        self.queue.append(process)

    def is_empty(self):
        return len(self.queue) == 0

    def pop_first(self):
        """Remove and return the first process (FIFO order)."""
        return self.queue.popleft()

    def pop_shortest_burst(self):
        """Remove and return the process with the smallest burst time."""
        best = self.queue[0]
        for p in self.queue:
            if (p.burst, p.arrival, p.pid) < (best.burst, best.arrival, best.pid):
                best = p
        self.queue.remove(best)
        return best

    def pop_shortest_remaining(self):
        """Remove and return the process with the smallest remaining time."""
        best = self.queue[0]
        for p in self.queue:
            if (p.remaining, p.arrival, p.pid) < (best.remaining, best.arrival, best.pid):
                best = p
        self.queue.remove(best)
        return best

    def peek_shortest_remaining(self):
        """Look at the process with the smallest remaining time without removing it."""
        best = self.queue[0]
        for p in self.queue:
            if (p.remaining, p.arrival, p.pid) < (best.remaining, best.arrival, best.pid):
                best = p
        return best

    def pop_highest_priority(self):
        """Remove and return the process with the highest priority (lowest number)."""
        best = self.queue[0]
        for p in self.queue:
            if (p.priority, p.arrival, p.pid) < (best.priority, best.arrival, best.pid):
                best = p
        self.queue.remove(best)
        return best

    def peek_highest_priority(self):
        """Look at the highest-priority process without removing it."""
        best = self.queue[0]
        for p in self.queue:
            if (p.priority, p.arrival, p.pid) < (best.priority, best.arrival, best.pid):
                best = p
        return best


# ---------------------------------------------------------------------------
# Small helper functions shared by the algorithms
# ---------------------------------------------------------------------------

def prepare_processes(processes):
    """Make a fresh copy of the processes sorted by arrival time."""
    copies = deepcopy(processes)
    copies.sort(key=lambda p: (p.arrival, p.pid))
    return copies


def add_to_timeline(timeline, label, start, end):
    """Record a (label, start, end) block on the Gantt timeline."""
    if end <= start:
        return
    # Combine back-to-back ticks for the same process (keep CS blocks separate)
    if timeline and label != "CS" and timeline[-1][0] == label and timeline[-1][2] == start:
        prev_label, prev_start, _ = timeline[-1]
        timeline[-1] = (prev_label, prev_start, end)
    else:
        timeline.append((label, start, end))


def handle_context_switch(timeline, time, last_pid, next_pid, cs_overhead):
    """If switching to a different process, count 1 switch and add CS overhead."""
    if last_pid is not None and last_pid != next_pid:
        if cs_overhead > 0:
            add_to_timeline(timeline, "CS", time, time + cs_overhead)
            time += cs_overhead
        return time, 1
    return time, 0


def calculate_metrics(name, processes, timeline, switches, cs_overhead):
    """Compute waiting time, turnaround time, response time, and CPU utilization."""
    rows = []
    for p in processes:
        turnaround = p.finish_time - p.arrival
        waiting = turnaround - p.burst
        response = p.start_time - p.arrival
        rows.append({
            "pid": p.pid,
            "arrival": p.arrival,
            "burst": p.burst,
            "priority": p.priority,
            "start": p.start_time,
            "finish": p.finish_time,
            "waiting": waiting,
            "turnaround": turnaround,
            "response": response,
        })

    n = len(rows)
    makespan = timeline[-1][2] if timeline else 0
    total_burst = sum(p.burst for p in processes)
    total_cs_time = sum(end - start for label, start, end in timeline if label == "CS")

    return {
        "name": name,
        "timeline": timeline,
        "processes": rows,
        "avg_waiting": sum(r["waiting"] for r in rows) / n,
        "avg_turnaround": sum(r["turnaround"] for r in rows) / n,
        "avg_response": sum(r["response"] for r in rows) / n,
        "makespan": makespan,
        "context_switches": switches,
        "cs_overhead": cs_overhead,
        "cpu_utilization": (total_burst / makespan) * 100,
        "overhead_pct": (total_cs_time / makespan) * 100,
    }


# ---------------------------------------------------------------------------
# 1. FCFS (First-Come, First-Served) — Non-Preemptive
# ---------------------------------------------------------------------------

def fcfs(processes, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Add all processes that have arrived by current time
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: If no process is ready, CPU stays IDLE until next arrival
        if ready.is_empty():
            next_arrival = procs[next_index].arrival
            add_to_timeline(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        # Step 3: Pick the first arrived process and apply context switch
        current = ready.pop_first()
        time, switched = handle_context_switch(timeline, time, last_pid, current.pid, cs_overhead)
        switches += switched

        # Step 4: Run the process to completion
        current.start_time = time
        add_to_timeline(timeline, current.pid, time, time + current.burst)
        time += current.burst
        current.finish_time = time
        current.remaining = 0
        last_pid = current.pid
        completed += 1

    return calculate_metrics("FCFS", procs, timeline, switches, cs_overhead)


# ---------------------------------------------------------------------------
# 2. SJF (Shortest Job First) — Non-Preemptive
# ---------------------------------------------------------------------------

def sjf_non_preemptive(processes, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Add arrived processes to the ready queue
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: Handle CPU idle gap if queue is empty
        if ready.is_empty():
            next_arrival = procs[next_index].arrival
            add_to_timeline(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        # Step 3: Pick the ready process with the shortest CPU burst
        current = ready.pop_shortest_burst()
        time, switched = handle_context_switch(timeline, time, last_pid, current.pid, cs_overhead)
        switches += switched

        # Step 4: Run it to completion
        current.start_time = time
        add_to_timeline(timeline, current.pid, time, time + current.burst)
        time += current.burst
        current.finish_time = time
        current.remaining = 0
        last_pid = current.pid
        completed += 1

    return calculate_metrics("SJF (Non-Preemptive)", procs, timeline, switches, cs_overhead)


# ---------------------------------------------------------------------------
# 3. SRTF (Shortest Remaining Time First) — Preemptive SJF
# ---------------------------------------------------------------------------

def sjf_preemptive(processes, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    running = None
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Admit any newly arrived processes
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: Preempt if a ready process has strictly less remaining time
        if running is not None and not ready.is_empty():
            shortest = ready.peek_shortest_remaining()
            if shortest.remaining < running.remaining:
                ready.add(running)
                running = None

        # Step 3: Pick next process if CPU is free (or wait if IDLE)
        if running is None:
            if ready.is_empty():
                next_arrival = procs[next_index].arrival
                add_to_timeline(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = ready.pop_shortest_remaining()
            time, switched = handle_context_switch(timeline, time, last_pid, running.pid, cs_overhead)
            switches += switched

            # Admit processes that arrived during context switch
            while next_index < len(procs) and procs[next_index].arrival <= time:
                ready.add(procs[next_index])
                next_index += 1

            if running.start_time == -1:
                running.start_time = time
            last_pid = running.pid

        # Step 4: Run for 1 tick
        add_to_timeline(timeline, running.pid, time, time + 1)
        running.remaining -= 1
        time += 1

        # Step 5: Check if process finished
        if running.remaining == 0:
            running.finish_time = time
            completed += 1
            running = None

    return calculate_metrics("SRTF (Preemptive SJF)", procs, timeline, switches, cs_overhead)


# ---------------------------------------------------------------------------
# 4. Priority Scheduling — Non-Preemptive
# ---------------------------------------------------------------------------

def priority_non_preemptive(processes, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Add arrived processes to the ready queue
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: Handle CPU idle gap if queue is empty
        if ready.is_empty():
            next_arrival = procs[next_index].arrival
            add_to_timeline(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        # Step 3: Pick the ready process with highest priority (lowest number)
        current = ready.pop_highest_priority()
        time, switched = handle_context_switch(timeline, time, last_pid, current.pid, cs_overhead)
        switches += switched

        # Step 4: Run it to completion
        current.start_time = time
        add_to_timeline(timeline, current.pid, time, time + current.burst)
        time += current.burst
        current.finish_time = time
        current.remaining = 0
        last_pid = current.pid
        completed += 1

    return calculate_metrics("Priority (Non-Preemptive)", procs, timeline, switches, cs_overhead)


# ---------------------------------------------------------------------------
# 5. Priority Scheduling — Preemptive
# ---------------------------------------------------------------------------

def priority_preemptive(processes, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    running = None
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Admit any newly arrived processes
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: Preempt if a ready process has strictly higher priority
        if running is not None and not ready.is_empty():
            best = ready.peek_highest_priority()
            if best.priority < running.priority:
                ready.add(running)
                running = None

        # Step 3: Pick next process if CPU is free (or wait if IDLE)
        if running is None:
            if ready.is_empty():
                next_arrival = procs[next_index].arrival
                add_to_timeline(timeline, "IDLE", time, next_arrival)
                time = next_arrival
                continue

            running = ready.pop_highest_priority()
            time, switched = handle_context_switch(timeline, time, last_pid, running.pid, cs_overhead)
            switches += switched

            # Admit processes that arrived during context switch
            while next_index < len(procs) and procs[next_index].arrival <= time:
                ready.add(procs[next_index])
                next_index += 1

            if running.start_time == -1:
                running.start_time = time
            last_pid = running.pid

        # Step 4: Run for 1 tick
        add_to_timeline(timeline, running.pid, time, time + 1)
        running.remaining -= 1
        time += 1

        # Step 5: Check if process finished
        if running.remaining == 0:
            running.finish_time = time
            completed += 1
            running = None

    return calculate_metrics("Priority (Preemptive)", procs, timeline, switches, cs_overhead)


# ---------------------------------------------------------------------------
# 6. Round-Robin — Preemptive (Time Quantum)
# ---------------------------------------------------------------------------

def round_robin(processes, quantum=4, cs_overhead=0):
    procs = prepare_processes(processes)
    ready = ReadyQueue()
    timeline = []
    time = 0
    next_index = 0
    completed = 0
    last_pid = None
    switches = 0

    while completed < len(procs):
        # Step 1: Admit any newly arrived processes
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        # Step 2: Handle CPU idle gap if queue is empty
        if ready.is_empty():
            next_arrival = procs[next_index].arrival
            add_to_timeline(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        # Step 3: Pick the front process in FIFO order
        current = ready.pop_first()
        time, switched = handle_context_switch(timeline, time, last_pid, current.pid, cs_overhead)
        switches += switched

        # Admit processes that arrived during context switch
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        if current.start_time == -1:
            current.start_time = time

        # Step 4: Run for up to `quantum` ticks
        run_time = min(quantum, current.remaining)
        add_to_timeline(timeline, current.pid, time, time + run_time)
        time += run_time
        current.remaining -= run_time
        last_pid = current.pid

        # Step 5: Admit new arrivals BEFORE putting unfinished process back in queue
        while next_index < len(procs) and procs[next_index].arrival <= time:
            ready.add(procs[next_index])
            next_index += 1

        if current.remaining == 0:
            current.finish_time = time
            completed += 1
        else:
            ready.add(current)

    return calculate_metrics(f"Round-Robin (q={quantum})", procs, timeline, switches, cs_overhead)
