import webbrowser
from PyQt6.QtCore import QObject, pyqtSignal


class BetaflightLauncher(QObject):
    """
    Opens the official Betaflight web app (app.betaflight.com) in the
    system's default Chromium-based browser. Releases the USB serial
    port first so the browser's WebSerial connection doesn't conflict
    with your custom backend.
    """
    launching     = pyqtSignal()
    launch_failed = pyqtSignal(str)

    BETAFLIGHT_URL = "https://app.betaflight.com"

    def __init__(self, connection_manager, parent=None):
        super().__init__(parent)
        self.cm = connection_manager

    def launch(self):
        """Call this when user taps the Betaflight link in your UI."""
        try:
            # Release the serial port so the browser can use it via WebSerial
            self.cm.disconnect_all()

            self.launching.emit()
            webbrowser.open(self.BETAFLIGHT_URL)
        except Exception as e:
            self.launch_failed.emit(f"Could not open Betaflight: {e}")