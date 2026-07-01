from PyQt6.QtCore import QObject, pyqtSignal
import struct


class BetaflightModule(QObject):
    pid_received    = pyqtSignal(dict)
    osd_updated     = pyqtSignal(dict)
    motors_received = pyqtSignal(list)

    MSP_PID         = 112
    MSP_SET_PID     = 202
    MSP_MOTOR       = 104
    MSP_FEATURE     = 36
    MSP_OSD_CONFIG  = 84
    MSP_BLACKBOX_CONFIG = 80

    def __init__(self, msp_handler, parent=None):
        super().__init__(parent)
        self.msp = msp_handler
        msp_handler.telemetry_received.connect(self._on_telemetry)

    def _on_telemetry(self, data: dict):
        cmd = data.get("cmd")
        if cmd == self.MSP_PID:
            self.pid_received.emit(data)
        elif cmd == self.MSP_MOTOR:
            motors = data.get("motors", [])
            self.motors_received.emit(motors)

    def get_pid(self):
        self.msp.send_command(self.MSP_PID)

    def set_pid(self, roll_p, roll_i, roll_d,
                pitch_p, pitch_i, pitch_d,
                yaw_p,   yaw_i,  yaw_d):
        data = struct.pack("<9B",
            roll_p, roll_i, roll_d,
            pitch_p, pitch_i, pitch_d,
            yaw_p, yaw_i, yaw_d)
        self.msp.send_command(self.MSP_SET_PID, data)

    def get_motors(self):
        self.msp.send_command(self.MSP_MOTOR)

    def save_and_reboot(self):
        self.msp.send_command(250)   # MSP_EEPROM_WRITE
        self.msp.send_command(68)    # MSP_REBOOT