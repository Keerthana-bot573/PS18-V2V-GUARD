def generate_alert(risk_data):
    """Convert risk analysis output into structured dashboard alerts."""
    risk = risk_data["risk"]

    if risk == "HIGH":
        return {
            "level": "DANGER",
            "message": risk_data["warning"],
            "action": risk_data["recommendation"],
        }
    elif risk == "MEDIUM":
        return {
            "level": "WARNING",
            "message": risk_data["warning"],
            "action": risk_data["recommendation"],
        }
    else:
        return {
            "level": "SAFE",
            "message": "No immediate collision risk.",
            "action": "Continue monitoring.",
        }
