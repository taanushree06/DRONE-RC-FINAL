from PyQt6.QtCore import QObject, pyqtSignal
import json, os


class MissionController(QObject):
    mission_uploaded   = pyqtSignal(bool)
    mission_started    = pyqtSignal()
    mission_item_reached = pyqtSignal(int)
    mission_completed  = pyqtSignal()

    def __init__(self, mavlink_handler, parent=None):
        super().__init__(parent)
        self.mav      = mavlink_handler
        self.waypoints = []
        mavlink_handler.telemetry_received.connect(self._on_telemetry)

    def _on_telemetry(self, data: dict):
        t = data.get("msg_type")
        if t == "MISSION_ITEM_REACHED":
            self.mission_item_reached.emit(data.get("seq", 0))
        elif t == "MISSION_CURRENT":
            if data.get("seq", -1) == len(self.waypoints):
                self.mission_completed.emit()

    def load_from_file(self, path: str) -> bool:
        try:
            with open(path) as f:
                obj = json.load(f)
            self.waypoints = obj.get("waypoints", [])
            return True
        except Exception:
            return False

    def save_to_file(self, path: str):
        with open(path, "w") as f:
            json.dump({"waypoints": self.waypoints}, f, indent=2)

    def add_waypoint(self, lat: float, lon: float, alt: float,
                     hold: float = 0.0):
        self.waypoints.append(
            {"lat": lat, "lon": lon, "alt": alt, "hold": hold})

    def upload_mission(self):
        from pymavlink import mavutil
        if not self.mav._conn:
            return
        conn = self.mav._conn
        conn.mav.mission_count_send(
            conn.target_system, conn.target_component,
            len(self.waypoints))
        for i, wp in enumerate(self.waypoints):
            self.mav.send_waypoint(i, wp["lat"], wp["lon"], wp["alt"])
        self.mission_uploaded.emit(True)

    def start_mission(self):
        self.mav.set_mode("AUTO")
        self.mission_started.emit()

    def clear_mission(self):
        from pymavlink import mavutil
        if not self.mav._conn:
            return
        conn = self.mav._conn
        conn.mav.mission_clear_all_send(
            conn.target_system, conn.target_component)
        self.waypoints.clear()