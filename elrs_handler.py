from PyQt6.QtCore import QObject, pyqtSignal

class ELRSHandler(QObject):
    telemetry_received = pyqtSignal(dict)
    connection_changed = pyqtSignal(bool)
    error_occurred     = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._serial  = None
        self._running = False

    def connect(self, port: str, baud: int = 420000) -> bool:
        self.connection_changed.emit(True)
        return True

    def disconnect(self):
        self._running = False
        self.connection_changed.emit(False)