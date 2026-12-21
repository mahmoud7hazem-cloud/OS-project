"""EXPLAINED VERSION of app.py — Every line has a plain-English comment!

Run with:
  streamlit run explained/app_explained.py
"""

from operator import itemgetter     # Clean way to pick min/max dict by key without using lambdas

import matplotlib.pyplot as plt     # Used to close matplotlib figures after displaying them
import pandas as pd                 # Used to create the editable process table and result tables
import streamlit as st              # Web GUI library that turns Python scripts into interactive apps

# Import chart functions and simulation functions from our explained study copies.
from charts_explained import draw_comparison_charts, draw_gantt_chart
from scheduler_explained import ALGORITHMS, simulate

# Configure the browser tab title, icon, and full-width layout.
st.set_page_config(page_title="CPU Process Scheduling Simulator", page_icon="⚙️", layout="wide")
st.title("⚙️ CPU Process Scheduling Simulator")
st.caption("Add or edit processes below, adjust settings on the left, and compare all scheduling algorithms live.")

# --- Sidebar Controls (left settings panel) ---
st.sidebar.header("Simulation Settings")
quantum = st.sidebar.slider("Round-Robin Time Quantum", min_value=1, max_value=10, value=4)
cs_overhead = st.sidebar.slider("Context-Switch Overhead (ticks)", min_value=0, max_value=5, value=1)
selected_algos = st.sidebar.multiselect("Algorithms to Compare", ALGORITHMS, default=ALGORITHMS)

# --- Interactive Process Input Table ---
st.subheader("1. Processes (Click '+' at bottom to add a process, or double-click any cell to edit)")

# Store initial sample processes in session_state so newly auto-filled rows persist cleanly.
if "processes_df" not in st.session_state:
    st.session_state["processes_df"] = pd.DataFrame([
        {"pid": "P1", "arrival": 0, "burst": 8, "priority": 2},
        {"pid": "P2", "arrival": 1, "burst": 4, "priority": 3},
        {"pid": "P3", "arrival": 2, "burst": 9, "priority": 1},
        {"pid": "P4", "arrival": 3, "burst": 5, "priority": 2},
        {"pid": "P5", "arrival": 4, "burst": 2, "priority": 0},
    ])

# Render an interactive spreadsheet table where the user can add, edit, or delete processes.
edited_df = st.data_editor(
    st.session_state["processes_df"],  # Current rows shown in the table
    key="process_editor",              # Key lets us detect when a new row was added
    num_rows="dynamic",                # Enables '+' to add rows and row deletion
    width="stretch",                   # Stretches table across full page width
    column_config={                    # Sets friendly column labels and 0 defaults for new rows
        "pid": st.column_config.TextColumn("Process ID"),
        "arrival": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, default=0),
        "burst": st.column_config.NumberColumn("CPU Burst", min_value=0, step=1, default=0),
        "priority": st.column_config.NumberColumn("Priority (0 = highest)", min_value=0, step=1, default=0),
    },
)

# If the user clicked '+' to add a row, auto-fill its Process ID as P(n+1) and numbers as 0.
if st.session_state["process_editor"]["added_rows"] and edited_df["pid"].isna().any():
    nums = [int(str(p)[1:]) for p in edited_df["pid"].dropna() if str(p).upper().startswith("P") and str(p)[1:].isdigit()]
    edited_df["pid"] = edited_df["pid"].fillna(f"P{max(nums + [len(edited_df) - 1]) + 1}")
    edited_df[["arrival", "burst", "priority"]] = edited_df[["arrival", "burst", "priority"]].fillna(0).astype(int)
    st.session_state["processes_df"] = edited_df.reset_index(drop=True)
    st.rerun()

# Clean the table and keep only processes with a non-empty ID and CPU Burst >= 1.
valid_df = edited_df.dropna().copy()
valid_df["pid"] = valid_df["pid"].astype(str).str.strip()
valid_df = valid_df[valid_df["pid"] != ""]
for col in ("arrival", "burst", "priority"):
    valid_df[col] = valid_df[col].astype(int)

if (valid_df["burst"] < 1).any():
    st.caption("ℹ️ Processes with CPU Burst = 0 are skipped until you set a burst of at least 1.")

# Pull the 4 plain parallel lists (`names`, `arrival`, `burst`, `priority`) for processes with burst >= 1.
active_df = valid_df[valid_df["burst"] >= 1]
names = active_df["pid"].tolist()
arrival = active_df["arrival"].tolist()
burst = active_df["burst"].tolist()
priority = active_df["priority"].tolist()

# Stop cleanly with a warning if no valid processes or algorithms are selected.
if not names or not selected_algos:
    st.warning("Add at least 1 valid process and select at least 1 algorithm to run the simulation.")
    st.stop()

# --- Run Simulations ---
results = [simulate(algo, names, arrival, burst, priority, quantum, cs_overhead) for algo in selected_algos]
sweep_results = [simulate(algo, names, arrival, burst, priority, quantum, cs) for cs in (0, 1, 2) for algo in selected_algos]

# --- Top Summary KPI Cards ---
best_wait = min(results, key=itemgetter("avg_wait"))  # Algorithm with lowest average waiting time
best_tat = min(results, key=itemgetter("avg_tat"))    # Algorithm with lowest average turnaround time
best_resp = min(results, key=itemgetter("avg_resp"))  # Algorithm with lowest average response time
best_util = max(results, key=itemgetter("cpu_util"))  # Algorithm with highest CPU utilization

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
