from PyQt6.QtCore import QObject, pyqtSignal

class ArduPilotModule(QObject):
    param_received = pyqtSignal(dict)
    ekf_updated    = pyqtSignal(dict)

    def __init__(self, mavlink_handler, parent=None):
        super().__init__(parent)
        self.mav = mavlink_handler

    def read_param(self, name: str):
        if not self.mav._conn:
            return
        self.mav._conn.mav.param_request_read_send(
            self.mav._conn.target_system,
            self.mav._conn.target_component,
            name.encode(), -1)

    def write_param(self, name: str, value: float):
        if not self.mav._conn:
            return
        from pymavlink import mavutil
        self.mav._conn.mav.param_set_send(
            self.mav._conn.target_system,
            self.mav._conn.target_component,
            name.encode(),
            value,
            mavutil.mavlink.MAV_PARAM_TYPE_REAL32)