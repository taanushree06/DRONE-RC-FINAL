import os
import subprocess

from PyQt6.QtCore import QObject, pyqtSignal
from backend.modules.qground_launcher import QGroundLauncher

class QGroundLauncher(QObject):
    launch_failed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.qgc_launcher = QGroundLauncher()

    def launch(self):
        try:
            # Windows default install location
            path = r"C:\Program Files\QGroundControl\QGroundControl.exe"

            if os.path.exists(path):
                subprocess.Popen([path])
            else:
                self.launch_failed.emit(
                    "QGroundControl is not installed or the executable path is incorrect."
                )

        except Exception as e:
            self.launch_failed.emit(str(e))