import subprocess
import os
from PyQt6.QtCore import QObject, pyqtSignal


class LocalAppLauncher(QObject):
    """
    Launches a locally installed application via its .desktop file
    (e.g. /usr/share/applications/inav-configurator.desktop) using
    gtk-launch. Releases the USB serial port first so the launched
    app's own serial connection doesn't conflict with your backend.
    """
    launching     = pyqtSignal(str)
    launch_failed = pyqtSignal(str)

    def __init__(self, connection_manager, name: str, desktop_file: str, parent=None):
        super().__init__(parent)
        self.cm = connection_manager
        self.name = name
        self.desktop_file = desktop_file

    def launch(self):
        """Call this when user taps the app's link/icon in your UI."""
        if not os.path.exists(self.desktop_file):
            self.launch_failed.emit(
                f"{self.name} not found at {self.desktop_file}")
            return

        try:
            # Release the serial port so the launched app can use it
            self.cm.disconnect_all()
            self.launching.emit(self.name)

            # gtk-launch takes the .desktop filename without the path/extension
            desktop_name = os.path.basename(self.desktop_file)
            if desktop_name.endswith(".desktop"):
                desktop_name = desktop_name[:-len(".desktop")]

            subprocess.Popen(
                ["gtk-launch", desktop_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except FileNotFoundError:
            # Fallback if gtk-launch isn't available: run the Exec= line directly
            try:
                exec_cmd = self._read_exec_line()
                if exec_cmd:
                    subprocess.Popen(exec_cmd, shell=True)
                else:
                    self.launch_failed.emit(
                        f"Could not determine launch command for {self.name}")
            except Exception as e:
                self.launch_failed.emit(f"Could not open {self.name}: {e}")
        except Exception as e:
            self.launch_failed.emit(f"Could not open {self.name}: {e}")

    def _read_exec_line(self):
        """Fallback: parse the Exec= line out of the .desktop file directly."""
        with open(self.desktop_file) as f:
            for line in f:
                if line.startswith("Exec="):
                    cmd = line.strip().split("=", 1)[1]
                    # Strip desktop placeholders like %f %u etc.
                    cmd = cmd.split("%")[0].strip()
                    return cmd
        return None
