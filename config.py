# V2V-GUARD CONFIGURATION

VEHICLE_A_PORT = 5001
VEHICLE_B_PORT = 5002

UPDATE_INTERVAL = 0.2  # seconds (5 Hz)

STATE_FILE = "state.json"
SCENARIO_FILE = "scenario.json"
LOG_FILE = "datasets/vehicle_logs.csv"

DEFAULT_SCENARIO = "blind_crossing"
SECRET_KEY = b"v2v-guard-mining-secret-key"
MAX_PACKET_AGE_SEC = 1.0  # Replay protection threshold
