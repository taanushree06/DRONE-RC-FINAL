import serial.tools.list_ports
import threading
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from .protocols.msp_handler     import MSPHandler
from .protocols.mavlink_handler import MAVLinkHandler
from .protocols.elrs_handler    import ELRSHandler


class ConnectionManager(QObject):
    # Emits whenever any protocol receives telemetry
    telemetry_updated  = pyqtSignal(dict)
    connection_changed = pyqtSignal(str, bool)   # (protocol, connected)
    ports_scanned      = pyqtSignal(list)         # list of available ports
    error_occurred     = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.msp     = MSPHandler(self)
        self.mavlink = MAVLinkHandler(self)
        self.elrs    = ELRSHandler(self)

        # Wire all protocol signals into unified bus
        for handler in (self.msp, self.mavlink, self.elrs):
            handler.telemetry_received.connect(self.telemetry_updated)
            handler.error_occurred.connect(self.error_occurred)

        self.msp.connection_changed.connect(
            lambda s: self.connection_changed.emit("MSP", s))
        self.mavlink.connection_changed.connect(
            lambda s: self.connection_changed.emit("MAVLink", s))
        self.elrs.connection_changed.connect(
            lambda s: self.connection_changed.emit("ELRS", s))

        # Port scan timer
        self._scan_timer = QTimer(self)
        self._scan_timer.timeout.connect(self.scan_ports)
        self._scan_timer.start(3000)

        # MSP telemetry poll timer
        self._msp_timer = QTimer(self)
        self._msp_timer.timeout.connect(self.msp.request_telemetry)
        self._msp_timer.start(100)   # 10 Hz

    def scan_ports(self) -> list[str]:
        ports = [p.device for p in serial.tools.list_ports.comports()]
        self.ports_scanned.emit(ports)
        return ports

    def connect_msp(self, port: str, baud: int = 115200) -> bool:
        return self.msp.connect(port, baud)

    def connect_mavlink(self, port: str, baud: int = 57600) -> bool:
        return self.mavlink.connect(port, baud)

    def connect_elrs(self, port: str, baud: int = 420000) -> bool:
        return self.elrs.connect(port, baud)

    def connect_udp_mavlink(self, ip: str = "0.0.0.0",
                             port: int = 14550) -> bool:
        return self.mavlink.connect(f"udp:{ip}:{port}")

    def disconnect_all(self):
        self.msp.disconnect()
        self.mavlink.disconnect()
        self.elrs.disconnect()

    # Convenience passthrough commands
    def arm(self, protocol: str = "MSP"):
        getattr(self, protocol.lower()).arm()

    def disarm(self, protocol: str = "MSP"):
        getattr(self, protocol.lower()).disarm()