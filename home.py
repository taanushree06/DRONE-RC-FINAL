from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QComboBox
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QPolygonF, QFont
from widgets.telemetry import TelemetryDashboardOverlay
from theme import Theme

class FPVFeedSimulator(QWidget):
    """Simulates FPV camera view with scrolling perspective lines representing ground movement"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_screen = parent
        self.roll = 0.0
        self.pitch = 0.0
        self.heading = 0.0
        self.altitude = 0.0
        self.speed = 0.0
        self.time_tick = 0.0
        
        # Sim timer for moving scenery (e.g. target lock crosshairs drifting)
        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self.update_tick)
        self.sim_timer.start(50)

    def update_tick(self):
        self.time_tick += 0.05
        self.update()

    def update_telemetry(self, roll, pitch, heading, altitude, speed):
        self.roll = roll
        self.pitch = pitch
        self.heading = heading
        self.altitude = altitude
        self.speed = speed

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Fill background with a dark slate camera-like noise base
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(16, 20, 25)))
        painter.drawRect(0, 0, w, h)

        # Draw a synthetic grid representing terrain below
        painter.save()
        painter.translate(w / 2, h / 2)
        painter.rotate(-self.roll)
        
        # Shifting terrain center by pitch and speed
        y_offset = (self.pitch * 3.0) + (self.time_tick * self.speed * 2.0) % 80
        x_offset = (self.heading * 2.0) % 80

        # Draw scanning/grid lines (aerospace green/blue lines)
        grid_pen = QPen(QColor(0, 200, 255, 20), 1.5)
        painter.setPen(grid_pen)
        
        # Horizon separation line
        painter.drawLine(-w, int(self.pitch * 3.0), w, int(self.pitch * 3.0))

        # Vertical grid lines
        for x in range(-600, 601, 80):
            painter.drawLine(int(x - x_offset), -h, int(x - x_offset), h)

        # Horizontal grid lines
        for y in range(-400, 401, 80):
            painter.drawLine(-w, int(y + y_offset), w, int(y + y_offset))

        painter.restore()

        # Draw simulated surveillance target crosshair in camera feed (moving slowly)
        painter.save()
        target_x = w / 2 + 100 * math_sin(self.time_tick * 0.5)
        target_y = h / 2 + 50 * math_cos(self.time_tick * 0.8)
        
        target_color = QColor(Theme.COLOR_CRITICAL)
        target_color.setAlpha(180)
        painter.setPen(QPen(target_color, 1, Qt.PenStyle.DashLine))
        painter.drawLine(int(target_x - 30), int(target_y), int(target_x + 30), int(target_y))
        painter.drawLine(int(target_x), int(target_y - 30), int(target_x), int(target_y + 30))
        
        painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(int(target_x - 12), int(target_y - 12), 24, 24)
        
        painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1))
        painter.setFont(QFont(Theme.FONT_FAMILY, 8, QFont.Weight.Bold))
        painter.drawText(int(target_x + 16), int(target_y - 4), "LOCK-ON")
        painter.restore()

        # Static Camera Vignette & Frame Indicators
        painter.setPen(QPen(QColor(255, 255, 255, 40), 1.5))
        # Top-left corner lines
        painter.drawLine(10, 10, 30, 10)
        painter.drawLine(10, 10, 10, 30)
        # Top-right corner
        painter.drawLine(w - 10, 10, w - 30, 10)
        painter.drawLine(w - 10, 10, w - 10, 30)
        # Bottom-left corner
        painter.drawLine(10, h - 10, 30, h - 10)
        painter.drawLine(10, h - 10, 10, h - 30)
        # Bottom-right corner
        painter.drawLine(w - 10, h - 10, w - 30, h - 10)
        painter.drawLine(w - 10, h - 10, w - 10, h - 30)

        # Draw "REC" indicator if recording
        if self.main_screen and hasattr(self.main_screen, "recording") and self.main_screen.recording:
            if int(self.time_tick * 2) % 2 == 0:
                painter.setBrush(QBrush(QColor(Theme.COLOR_CRITICAL)))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(20, 20, 10, 10)
            
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            painter.setFont(QFont(Theme.FONT_FAMILY, 9, QFont.Weight.Bold))
            painter.drawText(36, 29, "REC")


# Math helper functions to prevent scope resolution errors
def math_sin(val):
    import math
    return math.sin(val)

def math_cos(val):
    import math
    return math.cos(val)


class HomeScreen(QWidget):
    # Signals for global arming / disarming changes
    arm_state_changed = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.recording = False
        self.armed = False
        
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. FPV Viewer with overlay widgets
        self.fpv_container = QWidget(self)
        fpv_layout = QHBoxLayout(self.fpv_container)
        fpv_layout.setContentsMargins(0, 0, 0, 0)
        
        self.fpv_feed = FPVFeedSimulator(self)
        self.telemetry_overlay = TelemetryDashboardOverlay(self.fpv_feed)
        
        # Make the telemetry dashboard fit nicely inside the FPV feed
        fpv_overlay_layout = QHBoxLayout(self.fpv_feed)
        fpv_overlay_layout.setContentsMargins(0, 0, 0, 0)
        fpv_overlay_layout.addWidget(self.telemetry_overlay)

        fpv_layout.addWidget(self.fpv_feed)
        main_layout.addWidget(self.fpv_container, stretch=8)

        # 2. Right Quick Action Panel
        self.action_panel = QFrame(self)
        self.action_panel.setObjectName("actionPanel")
        self.action_panel.setStyleSheet(f"""
            #actionPanel {{
                background-color: {Theme.COLOR_PANEL};
                border-left: 1px solid rgba(255, 255, 255, 0.08);
            }}
            QPushButton {{
                font-size: 11px;
                min-height: 34px;
                border-radius: 8px;
            }}
        """)
        action_layout = QVBoxLayout(self.action_panel)
        action_layout.setContentsMargins(8, 8, 8, 8)
        action_layout.setSpacing(6)

        # Panel title
        title = QLabel("QUICK ACTIONS")
        title.setStyleSheet("font-size: 10px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        action_layout.addWidget(title)

        # Arm / Disarm Button
        self.arm_btn = QPushButton("ARM VEHICLE")
        self.arm_btn.setProperty("class", "SuccessButton")
        self.arm_btn.setStyleSheet(f"""
            background-color: {Theme.COLOR_SUCCESS};
            color: #FFFFFF;
            font-weight: bold;
        """)
        self.arm_btn.clicked.connect(self.toggle_arm)
        action_layout.addWidget(self.arm_btn)

        # Flight Mode Selector
        self.mode_select = QComboBox()
        self.mode_select.addItems(["STABILIZE", "ALT HOLD", "LOITER", "AUTO", "RTH", "ACRO"])
        self.mode_select.setStyleSheet("font-size: 11px; font-weight: bold;")
        action_layout.addWidget(self.mode_select)

        # Return to Home (RTH) Button
        self.rth_btn = QPushButton("RETURN TO HOME")
        self.rth_btn.clicked.connect(self.trigger_rth)
        action_layout.addWidget(self.rth_btn)

        # Beeper Alert Toggle
        self.beeper_btn = QPushButton("BEEPER OFF")
        self.beeper_btn.setCheckable(True)
        self.beeper_btn.clicked.connect(self.toggle_beeper)
        action_layout.addWidget(self.beeper_btn)

        # GPS status indicator button
        self.gps_info_btn = QPushButton("GPS STATUS: --")
        self.gps_info_btn.setEnabled(False)
        action_layout.addWidget(self.gps_info_btn)

        action_layout.addStretch()

        # Camera controls
        self.record_btn = QPushButton("REC START")
        self.record_btn.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")
        self.record_btn.clicked.connect(self.toggle_recording)
        
        self.screenshot_btn = QPushButton("CAPTURE")
        self.screenshot_btn.clicked.connect(self.take_screenshot)

        action_layout.addWidget(self.record_btn)
        action_layout.addWidget(self.screenshot_btn)

        main_layout.addWidget(self.action_panel, stretch=2)

    def toggle_arm(self):
        self.armed = not self.armed
        self.arm_state_changed.emit(self.armed)
        if self.armed:
            self.arm_btn.setText("DISARM VEHICLE")
            self.arm_btn.setStyleSheet(f"background-color: {Theme.COLOR_CRITICAL}; color: #FFFFFF; font-weight: bold;")
            self.mode_select.setCurrentText("LOITER")
        else:
            self.arm_btn.setText("ARM VEHICLE")
            self.arm_btn.setStyleSheet(f"background-color: {Theme.COLOR_SUCCESS}; color: #FFFFFF; font-weight: bold;")
            self.mode_select.setCurrentText("STABILIZE")

    def toggle_recording(self):
        self.recording = not self.recording
        if self.recording:
            self.record_btn.setText("REC STOP")
            self.record_btn.setStyleSheet(f"background-color: {Theme.COLOR_CRITICAL}; color: #FFFFFF; font-weight: bold;")
        else:
            self.record_btn.setText("REC START")
            self.record_btn.setStyleSheet(f"color: {Theme.COLOR_CRITICAL}; background-color: rgba(255, 255, 255, 0.06);")

    def take_screenshot(self):
        # Trigger flash effect or show alert dialog
        from widgets.alert import AlertDialog
        dialog = AlertDialog("Capture Saved", "Screenshot saved to /home/pi/screenshots/", "warning", self)
        dialog.exec()

    def toggle_beeper(self):
        if self.beeper_btn.isChecked():
            self.beeper_btn.setText("BEEPER ACTIVE")
            self.beeper_btn.setStyleSheet(f"color: {Theme.COLOR_WARNING}; font-weight: bold;")
        else:
            self.beeper_btn.setText("BEEPER OFF")
            self.beeper_btn.setStyleSheet("")

    def trigger_rth(self):
        self.mode_select.setCurrentText("RTH")

    def update_telemetry(self, data):
        self.telemetry_overlay.update_telemetry(data)
        
        # Propagate data to FPV simulator for active rendering
        self.fpv_feed.update_telemetry(
            data.get("roll", 0.0),
            data.get("pitch", 0.0),
            data.get("heading", 0.0),
            data.get("altitude", 0.0),
            data.get("ground_speed", 0.0)
        )
        
        # Update quick action UI items
        sats = data.get("gps_sats", 0)
        gps_lock = data.get("gps_lock", "NO FIX")
        self.gps_info_btn.setText(f"GPS: {gps_lock} ({sats})")

        # Sync active flight mode selection
        if not self.mode_select.hasFocus():
            mode = data.get("flight_mode", "STABILIZE")
            if self.mode_select.findText(mode) != -1:
                self.mode_select.setCurrentText(mode)
