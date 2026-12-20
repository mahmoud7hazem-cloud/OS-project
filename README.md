# Process Scheduling Simulation

A beginner-friendly Python simulation comparing CPU scheduling algorithms, context-switch overhead, and Gantt charts using standard Python libraries (`collections.deque`, `tabulate`, and `matplotlib`).

## Project Structure (3 Simple Files)

1. **`algorithms.py`** — Plain, step-by-step implementations of `Process`, `ReadyQueue`, context switching, metrics, and all 6 scheduling algorithms:
   - **FCFS** (`fcfs`) — Non-Preemptive
   - **SJF** (`sjf_non_preemptive`) & **SRTF** (`sjf_preemptive`)
   - **Priority Scheduling** (`priority_non_preemptive` & `priority_preemptive`)
   - **Round-Robin** (`round_robin`)
2. **`visualize.py`** — Prints clean tables (`tabulate`) and saves visual Gantt & overhead charts (`matplotlib`).
3. **`main.py`** — Runs all algorithms, compares context-switch overhead (`CS = 0, 1, 2`), and generates `gantt_chart.png` and `overhead_impact.png`.

## Setup & Run

```bash
pip install -r requirements.txt
python3 main.py
```

Edit `TIME_QUANTUM`, `CS_OVERHEAD`, or `get_sample_processes()` at the top of `main.py` to test different workloads.
