# Keys are zero-based S7 holding register addresses. Airing uses coil 0.
CONTROL_MAX = {3: 2, 4: 4, 5: 1, 6: 99, 7: 1, 8: 2, "airing": 1}

DOMAIN = "provent_s7"
DEFAULT_DEVICE_NAME = "Rekuperator PRO-VENT"
DEFAULTS = {"port": 502, "web_port": 80, "unit": 1, "interval": 5}
