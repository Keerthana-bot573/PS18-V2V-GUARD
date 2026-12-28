import json
import os
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import LOG_FILE, SCENARIO_FILE, STATE_FILE

st.set_page_config(page_title="V2V-Guard", page_icon="🚛", layout="wide")

st.title("🚛 V2V-GUARD")
st.subheader("Vehicle-to-Vehicle Safety Monitoring System")
st.caption("Off-Highway Mining Vehicle Simulation (PS 18)")

# Sidebar controls
st.sidebar.title("Simulation Controls")
scenario_options = {
    "Blind Crossing": "blind_crossing",
    "Reversing Detection": "reversing",
    "Sudden Stop": "sudden_stop",
    "Route Conflict": "route_conflict",
}
selected_label = st.sidebar.selectbox("Select Safety Scenario", list(scenario_options.keys()))
selected_scenario = scenario_options[selected_label]

with open(SCENARIO_FILE, "w", encoding="utf-8") as f:
    json.dump({"scenario": selected_scenario}, f)

auto_refresh = st.sidebar.checkbox("Live Auto-Refresh", value=True)
refresh_rate = st.sidebar.slider("Refresh Interval (s)", 0.3, 2.0, 0.5, 0.1)

if not os.path.exists(STATE_FILE):
    st.warning("Simulator is not running yet. Open a second terminal and run: `python vehicle_simulator.py`")
    st.stop()

try:
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)
except (json.JSONDecodeError, OSError):
    time.sleep(0.1)
    st.rerun()

veh_a = state["vehicle_a"]
veh_b = state["vehicle_b"]
risk = state["risk"]
alert = state["alert"]
perf = state["performance"]

# Alert banner
if alert["level"] == "DANGER":
    st.error(f"🚨 **DANGER:** {alert['message']} — **Action:** {alert['action']}")
elif alert["level"] == "WARNING":
    st.warning(f"⚠️ **WARNING:** {alert['message']} — **Action:** {alert['action']}")
else:
    st.success(f"✅ **SAFE:** {alert['message']} — {alert['action']}")

# KPI row
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Distance Between Vehicles", f"{risk['distance']} m")
c2.metric("Risk Level", risk["risk"])
c3.metric("UDP Latency", f"{perf['latency_ms']} ms")
c4.metric("Packet Delivery (PDR)", f"{perf['packet_delivery']}%")
c5.metric("Avg GPS Error", f"{state.get('gps_error_m', 0.0)} m")

# Live 2D map
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=[veh_a["position"][0]], y=[veh_a["position"][1]],
    mode="markers+text", name=veh_a["id"],
    text=[f"A ({veh_a['speed']} km/h)"], textposition="top center",
    marker=dict(size=18, color="#1f77b4", symbol="square"),
))
fig.add_trace(go.Scatter(
    x=[veh_b["position"][0]], y=[veh_b["position"][1]],
    mode="markers+text", name=veh_b["id"],
    text=[f"B ({veh_b['speed']} km/h)"], textposition="bottom center",
    marker=dict(size=18, color="#d62728", symbol="diamond"),
))
fig.add_shape(type="line", x0=0, y0=50, x1=100, y1=50, line=dict(color="gray", dash="dot"))
fig.add_shape(type="line", x0=50, y0=0, x1=50, y1=100, line=dict(color="gray", dash="dot"))
fig.update_layout(
    title=f"Live Mining Site Map — Scenario: {selected_label}",
    xaxis=dict(range=[0, 100], title="X (metres)"),
    yaxis=dict(range=[0, 100], title="Y (metres)"),
    height=420,
)
st.plotly_chart(fig, use_container_width=True)

# Telemetry cards
col_a, col_b = st.columns(2)
with col_a:
    st.markdown(f"### 🚛 {veh_a['id']}")
    st.json(veh_a)
with col_b:
    st.markdown(f"### 🚚 {veh_b['id']}")
    st.json(veh_b)

# Recent logs
if os.path.exists(LOG_FILE):
    st.markdown("### 📊 Recent Telemetry & Performance Logs")
    df = pd.read_csv(LOG_FILE)
    st.dataframe(df.tail(10), use_container_width=True)

if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
