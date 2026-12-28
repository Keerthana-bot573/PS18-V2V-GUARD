import csv
import json
import os
import time

from alert_manager import generate_alert
from communication import V2VCommunication
from config import (
    DEFAULT_SCENARIO,
    LOG_FILE,
    SCENARIO_FILE,
    STATE_FILE,
    UPDATE_INTERVAL,
)
from gps_tracker import add_gps_noise, calculate_distance
from performance_evaluator import evaluate_performance
from risk_analyzer import analyze_risk


def get_active_scenario():
    if os.path.exists(SCENARIO_FILE):
        try:
            with open(SCENARIO_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("scenario", DEFAULT_SCENARIO)
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_SCENARIO


def get_vehicle_data(scenario, elapsed):
    """Generate simulated trajectories for Vehicle A and Vehicle B."""
    t = elapsed % 40

    if scenario == "blind_crossing":
        pos_a = [10 + (t * 2.0) % 85, 50.0]
        pos_b = [50.0, 10 + (t * 2.0) % 85]
        a = {"id": "Vehicle A (Haul Truck)", "position": pos_a, "speed": 32, "direction": "EAST", "status": "MOVING"}
        b = {"id": "Vehicle B (Haul Truck)", "position": pos_b, "speed": 30, "direction": "NORTH", "status": "MOVING"}

    elif scenario == "reversing":
        pos_a = [max(20.0, 80.0 - t * 1.8), 50.0]
        pos_b = [min(70.0, 15.0 + t * 1.2), 50.0]
        a = {"id": "Vehicle A (Haul Truck)", "position": pos_a, "speed": 12, "direction": "REVERSE", "status": "REVERSING"}
        b = {"id": "Vehicle B (Service Van)", "position": pos_b, "speed": 22, "direction": "EAST", "status": "MOVING"}

    elif scenario == "sudden_stop":
        stopped = t >= 12
        pos_a = [60.0 if stopped else 30.0 + t * 2.5, 50.0]
        pos_b = [min(58.0, 5.0 + t * 2.8), 50.0]
        a = {
            "id": "Vehicle A (Haul Truck)",
            "position": pos_a,
            "speed": 0 if stopped else 35,
            "direction": "EAST",
            "status": "EMERGENCY_STOP" if stopped else "MOVING",
        }
        b = {"id": "Vehicle B (Haul Truck)", "position": pos_b, "speed": 38, "direction": "EAST", "status": "MOVING"}

    else:  # route_conflict
        pos_a = [min(85.0, 10.0 + t * 2.0), 50.0]
        pos_b = [max(15.0, 90.0 - t * 2.0), 50.0]
        a = {"id": "Vehicle A (Haul Truck)", "position": pos_a, "speed": 28, "direction": "EAST", "status": "MOVING"}
        b = {"id": "Vehicle B (Haul Truck)", "position": pos_b, "speed": 28, "direction": "WEST", "status": "MOVING"}

    # Add realistic GPS noise while preserving ground-truth error measurement
    true_a, true_b = a["position"], b["position"]
    a["position"] = add_gps_noise(true_a, sigma=0.4)
    b["position"] = add_gps_noise(true_b, sigma=0.4)
    pos_error = round(
        (calculate_distance(true_a, a["position"]) + calculate_distance(true_b, b["position"])) / 2.0,
        2,
    )
    return a, b, pos_error


def init_csv_log():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp", "scenario", "vehicle_a_pos", "vehicle_b_pos",
                "distance_m", "risk_level", "alert_level", "latency_ms",
                "packet_delivery_pct", "gps_error_m"
            ])


def run_simulator():
    init_csv_log()
    comm = V2VCommunication(drop_rate=0.02)
    start_time = time.time()
    print("V2V-Guard Simulator running... Press Ctrl+C to stop.")

    try:
        while True:
            elapsed = time.time() - start_time
            scenario = get_active_scenario()
            veh_a, veh_b, pos_error = get_vehicle_data(scenario, elapsed)

            comm_res = comm.exchange_data(veh_a, veh_b)
            risk_data = analyze_risk(comm_res["rx_a"], comm_res["rx_b"], scenario)
            alert = generate_alert(risk_data)
            perf = evaluate_performance(
                comm_res["sent_packets"],
                comm_res["received_packets"],
                comm_res["average_latency"],
            )

            state = {
                "timestamp": time.strftime("%H:%M:%S"),
                "scenario": scenario,
                "vehicle_a": comm_res["rx_a"],
                "vehicle_b": comm_res["rx_b"],
                "risk": risk_data,
                "alert": alert,
                "performance": perf,
                "gps_error_m": pos_error,
            }

            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(state, f, indent=2)

            with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    state["timestamp"], scenario, veh_a["position"], veh_b["position"],
                    risk_data["distance"], risk_data["risk"], alert["level"],
                    perf["latency_ms"], perf["packet_delivery"], pos_error
                ])

            time.sleep(UPDATE_INTERVAL)
    except KeyboardInterrupt:
        print("\nStopping V2V-Guard Simulator...")
    finally:
        comm.close()


if __name__ == "__main__":
    run_simulator()
