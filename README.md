# CPU Process Scheduling Simulator

A beginner-friendly Python simulation split into **3 clean files** comparing 6 CPU scheduling algorithms with context-switch overhead, `pandas` + `tabulate` tables, and `seaborn` charts.

## Project Structure (3 Clean Files)
- **`scheduler.py`** — Simple, step-by-step simulation engine for all 6 algorithms (no `lambda`s or advanced Python tricks):
  - **FCFS** (Non-Preemptive)
  - **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
  - **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
  - **Round-Robin** (Preemptive, configurable time quantum)
- **`charts.py`** — Clean tables (`pandas` + `tabulate`) and modern charts (`seaborn` + `matplotlib`).
- **`main.py`** — Input `PROCESSES`, settings (`TIME_QUANTUM`, `CS_OVERHEAD`), and running all comparisons.
- **`explained/`** — Line-by-line commented study copies of every file (`scheduler_explained.py`, `charts_explained.py`, `main_explained.py`) for easy reading and exam/viva prep.

## How to Run
```bash
pip install -r requirements.txt
python main.py
```

Running `main.py` prints Gantt timelines, comparison & overhead tables, and saves **`gantt_chart.png`** and **`comparison_charts.png`**.
