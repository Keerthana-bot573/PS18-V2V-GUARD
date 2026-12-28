# PS 18 — V2V-Guard: Vehicle-to-Vehicle Connectivity for Off-Highway Vehicles

A Python + UDP + Streamlit simulation of a Vehicle-to-Vehicle (V2V) collision avoidance system for open-pit mining vehicles.

## Features
- **Operating Environment:** Open-pit mining haul roads
- **Telemetry & Positioning:** 2D GPS coordinates with simulated RTK-GNSS noise, speed, direction, and status
- **V2V Communication:** Localhost UDP socket packet exchange with HMAC-SHA256 authentication and replay protection
- **4 Safety Scenarios:** Blind Crossing, Reversing Detection, Sudden Stop, Route Conflict
- **Live Dashboard:** Streamlit + Plotly real-time map, actionable alerts, and performance metrics (latency, PDR, GPS error)

## Quick Start (VS Code)
1. Extract the ZIP and open `PS18_V2V_Guard` in VS Code.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Open **Terminal 1** and start the V2V simulator:
   ```bash
   python vehicle_simulator.py
   ```
5. Open **Terminal 2** and launch the Streamlit dashboard:
   ```bash
   streamlit run app.py
   ```
