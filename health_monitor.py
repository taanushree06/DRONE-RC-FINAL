import psutil
from PyQt6.QtCore import QObject, pyqtSignal, QTimer

class HealthMonitor(QObject):
    stats_updated = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(2000)

    def _poll(self):
        try:
            temp = 0.0
            with open("/sys/class/thermal/thermal_zone0/temp") as f:
                temp = int(f.read()) / 1000.0
        except Exception:
            temp = 0.0

        self.stats_updated.emit({
            "cpu_pct":  psutil.cpu_percent(),
            "ram_pct":  psutil.virtual_memory().percent,
            "disk_pct": psutil.disk_usage("/").percent,
            "cpu_temp": temp,
        })