from PyQt6.QtWidgets import QWidget, QGridLayout, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame
from PyQt6.QtCore import Qt, pyqtSignal
from theme import Theme

class ApplicationCard(QFrame):
    launch_clicked = pyqtSignal(int)

    def __init__(self, app_id, title, desc, icon_char, status="Ready", parent=None):
        super().__init__(parent)
        self.app_id = app_id
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(26, 30, 36, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
            }}
            QFrame:hover {{
                border: 1px solid {Theme.COLOR_ACCENT};
                background-color: rgba(26, 30, 36, 0.95);
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(4)

        # Header: Icon + Name
        header = QHBoxLayout()
        header.setSpacing(8)

        icon_label = QLabel(icon_char)
        icon_label.setStyleSheet(f"font-size: 20px; color: {Theme.COLOR_ACCENT};")
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(icon_label)
        header.addWidget(title_label)
        header.addStretch()
        
        # Status Label
        status_label = QLabel(status.upper())
        status_color = Theme.COLOR_SUCCESS if status.lower() == "ready" else Theme.COLOR_SEC_ACCENT
        status_label.setStyleSheet(f"font-size: 8px; font-weight: bold; color: {status_color}; background-color: rgba(255,255,255,0.04); border-radius: 4px; padding: 2px 5px;")
        header.addWidget(status_label)

        layout.addLayout(header)

        # Description
        desc_label = QLabel(desc)
        desc_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 10px;")
        desc_label.setWordWrap(True)
        desc_label.setFixedHeight(34)
        layout.addWidget(desc_label)

        # Launch Button
        launch_btn = QPushButton("LAUNCH APPLICATION")
        launch_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba(0, 200, 255, 0.08);
                border: 1.5px solid {Theme.COLOR_ACCENT};
                color: {Theme.COLOR_ACCENT};
                font-size: 10px;
                font-weight: bold;
                border-radius: 6px;
                min-height: 24px;
            }}
            QPushButton:hover {{
                background-color: {Theme.COLOR_ACCENT};
                color: #101215;
            }}
        """)
        launch_btn.clicked.connect(lambda: self.launch_clicked.emit(self.app_id))
        layout.addWidget(launch_btn)


class ApplicationsScreen(QWidget):
    # Signals a switch to a specific sub-app:
    # 1: INAV, 2: Betaflight, 3: ArduPilot, 4: Mission Controller, 5: QDrone
    launch_app = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        # Screen Title
        header_layout = QHBoxLayout()
        title_label = QLabel("SYSTEM APPLICATION LAUNCHER")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Cards grid
        grid = QGridLayout()
        grid.setSpacing(10)

        # Define 5 apps
        apps = [
            (1, "INAV Configurator", "Navigation, mixer setup, sensor diagnostics, waypoint setups, PID tuning, and mission tools.", "🧭", "Ready"),
            (2, "Betaflight Configurator", "Firmware flash, receiver configs, motor controls, OSD layout editing, Blackbox logging, and CLI access.", "⚡", "Ready"),
            (3, "ArduPilot Configurator", "Parameters listing, Failsafe parameters configuration, Rally points, EKF estimator monitors.", "✈️", "Ready"),
            (4, "Mission Controller", "Professional autonomous mission planner, waypoint sequencing, geo-fencing, and live flight telemetry.", "🗺️", "Ready"),
            (5, "Q Ground Controller", "Calibration utilities, dynamic diagnostics logs, backup recovery tools, and RC channel map pairing.", "🛠️", "Ready"),
        ]

        # Allocate in 2 rows
        # Row 1: App 1, App 2, App 3
        # Row 2: App 4, App 5
        for app_id, title, desc, icon, status in apps:
            card = ApplicationCard(app_id, title, desc, icon, status, self)
            card.launch_clicked.connect(self.launch_app.emit)
            
            # Row mapping
            if app_id <= 3:
                grid.addWidget(card, 0, app_id - 1)
            else:
                grid.addWidget(card, 1, app_id - 4)

        # Fill remaining grid cell with a dynamic info widget
        info_panel = QFrame()
        info_panel.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(26, 30, 36, 0.4);
                border: 1px dashed rgba(255, 255, 255, 0.1);
                border-radius: 12px;
            }}
        """)
        info_layout = QVBoxLayout(info_panel)
        info_layout.setContentsMargins(10, 10, 10, 10)
        
        info_title = QLabel("SYSTEM INFORMATION")
        info_title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_SEC_ACCENT};")
        
        info_desc = QLabel("Ensure flight controller is connected via USB-C or Telemetry radio before launching stack configurators.")
        info_desc.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 9px;")
        info_desc.setWordWrap(True)
        
        info_layout.addWidget(info_title)
        info_layout.addWidget(info_desc)
        info_layout.addStretch()

        grid.addWidget(info_panel, 1, 2)

        layout.addLayout(grid)
