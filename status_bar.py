from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt, QTimer, QTime
from theme import Theme

class StatusBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(32)
        self.setObjectName("statusBar")
        self.setStyleSheet(f"""
            #statusBar {{
                background-color: {Theme.COLOR_PANEL};
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            }}
            QLabel {{
                font-size: 11px;
                font-weight: 600;
            }}
        """)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(12)

        # 1. Brand Logo & Connected Vehicle
        self.brand_label = QLabel("QGTech")
        self.brand_label.setStyleSheet(f"color: {Theme.COLOR_ACCENT}; font-size: 12px; font-weight: bold;")
        
        self.divider1 = self._create_divider()
        
        self.drone_name_label = QLabel("DISCONNECTED")
        self.drone_name_label.setStyleSheet("color: rgba(255, 255, 255, 0.6);")

        self.divider2 = self._create_divider()

        # 2. Flight Stack & Protocol
        self.stack_label = QLabel("N/A")
        self.stack_label.setStyleSheet(f"color: {Theme.COLOR_SEC_ACCENT};")
        
        self.protocol_label = QLabel("NO LINK")
        self.protocol_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        self.divider3 = self._create_divider()

        # 3. ELRS Link Quality
        self.rssi_label = QLabel("RSSI: --- dBm")
        self.lq_label = QLabel("LQ: --%")
        self.rssi_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY};")
        self.lq_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY};")

        self.divider4 = self._create_divider()

        # 4. GPS lock
        self.gps_label = QLabel("GPS: NO FIX")
        self.gps_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")

        # Spacer to separate left status from right telemetry
        layout.addWidget(self.brand_label)
        layout.addWidget(self.divider1)
        layout.addWidget(self.drone_name_label)
        layout.addWidget(self.divider2)
        layout.addWidget(self.stack_label)
        layout.addWidget(self.protocol_label)
        layout.addWidget(self.divider3)
        layout.addWidget(self.rssi_label)
        layout.addWidget(self.lq_label)
        layout.addWidget(self.divider4)
        layout.addWidget(self.gps_label)
        layout.addStretch()

        # 5. Right side: Battery & Timers
        self.divider5 = self._create_divider()
        self.uav_bat_label = QLabel("UAV: --.-V (--S) [--%]")
        self.uav_bat_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_PRIMARY};")
        
        self.divider6 = self._create_divider()
        self.rc_bat_label = QLabel("RC: 100%")
        self.rc_bat_label.setStyleSheet(f"color: {Theme.COLOR_SUCCESS};")

        self.divider7 = self._create_divider()
        self.timer_label = QLabel("FLT: 00:00")
        self.timer_label.setStyleSheet(f"color: {Theme.COLOR_ACCENT};")

        self.divider8 = self._create_divider()
        self.clock_label = QLabel("12:00:00")
        self.clock_label.setStyleSheet("color: rgba(255, 255, 255, 0.7);")

        layout.addWidget(self.divider5)
        layout.addWidget(self.uav_bat_label)
        layout.addWidget(self.divider6)
        layout.addWidget(self.rc_bat_label)
        layout.addWidget(self.divider7)
        layout.addWidget(self.timer_label)
        layout.addWidget(self.divider8)
        layout.addWidget(self.clock_label)

    def _create_divider(self):
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.VLine)
        divider.setFrameShadow(QFrame.Shadow.Plain)
        divider.setStyleSheet("color: rgba(255, 255, 255, 0.12);")
        divider.setFixedWidth(1)
        return divider

    def update_telemetry(self, data):
        # Update clock
        self.clock_label.setText(QTime.currentTime().toString("HH:mm:ss"))
        
        # Connected states
        if data.get("connected", False):
            self.drone_name_label.setText(data.get("drone_name", "DRONE"))
            self.drone_name_label.setStyleSheet("color: #FFFFFF;")
            
            stack = data.get("flight_stack", "INAV")
            self.stack_label.setText(stack)
            
            # Flight Stack color logic
            if stack == "Betaflight":
                self.stack_label.setStyleSheet("color: #FF9800;")
            elif stack == "ArduPilot":
                self.stack_label.setStyleSheet("color: #4A90E2;")
            else:  # INAV
                self.stack_label.setStyleSheet("color: #00C8FF;")

            self.protocol_label.setText(data.get("protocol", "MSP"))
            self.protocol_label.setStyleSheet("color: #FFFFFF;")
            
            # ELRS
            rssi = data.get("rssi", -100)
            lq = data.get("lq", 0)
            self.rssi_label.setText(f"RSSI: {rssi} dBm")
            self.lq_label.setText(f"LQ: {lq}%")
            if rssi > -70:
                self.rssi_label.setStyleSheet(f"color: {Theme.COLOR_SUCCESS};")
            elif rssi > -90:
                self.rssi_label.setStyleSheet(f"color: {Theme.COLOR_WARNING};")
            else:
                self.rssi_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")
                
            if lq > 80:
                self.lq_label.setStyleSheet(f"color: {Theme.COLOR_SUCCESS};")
            elif lq > 50:
                self.lq_label.setStyleSheet(f"color: {Theme.COLOR_WARNING};")
            else:
                self.lq_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")

            # GPS
            sats = data.get("gps_sats", 0)
            gps_lock = data.get("gps_lock", "NO FIX")
            self.gps_label.setText(f"GPS: {gps_lock} ({sats} Sats)")
            if "3D" in gps_lock:
                self.gps_label.setStyleSheet(f"color: {Theme.COLOR_SUCCESS};")
            elif "2D" in gps_lock:
                self.gps_label.setStyleSheet(f"color: {Theme.COLOR_WARNING};")
            else:
                self.gps_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")

            # Battery
            v = data.get("battery_voltage", 0.0)
            cells = data.get("battery_cells", 4)
            pct = data.get("battery_percentage", 0)
            self.uav_bat_label.setText(f"UAV: {v:.1f}V ({cells}S) [{pct}%]")
            if pct > 30:
                self.uav_bat_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_PRIMARY};")
            elif pct > 15:
                self.uav_bat_label.setStyleSheet(f"color: {Theme.COLOR_WARNING};")
            else:
                self.uav_bat_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")
                
            # Timer
            self.timer_label.setText(f"FLT: {data.get('flight_timer_str', '00:00')}")
        else:
            self.drone_name_label.setText("DISCONNECTED")
            self.drone_name_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.stack_label.setText("N/A")
            self.stack_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.protocol_label.setText("NO LINK")
            self.protocol_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.rssi_label.setText("RSSI: --- dBm")
            self.rssi_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.lq_label.setText("LQ: --%")
            self.lq_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.gps_label.setText("GPS: NO LINK")
            self.gps_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.uav_bat_label.setText("UAV: --.-V")
            self.uav_bat_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            self.timer_label.setText("FLT: 00:00")

        # RC Battery (always available since RC is turned on)
        rc_pct = data.get("rc_battery", 98)
        self.rc_bat_label.setText(f"RC: {rc_pct}%")
        if rc_pct > 50:
            self.rc_bat_label.setStyleSheet(f"color: {Theme.COLOR_SUCCESS};")
        elif rc_pct > 20:
            self.rc_bat_label.setStyleSheet(f"color: {Theme.COLOR_WARNING};")
        else:
            self.rc_bat_label.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")
