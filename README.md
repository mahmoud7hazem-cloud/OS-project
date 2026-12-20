# CPU Process Scheduling Simulator

A clean, beginner-friendly Python simulation split into **3 small files** (~330 lines total) comparing 6 CPU scheduling algorithms with context-switch overhead and publication-style charts.

## Project Structure (3 Clean Files)
- **`scheduler.py`** — Core simulation engine (`pick_next`, `add_segment`, `simulate`) for all 6 algorithms:
  - **FCFS** (Non-Preemptive)
  - **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
  - **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
  - **Round-Robin** (Preemptive, configurable time quantum)
- **`charts.py`** — Prints rounded terminal tables (`tabulate`) and saves modern `matplotlib` visuals (`gantt_chart.png` and `comparison_charts.png`).
- **`main.py`** — Input `PROCESSES`, settings (`TIME_QUANTUM`, `CS_OVERHEAD`), and running all comparisons.

## How to Run
```bash
pip install -r requirements.txt
python main.py
```

Edit `TIME_QUANTUM`, `CS_OVERHEAD`, or `PROCESSES` at the top of `main.py` to test other workloads. Running `main.py` prints Gantt timelines, comparison & overhead tables, and saves **`gantt_chart.png`** and **`comparison_charts.png`**.
