"""Simple, Modern Web GUI for the CPU Process Scheduling Simulator (Streamlit).

Run with:
  streamlit run app.py
"""

from operator import itemgetter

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

if "processes_df" not in st.session_state:
    st.session_state["processes_df"] = pd.DataFrame([
        {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},
        {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},
        {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},
        {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},
        {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},
    ])

edited_df = st.data_editor(
    st.session_state["processes_df"],
    key="process_editor",
    num_rows="dynamic",
    width="stretch",
    column_config={
        "pid": st.column_config.TextColumn("Process ID"),
        "arrival": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, default=0),
        "burst": st.column_config.NumberColumn("CPU Burst", min_value=0, step=1, default=0),
        "priority": st.column_config.NumberColumn("Priority (0 = highest)", min_value=0, step=1, default=0),
    },
)

# Auto-fill newly added rows with P(n+1) and 0 defaults
if st.session_state["process_editor"]["added_rows"] and edited_df["pid"].isna().any():
    nums = [int(str(p)[1:]) for p in edited_df["pid"].dropna() if str(p).upper().startswith("P") and str(p)[1:].isdigit()]
    edited_df["pid"] = edited_df["pid"].fillna(f"P{max(nums + [len(edited_df) - 1]) + 1}")
    edited_df[["arrival", "burst", "priority"]] = edited_df[["arrival", "burst", "priority"]].fillna(0).astype(int)
    st.session_state["processes_df"] = edited_df.reset_index(drop=True)
    st.rerun()

# Keep only rows with a non-empty Process ID and CPU Burst >= 1
valid_df = edited_df.dropna().copy()
valid_df["pid"] = valid_df["pid"].astype(str).str.strip()
valid_df = valid_df[valid_df["pid"] != ""]
for col in ("arrival", "burst", "priority"):
    valid_df[col] = valid_df[col].astype(int)

if (valid_df["burst"] < 1).any():
    st.caption("ℹ️ Processes with CPU Burst = 0 are skipped until you set a burst of at least 1.")

active_df = valid_df[valid_df["burst"] >= 1]
names = active_df["pid"].tolist()
arrival = active_df["arrival"].tolist()
burst = active_df["burst"].tolist()
priority = active_df["priority"].tolist()

if not names or not selected_algos:
    st.warning("Add at least 1 valid process and select at least 1 algorithm to run the simulation.")
    st.stop()

# --- Run Simulations ---
results = [simulate(algo, names, arrival, burst, priority, quantum, cs_overhead) for algo in selected_algos]
sweep_results = [simulate(algo, names, arrival, burst, priority, quantum, cs) for cs in (0, 1, 2) for algo in selected_algos]

# --- Top Summary KPI Cards ---
best_wait = min(results, key=itemgetter("avg_wait"))
best_tat = min(results, key=itemgetter("avg_tat"))
best_resp = min(results, key=itemgetter("avg_resp"))
best_util = max(results, key=itemgetter("cpu_util"))

c1, c2, c3, c4 = st.columns(4)
c1.metric("Lowest Avg Wait", f"{best_wait['avg_wait']:.2f} ticks", best_wait["name"])
c2.metric("Lowest Avg Turnaround", f"{best_tat['avg_tat']:.2f} ticks", best_tat["name"])
c3.metric("Lowest Avg Response", f"{best_resp['avg_resp']:.2f} ticks", best_resp["name"])
c4.metric("Best CPU Utilization", f"{best_util['cpu_util']:.1f}%", best_util["name"])

# --- Visual Results Tabs ---
tab1, tab2, tab3 = st.tabs(["📊 Gantt Chart", "📋 Metrics Table", "📈 Comparison & CS Overhead"])

with tab1:
    gantt_fig = draw_gantt_chart(results)
    st.pyplot(gantt_fig)
    plt.close(gantt_fig)

with tab2:
    table_df = pd.DataFrame(results)[["name", "avg_wait", "avg_tat", "avg_resp", "makespan", "cpu_util", "switches", "cs_pct"]]
    table_df.columns = ["Algorithm", "Avg Wait", "Avg TAT", "Avg Resp", "Makespan", "CPU Util %", "Switches", "CS Ov %"]
    st.dataframe(table_df, width="stretch", hide_index=True)

with tab3:
    cmp_fig = draw_comparison_charts(results, sweep_results)
    st.pyplot(cmp_fig)
    plt.close(cmp_fig)

    st.subheader("Context-Switch Overhead Sweep (CS = 0, 1, 2)")
    sweep_df = pd.DataFrame(sweep_results)[["name", "cs_overhead", "switches", "makespan", "avg_wait", "cpu_util"]]
    sweep_df.columns = ["Algorithm", "CS Cost", "Switches", "Makespan", "Avg Wait", "CPU Util %"]
    st.dataframe(sweep_df, width="stretch", hide_index=True)
