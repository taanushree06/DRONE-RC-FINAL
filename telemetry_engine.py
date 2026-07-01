from PyQt6.QtCore import QObject, pyqtSignal
import time


class TelemetryEngine(QObject):
    # Granular signals — connect only what your widget needs
    attitude_updated      = pyqtSignal(float, float, float)  # roll pitch yaw
    gps_updated           = pyqtSignal(float, float, float, int)  # lat lon alt sats
    battery_updated       = pyqtSignal(float, float, float)  # V A %
    speed_updated         = pyqtSignal(float, float, float)  # ground air vspeed
    flight_mode_updated   = pyqtSignal(str, bool)            # mode armed
    rssi_updated          = pyqtSignal(int, int)             # rssi lq
    state_snapshot        = pyqtSignal(dict)                 # full state

    def __init__(self, parent=None):
        super().__init__(parent)
        self._state = {
            "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
            "lat": 0.0,  "lon": 0.0,
            "altitude": 0.0, "relative_alt": 0.0,
            "satellites": 0, "gps_fix": 0,
            "voltage": 0.0, "current": 0.0, "battery_pct": -1,
            "ground_speed": 0.0, "air_speed": 0.0, "vspeed": 0.0,
            "heading": 0.0, "flight_mode": "UNKNOWN", "armed": False,
            "rssi": 0, "link_quality": 0,
            "protocol": "NONE",
            "last_update": 0.0,
        }
        self._home = None

    def ingest(self, data: dict):
        """Feed raw telemetry dict from any protocol handler."""
        self._state.update(data)
        self._state["last_update"] = time.time()

        # Compute distance to home
        if self._home and self._state["lat"] and self._state["lon"]:
            self._state["distance_home"] = self._haversine(
                self._home[0], self._home[1],
                self._state["lat"], self._state["lon"])

        self._emit_signals(data)
        self.state_snapshot.emit(dict(self._state))

    def _emit_signals(self, data: dict):
        if any(k in data for k in ("roll", "pitch", "yaw")):
            self.attitude_updated.emit(
                self._state["roll"],
                self._state["pitch"],
                self._state["yaw"])

        if any(k in data for k in ("lat", "lon", "altitude", "satellites")):
            self.gps_updated.emit(
                self._state["lat"], self._state["lon"],
                self._state["altitude"], self._state["satellites"])

        if any(k in data for k in ("voltage", "current", "battery_pct")):
            self.battery_updated.emit(
                self._state["voltage"],
                self._state["current"],
                self._state["battery_pct"])

        if any(k in data for k in
               ("ground_speed", "air_speed", "vspeed", "climb")):
            self._state.setdefault("vspeed",
                data.get("climb", self._state.get("vspeed", 0.0)))
            self.speed_updated.emit(
                self._state["ground_speed"],
                self._state["air_speed"],
                self._state["vspeed"])

        if any(k in data for k in ("flight_mode", "armed")):
            self.flight_mode_updated.emit(
                self._state["flight_mode"], self._state["armed"])

        if any(k in data for k in ("rssi", "link_quality")):
            self.rssi_updated.emit(
                self._state["rssi"], self._state["link_quality"])

    def set_home(self):
        if self._state["lat"] and self._state["lon"]:
            self._home = (self._state["lat"], self._state["lon"])

    @property
    def state(self) -> dict:
        return dict(self._state)

    @staticmethod
    def _haversine(lat1, lon1, lat2, lon2) -> float:
        import math
        R = 6371000
        φ1, φ2 = math.radians(lat1), math.radians(lat2)
        dφ = math.radians(lat2 - lat1)
        dλ = math.radians(lon2 - lon1)
        a  = math.sin(dφ/2)**2 + \
             math.cos(φ1)*math.cos(φ2)*math.sin(dλ/2)**2
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))