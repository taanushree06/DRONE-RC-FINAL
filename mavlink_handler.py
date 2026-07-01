import threading
import time
from pymavlink import mavutil
from PyQt6.QtCore import QObject, pyqtSignal


class MAVLinkHandler(QObject):
    telemetry_received = pyqtSignal(dict)
    connection_changed = pyqtSignal(bool)
    error_occurred     = pyqtSignal(str)

    STREAM_RATE = 10  # Hz

    def __init__(self, parent=None):
        super().__init__(parent)
        self._conn    = None
        self._running = False
        self._thread  = None

    def connect(self, port: str, baud: int = 57600) -> bool:
        try:
            conn_str = f"serial:{port}:{baud}" \
                       if not port.startswith("udp") else port
            self._conn = mavutil.mavlink_connection(
                conn_str, autoreconnect=True)
            self._conn.wait_heartbeat(timeout=5)
            self._request_streams()
            self._running = True
            self._thread  = threading.Thread(
                target=self._read_loop, daemon=True)
            self._thread.start()
            self.connection_changed.emit(True)
            return True
        except Exception as e:
            self.error_occurred.emit(f"MAVLink connect failed: {e}")
            return False

    def disconnect(self):
        self._running = False
        if self._conn:
            self._conn.close()
        self.connection_changed.emit(False)

    def _request_streams(self):
        streams = [
            mavutil.mavlink.MAV_DATA_STREAM_ALL,
        ]
        for s in streams:
            self._conn.mav.request_data_stream_send(
                self._conn.target_system,
                self._conn.target_component,
                s, self.STREAM_RATE, 1)

    def _read_loop(self):
        while self._running:
            try:
                msg = self._conn.recv_match(blocking=True, timeout=1)
                if msg:
                    self._dispatch(msg)
            except Exception as e:
                self.error_occurred.emit(f"MAVLink read error: {e}")
                time.sleep(1)

    def _dispatch(self, msg):
        t    = msg.get_type()
        data = {}
        if t == "ATTITUDE":
            import math
            data = {
                "roll":  math.degrees(msg.roll),
                "pitch": math.degrees(msg.pitch),
                "yaw":   math.degrees(msg.yaw),
            }
        elif t == "GLOBAL_POSITION_INT":
            data = {
                "lat":      msg.lat / 1e7,
                "lon":      msg.lon / 1e7,
                "altitude": msg.alt  / 1000.0,
                "relative_alt": msg.relative_alt / 1000.0,
                "vx": msg.vx / 100.0,
                "vy": msg.vy / 100.0,
                "vz": msg.vz / 100.0,
                "ground_speed": (msg.vx**2 + msg.vy**2)**0.5 / 100.0,
            }
        elif t == "GPS_RAW_INT":
            data = {
                "gps_fix":    msg.fix_type,
                "satellites": msg.satellites_visible,
                "hdop":       msg.eph / 100.0,
            }
        elif t == "SYS_STATUS":
            data = {
                "voltage":    msg.voltage_battery / 1000.0,
                "current":    msg.current_battery / 100.0,
                "battery_pct": msg.battery_remaining,
            }
        elif t == "VFR_HUD":
            data = {
                "air_speed":    msg.airspeed,
                "ground_speed": msg.groundspeed,
                "altitude":     msg.alt,
                "climb":        msg.climb,
                "heading":      msg.heading,
            }
        elif t == "HEARTBEAT":
            data = {
                "armed": bool(msg.base_mode &
                              mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED),
                "flight_mode": self._decode_mode(
                    msg.custom_mode, msg.autopilot),
            }
        elif t == "RC_CHANNELS":
            data = {"rssi": msg.rssi}

        if data:
            data["protocol"] = "MAVLink"
            data["msg_type"] = t
            self.telemetry_received.emit(data)

    def _decode_mode(self, custom_mode, autopilot) -> str:
        mode_map = {
            0: "STABILIZE", 2: "ALT_HOLD", 3: "AUTO",
            4: "GUIDED",    5: "LOITER",   6: "RTL",
            9: "LAND",      16: "POSHOLD",
        }
        return mode_map.get(custom_mode, f"MODE_{custom_mode}")

    # ── Commands ─────────────────────────────────────────────
    def arm(self):
        self._conn.mav.command_long_send(
            self._conn.target_system,
            self._conn.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0, 1, 0,0,0,0,0,0)

    def disarm(self):
        self._conn.mav.command_long_send(
            self._conn.target_system,
            self._conn.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0, 0, 0,0,0,0,0,0)

    def set_mode(self, mode_name: str):
        mode_id = self._conn.mode_mapping().get(mode_name.upper())
        if mode_id is None:
            return
        self._conn.mav.set_mode_send(
            self._conn.target_system,
            mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
            mode_id)

    def return_to_home(self):
        self.set_mode("RTL")

    def send_waypoint(self, seq: int, lat: float, lon: float,
                      alt: float, command=None):
        if command is None:
            command = mavutil.mavlink.MAV_CMD_NAV_WAYPOINT
        self._conn.mav.mission_item_int_send(
            self._conn.target_system,
            self._conn.target_component,
            seq,
            mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
            command, 0, 1,
            0, 0, 0, 0,
            int(lat * 1e7), int(lon * 1e7), alt)