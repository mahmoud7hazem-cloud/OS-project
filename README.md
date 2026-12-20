# CPU Process Scheduling Simulator

A clean, beginner-friendly Python simulation split into **3 small files** (~260 lines total) comparing 6 CPU scheduling algorithms with context-switch overhead and Gantt chart visualization.

## Project Structure (3 Clean Files)
- **`scheduler.py`** — Core simulation engine (`pick_next`, `add_segment`, `simulate`) for all 6 algorithms:
  - **FCFS** (Non-Preemptive)
  - **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
  - **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
  - **Round-Robin** (Preemptive, configurable time quantum)
- **`charts.py`** — Prints formatted tables (`tabulate`) and saves the visual Gantt chart (`matplotlib`).
- **`main.py`** — Input `PROCESSES`, settings (`TIME_QUANTUM`, `CS_OVERHEAD`), and running all comparisons.

## How to Run
```bash
pip install -r requirements.txt
python main.py
```

Edit `TIME_QUANTUM`, `CS_OVERHEAD`, or `PROCESSES` at the top of `main.py` to test other workloads. Running `main.py` prints Gantt timelines, comparison & overhead tables, and saves `gantt_chart.png`.
