from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget, QGridLayout, QComboBox, QTableWidget, QTableWidgetItem, QProgressBar
from PyQt6.QtCore import Qt, pyqtSignal
from theme import Theme

class SubArduPilotScreen(QWidget):
    # Emitted when exiting to central launcher
    back_to_launcher = pyqtSignal()
    # Emitted when user wants the full Mission Planner web tool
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
        
        title_label = QLabel("ARDUPILOT CONFIGURATOR — CHIBIOS SYSTEM")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(back_btn)
        header.addWidget(title_label)
        header.addStretch()

        # Open Full Official Configurator (web app)
        open_app_btn = QPushButton("OPEN FULL APP")
        open_app_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #FFFFFF; font-size: 10px; font-weight: bold; padding: 4px 8px;")
        open_app_btn.clicked.connect(self.open_full_app_clicked.emit)
        header.addWidget(open_app_btn)

        # Save and Reboot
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

        self.btn_failsafe = QPushButton("FAILSAFE RULES")
        self.btn_failsafe.setCheckable(True)
        self.btn_failsafe.setChecked(True)
        
        self.btn_ekf = QPushButton("EKF STATUS")
        self.btn_ekf.setCheckable(True)
        
        self.btn_params = QPushButton("PARAMETERS LIST")
        self.btn_params.setCheckable(True)

        sidebar_layout.addWidget(self.btn_failsafe)
        sidebar_layout.addWidget(self.btn_ekf)
        sidebar_layout.addWidget(self.btn_params)
        sidebar_layout.addStretch()

        self.tab_group = [self.btn_failsafe, self.btn_ekf, self.btn_params]
        for btn in self.tab_group:
            btn.clicked.connect(self._sidebar_clicked)

        workspace.addWidget(sidebar, stretch=2)

        # Right stack
        self.config_stack = QStackedWidget()
        self.config_stack.addWidget(self._create_failsafe_page())
        self.config_stack.addWidget(self._create_ekf_page())
        self.config_stack.addWidget(self._create_params_page())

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

    def _create_failsafe_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("SYSTEM SAFETY FAILSAFE CRITERIA")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(6)

        grid.addWidget(QLabel("Radio Failsafe (RC Lost):"), 0, 0)
        rc_fs = QComboBox()
        rc_fs.addItems(["RTL (Return to Launch)", "Land immediately", "Hold Alt", "None"])
        rc_fs.setCurrentText("RTL (Return to Launch)")
        grid.addWidget(rc_fs, 0, 1)

        grid.addWidget(QLabel("Low Battery Failsafe Action:"), 1, 0)
        bat_fs = QComboBox()
        bat_fs.addItems(["Land immediately", "RTL (Return to Launch)", "Warning Only"])
        bat_fs.setCurrentText("Land immediately")
        grid.addWidget(bat_fs, 1, 1)

        grid.addWidget(QLabel("GCS Telemetry Failsafe:"), 2, 0)
        gcs_fs = QComboBox()
        gcs_fs.addItems(["RTL after 20s", "Land after 60s", "Hold Loiter", "Disabled"])
        gcs_fs.setCurrentText("RTL after 20s")
        grid.addWidget(gcs_fs, 2, 1)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_ekf_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("EXTENDED KALMAN FILTER (EKF3) ESTIMATION STATUS")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(6)

        metrics = ["VELOCITY VARIANCE", "HORIZONTAL POS VARIANCE", "VERTICAL POS VARIANCE", "MAGNETOMETER ESTIMATOR"]
        self.ekf_bars = []

        for idx, met in enumerate(metrics):
            lbl = QLabel(met)
            lbl.setStyleSheet("font-size: 9px; font-weight: bold;")
            
            pbar = QProgressBar()
            pbar.setRange(0, 100)
            pbar.setValue(12 + idx * 4) # Lower variance is better
            pbar.setTextVisible(True)
            pbar.setFormat("Good (%v%)")
            pbar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 4px;
                    background-color: rgba(0, 0, 0, 0.3);
                    text-align: center;
                    font-size: 9px;
                    font-weight: bold;
                    height: 14px;
                }}
                QProgressBar::chunk {{
                    background-color: {Theme.COLOR_SUCCESS};
                }}
            """)
            
            grid.addWidget(lbl, idx, 0)
            grid.addWidget(pbar, idx, 1)
            self.ekf_bars.append(pbar)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_params_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(5, 5, 5, 5)

        title = QLabel(" KEY FLIGHT CONFIGURATION PARAMETERS")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        table = QTableWidget(5, 3)
        table.setHorizontalHeaderLabels(["Parameter Name", "Value", "Description"])
        table.setColumnWidth(0, 120)
        table.setColumnWidth(1, 60)
        table.setColumnWidth(2, 200)
        
        # Set sample items
        params = [
            ("WP_RADIUS", "2.0", "Radius in meters to consider waypoint reached"),
            ("RTL_ALT", "3000", "Altitude in cm to return to launch (30m)"),
            ("FENCE_RADIUS", "150", "Maximum distance in meters from home"),
            ("EK3_SRC1_POSXY", "3", "Primary horizontal position source (GPS)"),
            ("BATT_LOW_VOLT", "14.4", "Low battery voltage threshold for 4S battery")
        ]

        for r, (name, val, desc) in enumerate(params):
            table.setItem(r, 0, QTableWidgetItem(name))
            table.setItem(r, 1, QTableWidgetItem(val))
            table.setItem(r, 2, QTableWidgetItem(desc))

        table.setStyleSheet("font-size: 10px;")
        layout.addWidget(table)
        return page

    def update_ekf(self, velocity_v, pos_v, h_v, mag_v):
        # Update estimation status values
        vals = [velocity_v, pos_v, h_v, mag_v]
        for idx, v in enumerate(vals):
            # Scale variance representation (lower is better, map 0.0-1.0 to 0-100)
            int_val = int(v * 100)
            int_val = max(0, min(100, int_val))
            self.ekf_bars[idx].setValue(int_val)
            
            # Stylize color based on quality threshold
            if int_val < 30:
                self.ekf_bars[idx].setStyleSheet(self._pbar_qss(Theme.COLOR_SUCCESS))
                self.ekf_bars[idx].setFormat("Good (%v%)")
            elif int_val < 60:
                self.ekf_bars[idx].setStyleSheet(self._pbar_qss(Theme.COLOR_WARNING))
                self.ekf_bars[idx].setFormat("Warning (%v%)")
            else:
                self.ekf_bars[idx].setStyleSheet(self._pbar_qss(Theme.COLOR_CRITICAL))
                self.ekf_bars[idx].setFormat("Critical (%v%)")

    def _pbar_qss(self, color):
        return f"""
            QProgressBar {{
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 4px;
                background-color: rgba(0, 0, 0, 0.3);
                text-align: center;
                font-size: 9px;
                font-weight: bold;
                height: 14px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
            }}
        """
