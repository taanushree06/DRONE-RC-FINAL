import json, os, subprocess, shutil, time
from PyQt6.QtCore import QObject, pyqtSignal


class QDroneModule(QObject):
    drone_list_updated  = pyqtSignal(list)
    firmware_info       = pyqtSignal(dict)
    log_list_updated    = pyqtSignal(list)
    backup_completed    = pyqtSignal(str)
    restore_completed   = pyqtSignal(bool)
    diagnostic_result   = pyqtSignal(dict)

    CONFIG_DIR = os.path.expanduser("~/.qgtech/drones")
    LOG_DIR    = os.path.expanduser("~/.qgtech/logs")

    def __init__(self, connection_manager, parent=None):
        super().__init__(parent)
        self.cm = connection_manager
        os.makedirs(self.CONFIG_DIR, exist_ok=True)
        os.makedirs(self.LOG_DIR,    exist_ok=True)

    def list_drones(self):
        drones = []
        for f in os.listdir(self.CONFIG_DIR):
            if f.endswith(".json"):
                with open(os.path.join(self.CONFIG_DIR, f)) as fp:
                    drones.append(json.load(fp))
        self.drone_list_updated.emit(drones)
        return drones

    def register_drone(self, name: str, fc_type: str,
                       protocol: str, port: str):
        profile = {
            "name": name, "fc_type": fc_type,
            "protocol": protocol, "port": port,
            "registered": time.time()
        }
        path = os.path.join(self.CONFIG_DIR, f"{name}.json")
        with open(path, "w") as f:
            json.dump(profile, f, indent=2)
        self.list_drones()
        return profile

    def backup_config(self, drone_name: str) -> str:
        state = self.cm.msp.send_command   # get current state
        ts    = int(time.time())
        path  = os.path.join(self.CONFIG_DIR,
                             f"{drone_name}_backup_{ts}.json")
        with open(path, "w") as f:
            json.dump({"drone": drone_name, "ts": ts}, f)
        self.backup_completed.emit(path)
        return path

    def list_logs(self) -> list:
        logs = []
        for f in os.listdir(self.LOG_DIR):
            full = os.path.join(self.LOG_DIR, f)
            logs.append({
                "name": f,
                "size": os.path.getsize(full),
                "modified": os.path.getmtime(full),
            })
        self.log_list_updated.emit(logs)
        return logs

    def run_diagnostics(self) -> dict:
        import psutil
        result = {
            "cpu_pct":  psutil.cpu_percent(interval=0.5),
            "ram_pct":  psutil.virtual_memory().percent,
            "disk_pct": psutil.disk_usage("/").percent,
            "temp":     self._read_pi_temp(),
        }
        self.diagnostic_result.emit(result)
        return result

    @staticmethod
    def _read_pi_temp() -> float:
        try:
            with open("/sys/class/thermal/thermal_zone0/temp") as f:
                return int(f.read()) / 1000.0
        except Exception:
            return 0.0