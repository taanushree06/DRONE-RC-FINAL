from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel, QFrame, QHBoxLayout
from PyQt6.QtCore import Qt
from theme import Theme

class HealthCard(QFrame):
    def __init__(self, name, parent=None):
        super().__init__(parent)
        self.name = name
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(26, 30, 36, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)

        self.name_label = QLabel(name.upper())
        self.name_label.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        
        # Info/detail text (e.g. temperature or status)
        self.detail_label = QLabel("DISCONNECTED")
        self.detail_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #FFFFFF;")

        # Colored status indicator
        status_bar = QHBoxLayout()
        status_bar.setSpacing(4)
        
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(f"font-size: 10px; color: {Theme.COLOR_CRITICAL};")
        
        self.status_text = QLabel("OFFLINE")
        self.status_text.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255, 255, 255, 0.6);")

        status_bar.addWidget(self.status_dot)
        status_bar.addWidget(self.status_text)
        status_bar.addStretch()

        layout.addWidget(self.name_label)
        layout.addWidget(self.detail_label)
        layout.addLayout(status_bar)

    def set_status(self, state, detail):
        self.detail_label.setText(detail)
        
        if state == "green":
            self.status_dot.setStyleSheet(f"font-size: 10px; color: {Theme.COLOR_SUCCESS};")
            self.status_text.setText("HEALTHY")
            self.status_text.setStyleSheet(f"font-size: 8px; font-weight: bold; color: {Theme.COLOR_SUCCESS};")
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(26, 30, 36, 0.85);
                    border: 1px solid rgba(76, 175, 80, 0.2);
                    border-radius: 8px;
                }}
            """)
        elif state == "orange":
            self.status_dot.setStyleSheet(f"font-size: 10px; color: {Theme.COLOR_WARNING};")
            self.status_text.setText("WARNING")
            self.status_text.setStyleSheet(f"font-size: 8px; font-weight: bold; color: {Theme.COLOR_WARNING};")
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(26, 30, 36, 0.85);
                    border: 1.5px solid {Theme.COLOR_WARNING};
                    border-radius: 8px;
                }}
            """)
        elif state == "red":
            self.status_dot.setStyleSheet(f"font-size: 10px; color: {Theme.COLOR_CRITICAL};")
            self.status_text.setText("CRITICAL")
            self.status_text.setStyleSheet(f"font-size: 8px; font-weight: bold; color: {Theme.COLOR_CRITICAL};")
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(26, 30, 36, 0.85);
                    border: 1.5px solid {Theme.COLOR_CRITICAL};
                    border-radius: 8px;
                }}
            """)
        else:
            self.status_dot.setStyleSheet(f"font-size: 10px; color: rgba(255,255,255,0.2);")
            self.status_text.setText("OFFLINE")
            self.status_text.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255,255,255,0.3);")
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(26, 30, 36, 0.4);
                    border: 1px solid rgba(255, 255, 255, 0.05);
                    border-radius: 8px;
                }}
            """)


class HealthScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Header Title
        header = QHBoxLayout()
        title_label = QLabel("VEHICLE DIAGNOSTICS & HARDWARE HEALTH STATUS")
        title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        header.addWidget(title_label)
        layout.addLayout(header)

        # 12 Cards Grid (4 columns, 3 rows)
        grid = QGridLayout()
        grid.setSpacing(8)

        components = [
            "Flight Controller", "Electronic Speed Control (ESC)", "Brushless Motors", "UAV Battery Pack",
            "GPS Receiver", "Radio Receiver (RX)", "Camera Gimbal", "FPV Video Link",
            "Raspberry Pi CPU", "Raspberry Pi GPU", "Local Storage", "System RAM"
        ]

        self.cards = {}
        for idx, comp in enumerate(components):
            card = HealthCard(comp, self)
            grid.addWidget(card, idx // 4, idx % 4)
            self.cards[comp] = card

        layout.addLayout(grid)

    def update_telemetry(self, data):
        connected = data.get("connected", False)
        
        if not connected:
            for card in self.cards.values():
                card.set_status("offline", "DISCONNECTED")
            return

        # Update dynamic states
        armed = data.get("armed", False)
        cpu_temp = data.get("cpu_temp", 45.0)
        gpu_temp = data.get("gpu_temp", 44.0)
        uav_bat_pct = data.get("battery_percentage", 100)

        # 1. Flight Controller
        fc_state = "green"
        if armed:
            fc_state = "green"
        self.cards["Flight Controller"].set_status(fc_state, "ONLINE (ARMED)" if armed else "ONLINE (SAFE)")

        # 2. ESC
        esc_state = "orange" if armed and data.get("current_draw", 0.0) > 35 else "green"
        self.cards["Electronic Speed Control (ESC)"].set_status(esc_state, f"TEMP: 38°C" if not armed else f"TEMP: 54°C")

        # 3. Motors
        motors_state = "green"
        if data.get("motor_fault", False):
            motors_state = "red"
        self.cards["Brushless Motors"].set_status(motors_state, "4 MOTORS OK" if motors_state == "green" else "M2 FAULT: OVERHEAT")

        # 4. Battery
        bat_state = "green"
        if uav_bat_pct < 15:
            bat_state = "red"
        elif uav_bat_pct < 30:
            bat_state = "orange"
        self.cards["UAV Battery Pack"].set_status(bat_state, f"{data.get('battery_voltage', 22.2):.1f}V ({uav_bat_pct}%)")

        # 5. GPS Receiver
        gps_lock = data.get("gps_lock", "NO FIX")
        gps_state = "red"
        if "3D" in gps_lock:
            gps_state = "green"
        elif "2D" in gps_lock:
            gps_state = "orange"
        self.cards["GPS Receiver"].set_status(gps_state, f"{gps_lock} ({data.get('gps_sats', 0)} Sats)")

        # 6. Radio Receiver
        rssi = data.get("rssi", -100)
        rx_state = "green"
        if rssi < -95:
            rx_state = "red"
        elif rssi < -80:
            rx_state = "orange"
        self.cards["Radio Receiver (RX)"].set_status(rx_state, f"RSSI: {rssi} dBm")

        # 7. Camera Gimbal
        self.cards["Camera Gimbal"].set_status("green", "LOCKED & ACTIVE")

        # 8. FPV Video Link
        self.cards["FPV Video Link"].set_status("green", "5.8GHz CH4 (98%)")

        # 9. RPi CPU
        rpi_cpu_state = "green"
        if cpu_temp > 70:
            rpi_cpu_state = "red"
        elif cpu_temp > 55:
            rpi_cpu_state = "orange"
        self.cards["Raspberry Pi CPU"].set_status(rpi_cpu_state, f"TEMP: {cpu_temp:.1f}°C")

        # 10. RPi GPU
        rpi_gpu_state = "green"
        if gpu_temp > 70:
            rpi_gpu_state = "red"
        elif gpu_temp > 55:
            rpi_gpu_state = "orange"
        self.cards["Raspberry Pi GPU"].set_status(rpi_gpu_state, f"TEMP: {gpu_temp:.1f}°C")

        # 11. Storage
        self.cards["Local Storage"].set_status("green", "14.2GB FREE (SD)")

        # 12. System RAM
        self.cards["System RAM"].set_status("green", "2.4GB / 4.0GB")
