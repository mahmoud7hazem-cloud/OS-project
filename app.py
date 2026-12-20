"""Simple, Modern Web GUI for the CPU Process Scheduling Simulator (Streamlit).

Run with:
  streamlit run app.py
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from charts import draw_comparison_charts, draw_gantt_chart
from scheduler import ALGORITHMS, simulate

# Page title & wide layout
st.set_page_config(page_title="CPU Process Scheduling Simulator", page_icon="⚙️", layout="wide")
st.title("⚙️ CPU Process Scheduling Simulator")
st.caption("Add or edit processes below, adjust settings on the left, and compare all scheduling algorithms live.")

# --- Sidebar Controls ---
st.sidebar.header("Simulation Settings")
quantum = st.sidebar.slider("Round-Robin Time Quantum", min_value=1, max_value=10, value=4)
cs_overhead = st.sidebar.slider("Context-Switch Overhead (ticks)", min_value=0, max_value=5, value=1)
selected_algos = st.sidebar.multiselect("Algorithms to Compare", ALGORITHMS, default=ALGORITHMS)

# --- Interactive Process Input Table ---
st.subheader("1. Processes (Click '+' at bottom to add a process, or double-click any cell to edit)")
default_processes = pd.DataFrame([
    {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},
    {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},
    {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},
    {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},
    {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},
])

edited_df = st.data_editor(
    default_processes,
    num_rows="dynamic",
    width="stretch",
    column_config={
        "pid": st.column_config.TextColumn("Process ID", required=True),
        "arrival": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, default=0),
        "burst": st.column_config.NumberColumn("CPU Burst", min_value=1, step=1, default=4),
        "priority": st.column_config.NumberColumn("Priority (0 = highest)", min_value=0, step=1, default=1),
    },
)

# Convert valid rows from the table into our process list
processes = []
for _, row in edited_df.dropna().iterrows():
    pid = str(row["pid"]).strip()
    if pid != "" and int(row["burst"]) >= 1:
        processes.append({
            "pid": pid,
            "arrival": int(row["arrival"]),
            "burst": int(row["burst"]),
            "priority": int(row["priority"]),
        })

if len(processes) == 0 or len(selected_algos) == 0:
    st.warning("Add at least 1 valid process and select at least 1 algorithm to run the simulation.")
    st.stop()

# --- Run Simulations ---
results = []
for algo in selected_algos:
    results.append(simulate(processes, algo, quantum, cs_overhead))

sweep_results = []
for cs in (0, 1, 2):
    for algo in selected_algos:
        sweep_results.append(simulate(processes, algo, quantum, cs))

# --- Top Summary KPI Cards ---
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

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lowest Avg Wait", f"{best_wait['avg_wait']:.2f} ticks", best_wait["name"])
c2.metric("Lowest Avg Turnaround", f"{best_tat['avg_tat']:.2f} ticks", best_tat["name"])
c3.metric("Lowest Avg Response", f"{best_resp['avg_resp']:.2f} ticks", best_resp["name"])
c4.metric("Best CPU Utilization", f"{best_util['cpu_util']:.1f}%", best_util["name"])

# --- Visual Results Tabs ---
tab1, tab2, tab3 = st.tabs(["📊 Gantt Chart", "📋 Metrics Table", "📈 Comparison & CS Overhead"])

with tab1:
    gantt_fig = draw_gantt_chart(results, filename=None)
    st.pyplot(gantt_fig)
    plt.close(gantt_fig)

with tab2:
    table_df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    table_df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    st.dataframe(table_df, width="stretch", hide_index=True)

with tab3:
    cmp_fig = draw_comparison_charts(results, sweep_results, filename=None)
    st.pyplot(cmp_fig)
    plt.close(cmp_fig)

    st.subheader("Context-Switch Overhead Sweep (CS = 0, 1, 2)")
    sweep_df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    sweep_df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    st.dataframe(sweep_df, width="stretch", hide_index=True)
