from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget, QGridLayout, QProgressBar, QCheckBox, QLineEdit, QTextEdit
from PyQt6.QtCore import Qt, pyqtSignal
from theme import Theme

class SubBetaflightScreen(QWidget):
    # Emitted when exiting to central launcher
    back_to_launcher = pyqtSignal()
   
    # Emitted when user wants the full official Betaflight web app
    open_full_app_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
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
        
        title_label = QLabel("BETAFLIGHT CONFIGURATOR — TARGET: STM32F405")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(back_btn)
        header.addWidget(title_label)
        header.addStretch()

        # Save and Reboot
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

        self.btn_rx = QPushButton("RECEIVER INPUTS")
        self.btn_rx.setCheckable(True)
        self.btn_rx.setChecked(True)
        
        self.btn_osd = QPushButton("OSD DESIGNER")
        self.btn_osd.setCheckable(True)
        
        self.btn_cli = QPushButton("CLI COMMANDS")
        self.btn_cli.setCheckable(True)

        sidebar_layout.addWidget(self.btn_rx)
        sidebar_layout.addWidget(self.btn_osd)
        sidebar_layout.addWidget(self.btn_cli)
        sidebar_layout.addStretch()

        self.tab_group = [self.btn_rx, self.btn_osd, self.btn_cli]
        for btn in self.tab_group:
            btn.clicked.connect(self._sidebar_clicked)

        workspace.addWidget(sidebar, stretch=2)

        # Right stack
        self.config_stack = QStackedWidget()
        self.config_stack.addWidget(self._create_rx_page())
        self.config_stack.addWidget(self._create_osd_page())
        self.config_stack.addWidget(self._create_cli_page())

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

    def _create_rx_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        
        title = QLabel("RECEIVER CHANNEL VALUES (1000 - 2000 ms)")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(4)

        channels = ["ROLL (Ch 1)", "PITCH (Ch 2)", "YAW (Ch 3)", "THROTTLE (Ch 4)", "AUX 1 (ARM)", "AUX 2 (MODE)"]
        default_vals = [1500, 1500, 1500, 1000, 1000, 1500]
        self.rx_bars = []

        for idx, chan in enumerate(channels):
            lbl = QLabel(chan)
            lbl.setStyleSheet("font-size: 10px;")
            
            pbar = QProgressBar()
            pbar.setRange(1000, 2000)
            pbar.setValue(default_vals[idx])
            pbar.setTextVisible(True)
            pbar.setFormat("%v ms")
            pbar.setStyleSheet(f"""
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
            
            grid.addWidget(lbl, idx, 0)
            grid.addWidget(pbar, idx, 1)
            self.rx_bars.append(pbar)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_osd_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        title = QLabel("ON-SCREEN DISPLAY (OSD) ELEMENT TOGGLES")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(10)

        elements = [
            ("Drone Battery Voltage", True),
            ("Artificial Horizon", True),
            ("Flight Timer", True),
            ("Receiver RSSI Strength", True),
            ("GPS Coordinates", False),
            ("Current Sensor Draw", False),
            ("Aircraft Crosshair", True),
            ("Flight Mode Banner", True),
        ]

        for idx, (el, val) in enumerate(elements):
            chk = QCheckBox(el)
            chk.setChecked(val)
            chk.setStyleSheet("font-size: 11px;")
            grid.addWidget(chk, idx // 2, idx % 2)

        layout.addLayout(grid)
        layout.addStretch()
        return page

    def _create_cli_page(self):
        page = QFrame()
        page.setStyleSheet("background-color: rgba(26, 30, 36, 0.5); border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        title = QLabel("COMMAND LINE INTERFACE (CLI)")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        self.cli_console = QTextEdit()
        self.cli_console.setReadOnly(True)
        self.cli_console.setText("# Entering CLI mode. Ready for commands...\n# Type 'status' or 'dump' to test.\n")
        self.cli_console.setStyleSheet("""
            background-color: #0b0c0e;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            font-family: Consolas, monospace;
            font-size: 10px;
            color: #00FF66;
        """)
        layout.addWidget(self.cli_console)

        input_layout = QHBoxLayout()
        self.cli_input = QLineEdit()
        self.cli_input.setPlaceholderText("Type command and press Enter...")
        self.cli_input.setStyleSheet("""
            background-color: #0b0c0e;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            padding: 4px;
            font-family: Consolas, monospace;
            font-size: 10px;
        """)
        self.cli_input.returnPressed.connect(self._run_cli_command)

        send_btn = QPushButton("SEND")
        send_btn.setStyleSheet("font-size: 10px; padding: 4px 10px;")
        send_btn.clicked.connect(self._run_cli_command)

        input_layout.addWidget(self.cli_input)
        input_layout.addWidget(send_btn)
        layout.addLayout(input_layout)

        return page

    def _run_cli_command(self):
        cmd = self.cli_input.text().strip().lower()
        if not cmd:
            return
        
        self.cli_console.append(f"\n# {cmd}")
        self.cli_input.clear()

        # Simple command evaluation
        if cmd == "status":
            self.cli_console.append("MCU: STM32F405\nSystem Uptime: 142 seconds\nVoltage: 22.42V\nArmed State: DISARMED\nSensors: GYRO ACCEL BARO MAG GPS")
        elif cmd == "dump":
            self.cli_console.append("board_name: MATEKF405TE\nserial 0 1 115200 57600\naux 0 0 0 1300 2100\nset motor_pwm_protocol = DSHOT600\nset gyro_hardware_lpf = NORMAL")
        elif cmd == "help":
            self.cli_console.append("Available commands: status, dump, clear, exit")
        elif cmd == "clear":
            self.cli_console.clear()
        else:
            self.cli_console.append(f"Command '{cmd}' not recognized. Type 'help' for options.")

    def update_rx_bars(self, roll, pitch, yaw, throttle):
        # Map normal telemetry ranges to 1000-2000 ms range
        # roll: -45 to 45 -> 1000 to 2000
        # pitch: -45 to 45 -> 1000 to 2000
        # yaw/heading: 0 to 360 -> 1000 to 2000
        # throttle/speed: 0 to 25 -> 1000 to 2000
        
        r_val = int(((roll + 45.0) / 90.0) * 1000 + 1000)
        p_val = int(((pitch + 45.0) / 90.0) * 1000 + 1000)
        y_val = int((yaw / 360.0) * 1000 + 1000)
        t_val = int((throttle / 25.0) * 1000 + 1000)

        # Make sure they are bound
        r_val = max(1000, min(2000, r_val))
        p_val = max(1000, min(2000, p_val))
        y_val = max(1000, min(2000, y_val))
        t_val = max(1000, min(2000, t_val))

        self.rx_bars[0].setValue(r_val)
        self.rx_bars[1].setValue(p_val)
        self.rx_bars[2].setValue(y_val)
        self.rx_bars[3].setValue(t_val)
