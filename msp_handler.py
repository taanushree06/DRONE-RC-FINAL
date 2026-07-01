import serial
import threading
import struct
import time
from PyQt6.QtCore import QObject, pyqtSignal

MSP_ATTITUDE        = 108
MSP_ALTITUDE        = 109
MSP_RAW_GPS         = 106
MSP_ANALOG          = 110
MSP_STATUS          = 101
MSP_RC              = 105
MSP_SET_RAW_RC      = 200
MSP_ARM             = 214
MSP_DISARM          = 215
MSP_SET_FLIGHT_MODE = 202


class MSPHandler(QObject):
    telemetry_received = pyqtSignal(dict)
    connection_changed = pyqtSignal(bool)
    error_occurred     = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._serial   = None
        self._running  = False
        self._lock     = threading.Lock()
        self._thread   = None

    # ── Connection ──────────────────────────────────────────
    def connect(self, port: str, baud: int = 115200) -> bool:
        try:
            self._serial = serial.Serial(port, baud, timeout=1)
            self._running = True
            self._thread = threading.Thread(
                target=self._read_loop, daemon=True)
            self._thread.start()
            self.connection_changed.emit(True)
            return True
        except serial.SerialException as e:
            self.error_occurred.emit(f"MSP connect failed: {e}")
            return False

    def disconnect(self):
        self._running = False
        if self._serial and self._serial.is_open:
            self._serial.close()
        self.connection_changed.emit(False)

    # ── Frame builder ────────────────────────────────────────
    def _build_frame(self, cmd: int, data: bytes = b"") -> bytes:
        size = len(data)
        chk  = size ^ cmd
        for b in data:
            chk ^= b
        return b"$M<" + bytes([size, cmd]) + data + bytes([chk])

    # ── Send command ─────────────────────────────────────────
    def send_command(self, cmd: int, data: bytes = b"") -> bool:
        if not self._serial or not self._serial.is_open:
            return False
        with self._lock:
            try:
                self._serial.write(self._build_frame(cmd, data))
                return True
            except serial.SerialException as e:
                self.error_occurred.emit(f"MSP write error: {e}")
                return False

    # ── Read loop (background thread) ────────────────────────
    def _read_loop(self):
        buf = b""
        while self._running:
            try:
                if self._serial.in_waiting:
                    buf += self._serial.read(self._serial.in_waiting)
                    buf  = self._parse_buffer(buf)
                else:
                    time.sleep(0.01)
            except serial.SerialException as e:
                self.error_occurred.emit(f"MSP read error: {e}")
                break

    def _parse_buffer(self, buf: bytes) -> bytes:
        while len(buf) >= 6:
            idx = buf.find(b"$M>")
            if idx == -1:
                return b""
            if idx > 0:
                buf = buf[idx:]
            if len(buf) < 6:
                break
            size = buf[3]
            cmd  = buf[4]
            if len(buf) < 6 + size:
                break
            payload = buf[5 : 5 + size]
            buf     = buf[6 + size :]
            self._dispatch(cmd, payload)
        return buf

    def _dispatch(self, cmd: int, payload: bytes):
        data = {}
        try:
            if cmd == MSP_ATTITUDE and len(payload) >= 6:
                roll, pitch, yaw = struct.unpack_from("<hhH", payload)
                data = {"roll": roll/10, "pitch": pitch/10, "yaw": yaw/10}
            elif cmd == MSP_ALTITUDE and len(payload) >= 6:
                alt, vspeed = struct.unpack_from("<iH", payload)
                data = {"altitude_cm": alt, "vspeed_cms": vspeed}
            elif cmd == MSP_RAW_GPS and len(payload) >= 14:
                fix, sats, lat, lon, alt, speed, cog = \
                    struct.unpack_from("<BBiIHHH", payload)
                data = {
                    "gps_fix": fix, "satellites": sats,
                    "lat": lat/1e7, "lon": lon/1e7,
                    "gps_alt": alt, "ground_speed": speed/100,
                    "course": cog/10
                }
            elif cmd == MSP_ANALOG and len(payload) >= 7:
                vbat, mah, rssi, amps = struct.unpack_from("<BHHH", payload)
                data = {
                    "voltage": vbat/10, "mah_drawn": mah,
                    "rssi": rssi, "current": amps/100
                }
            elif cmd == MSP_STATUS and len(payload) >= 11:
                cyc, i2c, sen, mode, _ = struct.unpack_from("<HHHIB", payload)
                data = {"cycle_time": cyc, "flight_mode_flags": mode}
        except struct.error:
            return
        if data:
            data["protocol"] = "MSP"
            data["cmd"]      = cmd
            self.telemetry_received.emit(data)

    # ── High-level commands ──────────────────────────────────
    def arm(self):
        self.send_command(MSP_ARM)

    def disarm(self):
        self.send_command(MSP_DISARM)

    def set_rc(self, channels: list[int]):
        """channels: list of 8–18 PWM values (1000–2000)"""
        data = struct.pack(f"<{len(channels)}H", *channels)
        self.send_command(MSP_SET_RAW_RC, data)

    def request_telemetry(self):
        """Call on a timer to poll all telemetry frames."""
        for cmd in [MSP_ATTITUDE, MSP_ALTITUDE, MSP_RAW_GPS,
                    MSP_ANALOG, MSP_STATUS]:
            self.send_command(cmd)