def evaluate_performance(sent, received, average_latency):
    """Compute V2V packet delivery ratio (PDR) and average latency."""
    reliability = (received / sent) * 100.0 if sent > 0 else 0.0

    return {
        "sent_packets": sent,
        "received_packets": received,
        "packet_delivery": round(reliability, 2),
        "latency_ms": round(average_latency, 2),
    }
