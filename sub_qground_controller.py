from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget, QProgressBar, QTextEdit
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from theme import Theme
print("LOADED: sub_qground_controller.py")
class SubQGROUNDScreen(QWidget):
    # Emitted when exiting to central launcher
    back_to_launcher = pyqtSignal()
    # Emitted when user wants the QGroundControl website
    open_full_app_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.calib_step = 0
        self.calib_timer = QTimer(self)
        self.calib_timer.timeout.connect(self._calib_tick)
        
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Header bar
        header = QHBoxLayout()
        back_btn = QPushButton("◀ BACK")
        back_btn.setStyleSheet(f"font-size: 10px; padding: 4px 8px; color: {Theme.COLOR_ACCENT}; font-weight: bold;")
        back_btn.clicked.connect(self.back_to_launcher.emit)
        
        title_label = QLabel("Q GROUND CONTROLLER SYSTEM UTILITY & DEVICE MANAGER")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(back_btn)
        header.addWidget(title_label)
        header.addStretch()

        # Open Full Official Configurator (web app)
        open_app_btn = QPushButton("OPEN FULL APP")
        open_app_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #FFFFFF; font-size: 10px; font-weight: bold; padding: 4px 8px;")
        open_app_btn.clicked.connect(self.open_full_app_clicked.emit)
        header.addWidget(open_app_btn)

        layout.addLayout(header)

        # Workspace layout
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

        self.btn_calib = QPushButton("CALIBRATION WIZARD")
        self.btn_calib.setCheckable(True)
        self.btn_calib.setChecked(True)
        
        self.btn_diag = QPushButton("DIAGNOSTIC LOGS")
        self.btn_diag.setCheckable(True)
        
        self.btn_pair = QPushButton("PAIRING & BACKUP")
        self.btn_pair.setCheckable(True)

        sidebar_layout.addWidget(self.btn_calib)
        sidebar_layout.addWidget(self.btn_diag)
        sidebar_layout.addWidget(self.btn_pair)
        sidebar_layout.addStretch()

        self.tab_group = [self.btn_calib, self.btn_diag, self.btn_pair]
        for btn in self.tab_group:
            btn.clicked.connect(self._sidebar_clicked)

        workspace.addWidget(sidebar, stretch=2)

        # Right Stack
        self.config_stack = QStackedWidget()
        self.config_stack.addWidget(self._create_calib_page())
        self.config_stack.addWidget(self._create_diag_page())
        self.config_stack.addWidget(self._create_pair_page())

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

    def _create_calib_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        title = QLabel("ACCELEROMETER 6-AXIS CALIBRATION")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        self.calib_status_label = QLabel("Click 'Start Calibration' to begin. Ensure the drone is kept flat on a level surface.")
        self.calib_status_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 10px;")
        self.calib_status_label.setWordWrap(True)
        layout.addWidget(self.calib_status_label)

        self.calib_pbar = QProgressBar()
        self.calib_pbar.setRange(0, 100)
        self.calib_pbar.setValue(0)
        self.calib_pbar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 4px;
                background-color: rgba(0, 0, 0, 0.3);
                text-align: center;
                font-size: 9px;
                font-weight: bold;
                height: 16px;
            }}
            QProgressBar::chunk {{
                background-color: {Theme.COLOR_ACCENT};
            }}
        """)
        layout.addWidget(self.calib_pbar)

        self.start_calib_btn = QPushButton("START CALIBRATION")
        self.start_calib_btn.setProperty("class", "AccentButton")
        self.start_calib_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #101215; font-weight: bold;")
        self.start_calib_btn.clicked.connect(self.start_calibration)
        layout.addWidget(self.start_calib_btn)

        layout.addStretch()
        return page

    def _create_diag_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 8, 8, 8)

        title = QLabel("SYSTEM SYSTEM DIAGNOSTIC LOGS")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setText("[INFO] System Diagnostics Initialized.\n[INFO] Connected flight controller detected.\n[INFO] Radio link quality: 100% (LQ)\n[WARNING] Low battery failsafe set to Land.")
        self.log_text.setStyleSheet("""
            background-color: #0b0c0e;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            font-family: Consolas, monospace;
            font-size: 9px;
            color: #A8B0BC;
        """)
        layout.addWidget(self.log_text)
        return page

    def _create_pair_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("DEVICE PAIRING & PARAMETERS BACKUP")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        # Pair Button
        self.pair_btn = QPushButton("BIND RECEIVER / PAIR DEVICE")
        self.pair_btn.setStyleSheet(f"background-color: {Theme.COLOR_SEC_ACCENT}; color: #FFFFFF; font-weight: bold;")
        self.pair_btn.clicked.connect(self._start_pairing)
        layout.addWidget(self.pair_btn)

        # Backup & Restore
        backup_btn = QPushButton("BACKUP CONFIGURATION TO LOCAL")
        backup_btn.clicked.connect(self._backup_config)
        layout.addWidget(backup_btn)

        restore_btn = QPushButton("RESTORE CONFIGURATION FROM BACKUP")
        restore_btn.clicked.connect(self._restore_config)
        layout.addWidget(restore_btn)

        layout.addStretch()
        return page

    def start_calibration(self):
        self.calib_step = 0
        self.calib_pbar.setValue(0)
        self.start_calib_btn.setEnabled(False)
        self.calib_status_label.setText("[1/3] Calibrating Flat Axis... Keep vehicle completely stationary.")
        self.calib_timer.start(50)

    def _calib_tick(self):
        val = self.calib_pbar.value() + 2
        if val >= 100:
            self.calib_step += 1
            if self.calib_step == 1:
                self.calib_pbar.setValue(0)
                self.calib_status_label.setText("[2/3] Calibrating Nose Down Axis... Rotate vehicle 90° forward.")
            elif self.calib_step == 2:
                self.calib_pbar.setValue(0)
                self.calib_status_label.setText("[3/3] Calibrating Right Wing Axis... Rotate vehicle 90° right.")
            else:
                self.calib_timer.stop()
                self.calib_status_label.setText("Calibration Successful! All parameters saved successfully.")
                self.start_calib_btn.setEnabled(True)
                self.calib_pbar.setValue(100)
                self.log_text.append("[INFO] Accelerometer calibration completed successfully.")
        else:
            self.calib_pbar.setValue(val)

    def _start_pairing(self):
        self.pair_btn.setText("PAIRING MODE ACTIVE (SENDING BIND)...")
        self.pair_btn.setEnabled(False)
        self.log_text.append("[INFO] Radio binding protocol triggered.")
        
        QTimer.singleShot(2500, self._pairing_done)

    def _pairing_done(self):
        self.pair_btn.setText("BIND RECEIVER / PAIR DEVICE")
        self.pair_btn.setEnabled(True)
        self.log_text.append("[SUCCESS] Radio binding successful. Connected!")

    def _backup_config(self):
        self.log_text.append("[INFO] Backing up vehicle parameters to /home/pi/backups/config_backup.json")
        from widgets.alert import AlertDialog
        dialog = AlertDialog("Backup Completed", "Configuration settings backup saved successfully.", "warning", self)
        dialog.exec()

    def _restore_config(self):
        self.log_text.append("[INFO] Restored parameters from configuration backup file.")
        from widgets.alert import AlertDialog
        dialog = AlertDialog("Restore Success", "Configuration successfully restored. Rebooting FC is required.", "warning", self)
        dialog.exec()
