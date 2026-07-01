from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget, QGridLayout, QDoubleSpinBox, QComboBox
from PyQt6.QtCore import Qt, pyqtSignal
from theme import Theme

class SubINAVScreen(QWidget):
    # Emitted when the user exits to launcher
    back_to_launcher = pyqtSignal()
    # Emitted when user wants the full official INAV web app
    open_full_app_clicked = pyqtSignal()
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Master Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Header bar
        header = QHBoxLayout()
        back_btn = QPushButton("◀ BACK")
        back_btn.setStyleSheet(f"font-size: 10px; padding: 4px 8px; color: {Theme.COLOR_ACCENT}; font-weight: bold;")
        back_btn.clicked.connect(self.back_to_launcher.emit)
        
        title_label = QLabel("INAV CONFIGURATOR — OPERATING IN FLIGHT MODE")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(back_btn)
        header.addWidget(title_label)
        header.addStretch()

        # Open Full Official Configurator (web app)
        open_app_btn = QPushButton("OPEN FULL APP")
        open_app_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #FFFFFF; font-size: 10px; font-weight: bold; padding: 4px 8px;")
        open_app_btn.clicked.connect(self.open_full_app_clicked.emit)
        header.addWidget(open_app_btn)

        # Save and Reboot Button
        save_btn = QPushButton("SAVE & REBOOT")
        save_btn.setProperty("class", "SuccessButton")
        save_btn.setStyleSheet(f"background-color: {Theme.COLOR_SUCCESS}; color: #FFFFFF; font-size: 10px; font-weight: bold; padding: 4px 8px;")
        header.addWidget(save_btn)
        layout.addLayout(header)

        # Main Workspace: Left sidebar tabs + Right configs stacked
        workspace = QHBoxLayout()
        workspace.setSpacing(8)

        # Sidebar
        sidebar = QFrame()
        sidebar.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                text-align: left;
                padding: 8px;
                font-size: 11px;
                color: {Theme.COLOR_TEXT_SECONDARY};
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: #FFFFFF;
                background-color: rgba(255, 255, 255, 0.04);
            }}
            QPushButton:checked {{
                color: {Theme.COLOR_ACCENT};
                background-color: rgba(0, 200, 255, 0.05);
                border-left: 3px solid {Theme.COLOR_ACCENT};
            }}
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 4, 0, 4)
        sidebar_layout.setSpacing(2)

        self.btn_pid = QPushButton("PID TUNING")
        self.btn_pid.setCheckable(True)
        self.btn_pid.setChecked(True)
        
        self.btn_gps = QPushButton("GPS & WAYPOINTS")
        self.btn_gps.setCheckable(True)
        
        self.btn_mixer = QPushButton("MIXER SETTINGS")
        self.btn_mixer.setCheckable(True)

        sidebar_layout.addWidget(self.btn_pid)
        sidebar_layout.addWidget(self.btn_gps)
        sidebar_layout.addWidget(self.btn_mixer)
        sidebar_layout.addStretch()

        # Connect sidebar buttons exclusive
        self.tab_group = [self.btn_pid, self.btn_gps, self.btn_mixer]
        for btn in self.tab_group:
            btn.clicked.connect(self._sidebar_clicked)

        workspace.addWidget(sidebar, stretch=2)

        # Right config stack
        self.config_stack = QStackedWidget()
        
        # Add Pages
        self.config_stack.addWidget(self._create_pid_page())
        self.config_stack.addWidget(self._create_gps_page())
        self.config_stack.addWidget(self._create_mixer_page())

        workspace.addWidget(self.config_stack, stretch=6)
        layout.addLayout(workspace)

    def _sidebar_clicked(self):
        sender = self.sender()
        for idx, btn in enumerate(self.tab_group):
            if btn == sender:
                btn.setChecked(True)
                self.config_stack.setCurrentIndex(idx)
            else:
                btn.setChecked(False)

    def _create_pid_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("PID REGULATOR COEFFICIENTS")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(6)

        # Labels
        grid.addWidget(QLabel("AXIS"), 0, 0, Qt.AlignmentFlag.AlignCenter)
        grid.addWidget(QLabel("P"), 0, 1, Qt.AlignmentFlag.AlignCenter)
        grid.addWidget(QLabel("I"), 0, 2, Qt.AlignmentFlag.AlignCenter)
        grid.addWidget(QLabel("D"), 0, 3, Qt.AlignmentFlag.AlignCenter)

        axes = ["ROLL", "PITCH", "YAW"]
        defaults = {
            "ROLL": (45.0, 80.0, 20.0),
            "PITCH": (50.0, 85.0, 22.0),
            "YAW": (70.0, 45.0, 0.0)
        }

        for row, axis in enumerate(axes, start=1):
            lbl = QLabel(axis)
            lbl.setStyleSheet("font-weight: bold;")
            grid.addWidget(lbl, row, 0)
            
            p, i, d = defaults[axis]
            
            sp_p = QDoubleSpinBox()
            sp_p.setRange(0, 200)
            sp_p.setValue(p)
            
            sp_i = QDoubleSpinBox()
            sp_i.setRange(0, 200)
            sp_i.setValue(i)
            
            sp_d = QDoubleSpinBox()
            sp_d.setRange(0, 200)
            sp_d.setValue(d)

            grid.addWidget(sp_p, row, 1)
            grid.addWidget(sp_i, row, 2)
            grid.addWidget(sp_d, row, 3)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_gps_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        title = QLabel("GPS CONFIGURATION & NAVIGATION RULES")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(6)

        grid.addWidget(QLabel("Min Satellites for Arming:"), 0, 0)
        sat_box = QComboBox()
        sat_box.addItems(["6 Sats", "8 Sats", "10 Sats", "12 Sats"])
        sat_box.setCurrentText("8 Sats")
        grid.addWidget(sat_box, 0, 1)

        grid.addWidget(QLabel("RTH Safe Altitude:"), 1, 0)
        alt_box = QComboBox()
        alt_box.addItems(["30m", "50m", "100m", "Use Current"])
        alt_box.setCurrentText("50m")
        grid.addWidget(alt_box, 1, 1)

        grid.addWidget(QLabel("Navigation Protocol:"), 2, 0)
        proto_box = QComboBox()
        proto_box.addItems(["UBLOX", "UBLOX7", "NMEA", "MSP"])
        grid.addWidget(proto_box, 2, 1)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_mixer_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        title = QLabel("MOTOR MIXER SETUP")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(6)

        grid.addWidget(QLabel("Platform Profile:"), 0, 0)
        prof_box = QComboBox()
        prof_box.addItems(["Multirotor", "Airplane", "Flying Wing", "Rover / Boat"])
        grid.addWidget(prof_box, 0, 1)

        grid.addWidget(QLabel("Multirotor Mixer Type:"), 1, 0)
        mix_box = QComboBox()
        mix_box.addItems(["Quad X", "Quad H", "Hexa X", "Octo X"])
        grid.addWidget(mix_box, 1, 1)

        grid.addWidget(QLabel("ESC Protocol:"), 2, 0)
        esc_box = QComboBox()
        esc_box.addItems(["DSHOT300", "DSHOT600", "MULTISHOT", "PWM"])
        esc_box.setCurrentText("DSHOT600")
        grid.addWidget(esc_box, 2, 1)

        layout.addLayout(grid)
        layout.addStretch()
        return page
