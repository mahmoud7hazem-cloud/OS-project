# CPU Process Scheduling Simulator

A beginner-friendly Python simulation with a **modern interactive Web GUI** (`Streamlit`) comparing 6 CPU scheduling algorithms, context-switch overhead, and Gantt charts.

## Project Structure
- **`app.py`** — Interactive Web GUI (`Streamlit`): add/edit/delete processes live, adjust Round-Robin quantum & context-switch overhead sliders, and view live Gantt charts & metrics tables.
- **`scheduler.py`** — Simple, step-by-step simulation engine for all 6 algorithms (no `lambda`s or advanced Python tricks):
  - **FCFS** (Non-Preemptive)
  - **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
  - **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
  - **Round-Robin** (Preemptive, configurable time quantum)
- **`charts.py`** — Clean tables (`pandas` + `tabulate`) and modern charts (`seaborn` + `matplotlib`).
- **`main.py`** — Optional terminal runner that prints tables and saves `gantt_chart.png` and `comparison_charts.png`.
- **`explained/`** — Line-by-line commented study copies of every file (`app_explained.py`, `scheduler_explained.py`, `charts_explained.py`, `main_explained.py`).

## How to Run the GUI (Recommended)
```bash
pip install -r requirements.txt
streamlit run app.py
```
This automatically opens the interactive GUI in your browser!

## Or Run in Terminal Only
```bash
python main.py
```
