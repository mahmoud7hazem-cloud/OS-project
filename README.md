# CPU Process Scheduling Simulator

A beginner-friendly Python simulation with a **modern interactive Web GUI** (`Streamlit`) comparing 6 CPU scheduling algorithms, context-switch overhead, and Gantt charts.

## Project Structure
- **`app.py`** — Interactive Web GUI (`Streamlit`): add/edit/delete processes live, adjust Round-Robin quantum & context-switch overhead sliders, and view live Gantt charts & metrics tables.
- **`scheduler.py`** — Ultra-simple simulation engine (~130 lines using plain lists `names`, `arrival`, `burst`, `priority`) for all 6 algorithms:
  - **FCFS** (Non-Preemptive)
  - **SJF** (Non-Preemptive) & **SRTF** (Preemptive SJF)
  - **Priority** (Non-Preemptive & Preemptive; `0` = highest priority)
  - **Round-Robin** (Preemptive, configurable time quantum)
- **`charts.py`** — Modern Gantt and comparison charts (`seaborn` + `matplotlib`).
- **`presentation.html`** — Interactive 17-slide HTML presentation with live Gantt charts & Chart.js visuals (open in any browser).
- **`explained/`** — Line-by-line commented study copies of every file (`app_explained.py`, `scheduler_explained.py`, `charts_explained.py`).

## Requirements
- `matplotlib`
- `pandas`
- `seaborn`
- `streamlit`

## How to Install & Run the UI

**One-line command (CMD / Bash):**
```bash
pip install matplotlib pandas seaborn streamlit && streamlit run app.py
```

**Or run separately (CMD / PowerShell / Bash):**
```bash
pip install matplotlib pandas seaborn streamlit
streamlit run app.py
```

> If `streamlit` is not recognized in your terminal, run `python -m streamlit run app.py` instead.

This automatically opens the interactive GUI in your browser!
