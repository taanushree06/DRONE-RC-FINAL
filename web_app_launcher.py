import webbrowser
from PyQt6.QtCore import QObject, pyqtSignal


class WebAppLauncher(QObject):
    launching     = pyqtSignal(str)
    launch_failed = pyqtSignal(str)

    def __init__(self, connection_manager, name: str, url: str, parent=None):
        super().__init__(parent)
        self.cm   = connection_manager
        self.name = name
        self.url  = url

    def launch(self):
        try:
            self.cm.disconnect_all()
            self.launching.emit(self.name)
            webbrowser.open(self.url)
        except Exception as e:
            self.launch_failed.emit(f"Could not open {self.name}: {e}")