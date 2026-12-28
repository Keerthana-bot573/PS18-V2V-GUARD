import hashlib
import hmac
import json
import random
import socket
import time

from config import VEHICLE_A_PORT, VEHICLE_B_PORT, SECRET_KEY, MAX_PACKET_AGE_SEC


def sign_payload(payload: dict) -> str:
    """Create a lightweight HMAC-SHA256 signature for V2V authentication."""
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hmac.new(SECRET_KEY, raw, hashlib.sha256).hexdigest()[:16]


def verify_payload(payload: dict) -> bool:
    """Verify HMAC signature and reject stale/replayed packets."""
    sig = payload.get("sig")
    ts = payload.get("timestamp", 0)
    if not sig or (time.time() - ts) > MAX_PACKET_AGE_SEC:
        return False
    copy = {k: v for k, v in payload.items() if k != "sig"}
    return hmac.compare_digest(sig, sign_payload(copy))


class V2VCommunication:
    """Simulates peer-to-peer V2V telemetry exchange over local UDP sockets."""

    def __init__(self, drop_rate=0.02):
        self.drop_rate = drop_rate
        self.socket_a = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket_b = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self.socket_a.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket_b.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        self.socket_a.bind(("127.0.0.1", VEHICLE_A_PORT))
        self.socket_b.bind(("127.0.0.1", VEHICLE_B_PORT))

        self.socket_a.settimeout(0.05)
        self.socket_b.settimeout(0.05)

        self.sent_packets = 0
        self.received_packets = 0
        self.total_latency = 0.0

    def _send_and_receive(self, sender_sock, receiver_sock, target_port, data):
        payload = dict(data)
        payload["timestamp"] = time.time()
        payload["sig"] = sign_payload(payload)

        self.sent_packets += 1
        # Simulate occasional RF packet loss (dust/rock berm occlusion)
        if random.random() < self.drop_rate:
            return None, None

        t0 = time.perf_counter()
        sender_sock.sendto(json.dumps(payload).encode("utf-8"), ("127.0.0.1", target_port))

        try:
            raw, _ = receiver_sock.recvfrom(4096)
            latency_ms = (time.perf_counter() - t0) * 1000.0
            rx = json.loads(raw.decode("utf-8"))
            if verify_payload(rx):
                self.received_packets += 1
                self.total_latency += latency_ms
                return rx, latency_ms
        except socket.timeout:
            pass

        return None, None

    def exchange_data(self, vehicle_a, vehicle_b):
        """Bidirectional UDP telemetry exchange between Vehicle A and Vehicle B."""
        rx_a_at_b, lat_ab = self._send_and_receive(
            self.socket_a, self.socket_b, VEHICLE_B_PORT, vehicle_a
        )
        rx_b_at_a, lat_ba = self._send_and_receive(
            self.socket_b, self.socket_a, VEHICLE_A_PORT, vehicle_b
        )

        avg_latency = (
            self.total_latency / self.received_packets
            if self.received_packets > 0
            else 0.0
        )

        return {
            "rx_a": rx_a_at_b or vehicle_a,
            "rx_b": rx_b_at_a or vehicle_b,
            "sent_packets": self.sent_packets,
            "received_packets": self.received_packets,
            "average_latency": avg_latency,
            "last_latency_ms": round(lat_ab or lat_ba or 0.0, 2),
        }

    def close(self):
        self.socket_a.close()
        self.socket_b.close()
