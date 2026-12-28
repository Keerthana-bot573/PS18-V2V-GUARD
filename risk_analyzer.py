from gps_tracker import calculate_distance


def analyze_risk(vehicle_a, vehicle_b, scenario):
    """Evaluate collision risk across all four off-highway mining safety scenarios."""
    distance = calculate_distance(vehicle_a["position"], vehicle_b["position"])
    risk = "LOW"
    recommendation = "Vehicles can continue safely."
    warning = "No immediate threat detected."

    if scenario == "blind_crossing":
        if distance < 25:
            risk = "HIGH"
            warning = "Vehicles approaching blind crossing."
            recommendation = "Reduce speed immediately and give way at intersection."
        elif distance < 45:
            risk = "MEDIUM"
            warning = "Approaching blind intersection with nearby haul truck."
            recommendation = "Prepare to yield and confirm right-of-way."

    elif scenario == "reversing":
        reversing = (
            vehicle_a["direction"] == "REVERSE" or vehicle_b["direction"] == "REVERSE"
        )
        if reversing and distance < 30:
            risk = "HIGH"
            warning = "Reversing heavy vehicle in close proximity."
            recommendation = "Halt reversing maneuver and maintain safe clearance."
        elif reversing and distance < 50:
            risk = "MEDIUM"
            warning = "Reversing vehicle detected ahead."
            recommendation = "Maintain safe distance and sound horn."

    elif scenario == "sudden_stop":
        stopped = (
            vehicle_a["status"] == "EMERGENCY_STOP"
            or vehicle_b["status"] == "EMERGENCY_STOP"
        )
        if stopped and distance < 30:
            risk = "HIGH"
            warning = "Sudden stop detected ahead!"
            recommendation = "Apply brakes immediately to avoid rear-end collision."
        elif stopped and distance < 55:
            risk = "MEDIUM"
            warning = "Lead vehicle has stopped on haul road."
            recommendation = "Decelerate and prepare to stop."

    elif scenario == "route_conflict":
        if distance < 25:
            risk = "HIGH"
            warning = "Head-on route conflict on single-lane haul road."
            recommendation = "Stop immediately; lower-priority vehicle must pull into lay-by."
        elif distance < 50:
            risk = "MEDIUM"
            warning = "Route conflict detected on restricted road section."
            recommendation = "Coordinate vehicle movement and reduce speed."

    return {
        "distance": distance,
        "risk": risk,
        "warning": warning,
        "recommendation": recommendation,
    }
