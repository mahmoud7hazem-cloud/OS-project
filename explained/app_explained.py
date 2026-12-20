"""EXPLAINED VERSION of app.py — Every single line has a plain-English comment!

Run with:
  streamlit run explained/app_explained.py
"""

import matplotlib.pyplot as plt   # Used to close matplotlib figures after displaying them
import pandas as pd               # Used to create the editable process table and result tables
import streamlit as st            # Web GUI library that turns Python scripts into interactive apps

# Import chart functions and simulation functions from our explained study copies.
from charts_explained import draw_comparison_charts, draw_gantt_chart
from scheduler_explained import ALGORITHMS, simulate

# Configure the browser tab title, icon, and full-width layout.
st.set_page_config(page_title="CPU Process Scheduling Simulator", page_icon="⚙️", layout="wide")
# Display the big page heading at the top of the app.
st.title("⚙️ CPU Process Scheduling Simulator")
# Display a short helper subtitle right under the title.
st.caption("Add or edit processes below, adjust settings on the left, and compare all scheduling algorithms live.")

# --- Sidebar Controls (the left settings panel) ---
st.sidebar.header("Simulation Settings")
# Slider from 1 to 10 (starting at 4) for Round-Robin time quantum.
quantum = st.sidebar.slider("Round-Robin Time Quantum", min_value=1, max_value=10, value=4)
# Slider from 0 to 5 (starting at 1) for Context-Switch Overhead.
cs_overhead = st.sidebar.slider("Context-Switch Overhead (ticks)", min_value=0, max_value=5, value=1)
# Multi-select dropdown letting the user turn specific algorithms on or off.
selected_algos = st.sidebar.multiselect("Algorithms to Compare", ALGORITHMS, default=ALGORITHMS)

# --- Interactive Process Input Table ---
st.subheader("1. Processes (Click '+' at bottom to add a process, or double-click any cell to edit)")
# Starting sample processes loaded into the editable table by default.
default_processes = pd.DataFrame([
    {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},
    {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},
    {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},
    {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},
    {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},
])

# Render an interactive spreadsheet table where the user can add, edit, or delete processes!
edited_df = st.data_editor(
    default_processes,            # Initial rows shown in the table
    num_rows="dynamic",           # Allows clicking '+' to add rows or selecting rows to delete
    width="stretch",     # Stretches the table cleanly across the full page width
    column_config={               # Sets nice labels and prevents invalid numbers (like burst = 0)
        "pid": st.column_config.TextColumn("Process ID", required=True),
        "arrival": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, default=0),
        "burst": st.column_config.NumberColumn("CPU Burst", min_value=1, step=1, default=4),
        "priority": st.column_config.NumberColumn("Priority (0 = highest)", min_value=0, step=1, default=1),
    },
)

# Convert every valid row from the edited table into the list of dicts expected by simulate().
processes = []
for _, row in edited_df.dropna().iterrows():  # dropna() skips half-filled new rows while typing
    pid = str(row["pid"]).strip()
    if pid != "" and int(row["burst"]) >= 1:
        processes.append({
            "pid": pid,
            "arrival": int(row["arrival"]),
            "burst": int(row["burst"]),
            "priority": int(row["priority"]),
        })

# Show a friendly message and stop if the user deleted all processes or unchecked all algorithms.
if len(processes) == 0 or len(selected_algos) == 0:
    st.warning("Add at least 1 valid process and select at least 1 algorithm to run the simulation.")
    st.stop()

# --- Run Simulations ---
# Run every selected algorithm using the current slider values.
results = []
for algo in selected_algos:
    results.append(simulate(processes, algo, quantum, cs_overhead))

# Also run a sweep at CS = 0, 1, and 2 ticks to draw the Context-Switch Overhead impact curve.
sweep_results = []
for cs in (0, 1, 2):
    for algo in selected_algos:
        sweep_results.append(simulate(processes, algo, quantum, cs))

# --- Top Summary KPI Cards ---
# Find the winning algorithm for each of the 4 key OS metrics.
best_wait = results[0]
best_tat = results[0]
best_resp = results[0]
best_util = results[0]
for r in results:
    if r["avg_wait"] < best_wait["avg_wait"]:
        best_wait = r
    if r["avg_tat"] < best_tat["avg_tat"]:
        best_tat = r
    if r["avg_resp"] < best_resp["avg_resp"]:
        best_resp = r
    if r["cpu_util"] > best_util["cpu_util"]:
        best_util = r

# Create 4 equal side-by-side columns for the KPI dashboard cards.
c1, c2, c3, c4 = st.columns(4)
c1.metric("Lowest Avg Wait", f"{best_wait['avg_wait']:.2f} ticks", best_wait["name"])
c2.metric("Lowest Avg Turnaround", f"{best_tat['avg_tat']:.2f} ticks", best_tat["name"])
c3.metric("Lowest Avg Response", f"{best_resp['avg_resp']:.2f} ticks", best_resp["name"])
c4.metric("Best CPU Utilization", f"{best_util['cpu_util']:.1f}%", best_util["name"])

# --- Visual Results Tabs ---
# Organize the outputs into 3 clean clickable tabs.
tab1, tab2, tab3 = st.tabs(["📊 Gantt Chart", "📋 Metrics Table", "📈 Comparison & CS Overhead"])

# Tab 1: Draw the Gantt chart figure (`filename=None` returns the figure instead of saving a file).
with tab1:
    gantt_fig = draw_gantt_chart(results, filename=None)
    st.pyplot(gantt_fig)   # Display the matplotlib figure right inside the web page
    plt.close(gantt_fig)   # Free memory

# Tab 2: Show the full sortable performance metrics table.
with tab2:
    table_df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    table_df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    st.dataframe(table_df, width="stretch", hide_index=True)

# Tab 3: Show the 2-panel comparison charts AND the CS = 0, 1, 2 overhead sweep table.
with tab3:
    cmp_fig = draw_comparison_charts(results, sweep_results, filename=None)
    st.pyplot(cmp_fig)
    plt.close(cmp_fig)

    st.subheader("Context-Switch Overhead Sweep (CS = 0, 1, 2)")
    sweep_df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    sweep_df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    st.dataframe(sweep_df, width="stretch", hide_index=True)
