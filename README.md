# CPU Process Scheduling Simulator

A clean, single-file Python simulation (`main.py`, ~214 lines) comparing 6 CPU scheduling algorithms with context-switch overhead and Gantt chart visualization.

## Algorithms Included
- **FCFS** (Non-Preemptive)
- **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
- **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
- **Round-Robin** (Preemptive, configurable time quantum)

## How to Run
```bash
pip install -r requirements.txt
python main.py
```

Edit `TIME_QUANTUM`, `CS_OVERHEAD`, or `PROCESSES` at the top of `main.py` to test other inputs. Running `main.py` prints Gantt timelines, comparison tables, context-switch overhead impact (`CS = 0, 1, 2`), and saves `gantt_chart.png`.
