import sys
import math
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QStackedWidget
from PyQt6.QtCore import QTimer, Qt

# Backend
from backend.connection_manager import ConnectionManager
from backend.telemetry_engine import TelemetryEngine
from backend.modules.betaflight import BetaflightModule
from backend.modules.web_app_launcher import WebAppLauncher
from backend.modules.local_app_launcher import LocalAppLauncher

# Import Theme
from theme import Theme

# Import Custom Widgets
from widgets.status_bar import StatusBar
from widgets.navigation_bar import NavigationBar
from widgets.alert import AlertDialog

# Import Screen Modules
from screens.home import HomeScreen
from screens.applications import ApplicationsScreen
from screens.elrs import ELRSScreen
from screens.ai_assistant import AIAssistantScreen
from screens.health import HealthScreen
from screens.settings import SettingsScreen

# Import Sub-Application Screens
from screens.sub_inav import SubINAVScreen
from screens.sub_betaflight import SubBetaflightScreen
from screens.sub_ardupilot import SubArduPilotScreen
from screens.sub_mission import SubMissionScreen
from screens.sub_qground_controller import SubQGROUNDScreen


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Lock to handheld smart controller capacitive touch screen dimensions
        self.setFixedSize(800, 480)
        self.setWindowTitle("QGTech Ground Control Station")
        self.setObjectName("mainWindow")

        # Hide standard window frame to resemble a dedicated embedded OS
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)

        # Global states
        self.sim_time = 0.0
        self.armed = False
        self.flight_timer_sec = 0

        # ── Real backend (runs alongside simulation) ────────────────
        self.connection_manager = ConnectionManager()
        self.telemetry_engine = TelemetryEngine()
        self.connection_manager.telemetry_updated.connect(self.telemetry_engine.ingest)

        # When real FC data arrives, override simulation values
        self.telemetry_engine.attitude_updated.connect(self._on_real_attitude)
        self.telemetry_engine.battery_updated.connect(self._on_real_battery)

        # Betaflight live data module (msp handler already exists inside connection_manager)
        self.bf_module = BetaflightModule(self.connection_manager.msp)

        # ── Launchers: one per flight stack configurator ─────────────
        self.bf_launcher = WebAppLauncher(
            self.connection_manager, "Betaflight", "https://app.betaflight.com")
        self.inav_launcher = LocalAppLauncher(
            self.connection_manager, "INAV Configurator",
            "/usr/share/applications/inav-configurator.desktop")
        self.ardupilot_launcher = WebAppLauncher(
            self.connection_manager, "Mission Planner", "https://ardupilot.org/planner/")
        self.qgc_launcher = WebAppLauncher(
            self.connection_manager, "QGroundControl", "https://qgroundcontrol.com")

        # ── Base telemetry dictionary to drive UI states ─────────────
        self.telemetry = {
            "connected": True,
            "drone_name": "QG-HAWK 04",
            "flight_stack": "INAV",  # Toggled by selected configurator
            "protocol": "MSP Telemetry",

            # Attitudinal states
            "roll": 0.0,
            "pitch": 0.0,
            "heading": 180.0,

            # Flight metrics
            "air_speed": 0.0,
            "ground_speed": 0.0,
            "altitude": 0.0,
            "vertical_speed": 0.0,
            "dist_to_home": 0,
            "flight_mode": "STABILIZE",

            # RF details
            "rssi": -65,
            "lq": 100,
            "snr": 12.5,
            "failsafe_active": False,

            # Hardware diagnostics details
            "cpu_temp": 46.5,
            "gpu_temp": 45.0,
            "motor_fault": False,

            # Batteries
            "rc_battery": 98,
            "battery_voltage": 25.2,  # 6S battery voltage
            "battery_cells": 6,
            "battery_percentage": 100,
            "cell_voltage": 4.20,
            "current_draw": 0.0,
            "flight_timer_str": "00:00"
        }

        # init_ui() creates all screens, so backend signals that reference
        # screens must be wired AFTER this call
        self.init_ui()
        self.start_simulation()

    def init_ui(self):
        # Master Widget
        central_widget = QWidget(self)
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        # Master vertical layout: Status (top) + Stack (center) + Navigation (bottom)
        master_layout = QVBoxLayout(central_widget)
        master_layout.setContentsMargins(0, 0, 0, 0)
        master_layout.setSpacing(0)

        # 1. Top status bar
        self.status_bar = StatusBar(self)
        master_layout.addWidget(self.status_bar)

        # 2. Central stacked pages router
        self.stacked_widget = QStackedWidget(self)

        # Construct and register core screens (Indices 0 - 5)
        self.home_screen = HomeScreen(self)
        self.apps_screen = ApplicationsScreen(self)
        self.elrs_screen = ELRSScreen(self)
        self.ai_screen = AIAssistantScreen(self)
        self.health_screen = HealthScreen(self)
        self.settings_screen = SettingsScreen(self)

        self.stacked_widget.addWidget(self.home_screen)          # Index 0
        self.stacked_widget.addWidget(self.apps_screen)          # Index 1
        self.stacked_widget.addWidget(self.elrs_screen)          # Index 2
        self.stacked_widget.addWidget(self.ai_screen)            # Index 3
        self.stacked_widget.addWidget(self.health_screen)        # Index 4
        self.stacked_widget.addWidget(self.settings_screen)      # Index 5

        # Construct and register sub-configurator screens (Indices 6 - 10)
        self.sub_inav = SubINAVScreen(self)
        self.sub_betaflight = SubBetaflightScreen(self)
        self.sub_ardupilot = SubArduPilotScreen(self)
        self.sub_mission = SubMissionScreen(self)
        self.sub_qground = SubQGROUNDScreen(self)

        self.stacked_widget.addWidget(self.sub_inav)             # Index 6
        self.stacked_widget.addWidget(self.sub_betaflight)       # Index 7
        self.stacked_widget.addWidget(self.sub_ardupilot)        # Index 8
        self.stacked_widget.addWidget(self.sub_mission)          # Index 9
        self.stacked_widget.addWidget(self.sub_qground)          # Index 10

        master_layout.addWidget(self.stacked_widget)

        # 3. Bottom navigation bar
        self.nav_bar = NavigationBar(self)
        master_layout.addWidget(self.nav_bar)

        # Connect navigation clicks to stack switches
        self.nav_bar.tab_changed.connect(self._handle_navigation)

        # Connect sub-configurators launches
        self.apps_screen.launch_app.connect(self._launch_sub_app)

        # Connect exit triggers from configurator panels
        self.sub_inav.back_to_launcher.connect(self._exit_to_launcher)
        self.sub_betaflight.back_to_launcher.connect(self._exit_to_launcher)
        self.sub_ardupilot.back_to_launcher.connect(self._exit_to_launcher)
        self.sub_mission.back_to_launcher.connect(self._exit_to_launcher)
        self.sub_qground.back_to_launcher.connect(self._exit_to_launcher)

        # Connect arm state change signal
        self.home_screen.arm_state_changed.connect(self._on_arm_changed)

        # ── Launcher wiring (screens now exist) ───────────────────────
        self.sub_betaflight.open_full_app_clicked.connect(self.bf_launcher.launch)
        self.sub_inav.open_full_app_clicked.connect(self.inav_launcher.launch)
        self.sub_ardupilot.open_full_app_clicked.connect(self.ardupilot_launcher.launch)
        self.sub_qground.open_full_app_clicked.connect(self.qgc_launcher.launch)

        self.bf_launcher.launch_failed.connect(self._on_launch_failed)
        self.inav_launcher.launch_failed.connect(self._on_launch_failed)
        self.ardupilot_launcher.launch_failed.connect(self._on_launch_failed)
        self.qgc_launcher.launch_failed.connect(self._on_launch_failed)

    def _handle_navigation(self, index):
        self.stacked_widget.setCurrentIndex(index)

    def _launch_sub_app(self, app_id):
        # Route depending on App ID
        # 1: INAV, 2: Betaflight, 3: ArduPilot, 4: Mission, 5: QGroundControl
        stack_idx = 5 + app_id
        self.stacked_widget.setCurrentIndex(stack_idx)

        # Deselect navigation buttons since we entered a sub-app menu
        self.nav_bar.button_group.checkedButton().setChecked(False)

        # Sync active flight stack details
        if app_id == 1:
            self.telemetry["flight_stack"] = "INAV"
            self.telemetry["protocol"] = "MSP Telemetry"
        elif app_id == 2:
            self.telemetry["flight_stack"] = "Betaflight"
            self.telemetry["protocol"] = "MSP Telemetry"
        elif app_id == 3:
            self.telemetry["flight_stack"] = "ArduPilot"
            self.telemetry["protocol"] = "MAVLink"
        elif app_id == 4:
            self.telemetry["flight_stack"] = "Mission"
            self.telemetry["protocol"] = "MAVLink"
        elif app_id == 5:
            self.telemetry["flight_stack"] = "QGroundControl"
            self.telemetry["protocol"] = "QG-Protocol"

    def _exit_to_launcher(self):
        # Go back to Applications Screen (Index 1)
        self.stacked_widget.setCurrentIndex(1)
        self.nav_bar.select_tab(1)

    def _on_arm_changed(self, armed):
        self.armed = armed
        self.telemetry["armed"] = armed

        if armed:
            self.telemetry["flight_mode"] = "LOITER"
            # Trigger popup
            popup = AlertDialog("Armed Warning", "Vehicle armed. Propellers active!", "warning", self)
            popup.exec()
        else:
            self.telemetry["flight_mode"] = "STABILIZE"
            self.flight_timer_sec = 0
            self.telemetry["flight_timer_str"] = "00:00"

    def _on_launch_failed(self, message):
        popup = AlertDialog("App Launch Failed", message, "warning", self)
        popup.exec()

    def start_simulation(self):
        # Start a 100ms background thread simulation loop
        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self._run_simulation_tick)
        self.sim_timer.start(100)

    def _run_simulation_tick(self):
        self.sim_time += 0.1

        # Simulate battery depletion
        if self.armed:
            self.telemetry["current_draw"] = 28.5 + 4.2 * math.sin(self.sim_time * 2.0)
            self.telemetry["battery_voltage"] -= 0.005  # Deplete fast
            self.flight_timer_sec += 1

            # Format flight timer
            mins = self.flight_timer_sec // 600
            secs = (self.flight_timer_sec // 10) % 60
            self.telemetry["flight_timer_str"] = f"{mins:02d}:{secs:02d}"

            # Simulate low battery trigger at 21.0V (6S critical)
            if self.telemetry["battery_voltage"] < 21.2 and self.telemetry["battery_voltage"] > 21.15:
                # Spawn a critical low battery popup alert!
                alert = AlertDialog("LOW BATTERY WARNING", "UAV voltage below 21.2V (Critical). Return to Home immediate!", "critical", self)
                alert.exec()
        else:
            self.telemetry["current_draw"] = 1.2 + 0.1 * math.sin(self.sim_time)
            # Deplete extremely slow
            self.telemetry["battery_voltage"] -= 0.0002

        # Reset battery if fully depleted to allow infinite loop testing
        if self.telemetry["battery_voltage"] < 19.8:
            self.telemetry["battery_voltage"] = 25.2

        # Map battery voltage to percentage
        max_v, min_v = 25.2, 21.0
        volt = self.telemetry["battery_voltage"]
        pct = int(((volt - min_v) / (max_v - min_v)) * 100)
        self.telemetry["battery_percentage"] = max(0, min(100, pct))
        self.telemetry["cell_voltage"] = volt / 6.0

        # Simulate RC battery depletion
        if int(self.sim_time) % 15 == 0:
            self.telemetry["rc_battery"] = max(10, self.telemetry["rc_battery"] - 1)

        # Attitude drift simulation
        self.telemetry["roll"] = 12.0 * math.sin(self.sim_time * 0.8)
        self.telemetry["pitch"] = 8.0 * math.cos(self.sim_time * 0.5)

        # Heading simulation
        self.telemetry["heading"] = (self.telemetry["heading"] + 0.8) % 360

        # Flight velocity & altitudes
        if self.armed:
            # Climb up to 45m
            self.telemetry["altitude"] = min(45.0, self.telemetry["altitude"] + 0.3)
            self.telemetry["vertical_speed"] = 3.0 if self.telemetry["altitude"] < 45.0 else 0.0
            self.telemetry["air_speed"] = 12.4 + 1.5 * math.sin(self.sim_time)
            self.telemetry["ground_speed"] = self.telemetry["air_speed"] + 1.2 * math.cos(self.sim_time * 0.3)
            self.telemetry["dist_to_home"] += int(self.telemetry["ground_speed"] * 0.1)
        else:
            # Descend back to 0m
            self.telemetry["altitude"] = max(0.0, self.telemetry["altitude"] - 0.5)
            self.telemetry["vertical_speed"] = -5.0 if self.telemetry["altitude"] > 0.0 else 0.0
            self.telemetry["air_speed"] = 0.0
            self.telemetry["ground_speed"] = 0.0
            self.telemetry["dist_to_home"] = max(0, self.telemetry["dist_to_home"] - 4)

        # GPS Satellites lock simulation
        self.telemetry["gps_sats"] = int(15 + 2 * math.sin(self.sim_time * 0.1))
        self.telemetry["gps_lock"] = "3D GPS FIXED" if self.telemetry["gps_sats"] >= 8 else "2D FIXED"

        # RF RSSI signal fluctuations
        self.telemetry["rssi"] = int(-68 + 6 * math.sin(self.sim_time * 0.3))
        self.telemetry["lq"] = 100 if self.telemetry["rssi"] > -80 else int(98 + 2 * math.sin(self.sim_time))
        self.telemetry["snr"] = 12.5 + 2.0 * math.cos(self.sim_time * 0.4)

        # CPU Temp drift
        self.telemetry["cpu_temp"] = 48.0 + 3.0 * math.sin(self.sim_time * 0.05)
        self.telemetry["gpu_temp"] = 47.0 + 2.5 * math.sin(self.sim_time * 0.06)

        # Propagate data updates to status bar
        self.status_bar.update_telemetry(self.telemetry)

        # Propagate to visible screen
        curr_idx = self.stacked_widget.currentIndex()
        if curr_idx == 0:
            self.home_screen.update_telemetry(self.telemetry)
        elif curr_idx == 2:
            self.elrs_screen.update_telemetry(self.telemetry)
        elif curr_idx == 4:
            self.health_screen.update_telemetry(self.telemetry)

        # Keep Sub-applications in sync
        elif curr_idx == 7:  # Betaflight RX values
            self.sub_betaflight.update_rx_bars(
                self.telemetry["roll"],
                self.telemetry["pitch"],
                self.telemetry["heading"],
                self.telemetry["ground_speed"]
            )
        elif curr_idx == 8:  # ArduPilot EKF values
            # Simulate dynamic EKF variance values
            v_v = 0.12 + 0.05 * math.sin(self.sim_time * 0.5)
            p_v = 0.10 + 0.04 * math.cos(self.sim_time * 0.4)
            h_v = 0.15 + 0.06 * math.sin(self.sim_time * 0.3)
            m_v = 0.08 + 0.03 * math.cos(self.sim_time * 0.6)
            self.sub_ardupilot.update_ekf(v_v, p_v, h_v, m_v)
        elif curr_idx == 9:  # Mission Controller moving path
            self.sub_mission.update_telemetry(self.telemetry)

    def _on_real_attitude(self, roll, pitch, yaw):
        # Real FC data overrides simulation
        self.telemetry["roll"] = roll
        self.telemetry["pitch"] = pitch
        self.telemetry["heading"] = yaw

    def _on_real_battery(self, voltage, current, pct):
        self.telemetry["battery_voltage"] = voltage
        self.telemetry["current_draw"] = current
        if pct >= 0:  # -1 means unknown
            self.telemetry["battery_percentage"] = pct

    def keyPressEvent(self, event):
        # ESC Key exits GCS system application (convenient for testing on windows/RPi)
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Apply global styled layout configuration
    app.setStyleSheet(Theme.QSS)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
