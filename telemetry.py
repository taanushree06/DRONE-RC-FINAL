import math
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QPolygonF, QFont, QPainterPath
from theme import Theme

class ArtificialHorizon(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.roll = 0.0      # Degrees
        self.pitch = 0.0     # Degrees
        self.setMinimumSize(140, 140)
        self.setMaximumSize(180, 180)

    def set_attitude(self, roll, pitch):
        self.roll = roll
        self.pitch = pitch
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        radius = min(width, height) / 2.0
        center = QPointF(width / 2.0, height / 2.0)

        # Draw outer boundary circle
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1.5))
        painter.setBrush(QBrush(QColor(16, 18, 21, 150)))
        painter.drawEllipse(center, radius - 2, radius - 2)

        # Clip to the inside of the circle
        painter.save()
        clip_path = QPainterPath()
        clip_path.addEllipse(center, radius - 3, radius - 3)
        painter.setClipPath(clip_path)

        # Draw Roll and Pitch movement
        painter.save()
        painter.translate(center.x(), center.y())
        painter.rotate(-self.roll)
        
        # 1 degree of pitch = 2.5 pixels
        pitch_y = self.pitch * 2.5
        painter.translate(0, pitch_y)

        # Draw sky and ground
        # Sky: Cyan accent tint
        sky_color = QColor(0, 200, 255, 30)
        # Ground: Darker primary panel tint
        ground_color = QColor(26, 30, 36, 180)

        # Sky Rect
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(sky_color))
        painter.drawRect(QRectF(-radius * 2, -radius * 2, radius * 4, radius * 2))

        # Ground Rect
        painter.setBrush(QBrush(ground_color))
        painter.drawRect(QRectF(-radius * 2, 0, radius * 4, radius * 2))

        # Horizon line
        painter.setPen(QPen(QColor(Theme.COLOR_ACCENT), 2))
        painter.drawLine(QPointF(-radius * 1.5, 0), QPointF(radius * 1.5, 0))

        # Pitch lines
        painter.setPen(QPen(QColor(255, 255, 255, 120), 1))
        font = QFont(Theme.FONT_FAMILY, 7)
        painter.setFont(font)

        for p in range(-40, 41, 10):
            if p == 0:
                continue
            line_y = -p * 2.5
            w = 24 if abs(p) % 20 == 0 else 14
            painter.drawLine(QPointF(-w/2, line_y), QPointF(w/2, line_y))
            # Text label
            painter.drawText(int(w/2 + 4), int(line_y + 3), f"{abs(p)}")
            painter.drawText(int(-w/2 - 16), int(line_y + 3), f"{abs(p)}")

        painter.restore() # End roll/pitch translation

        # Draw static aircraft symbol (doesn't move with pitch/roll)
        painter.setPen(QPen(QColor(Theme.COLOR_WARNING), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        # Central dot
        painter.drawEllipse(center, 3, 3)
        # Left Wing
        painter.drawLine(QPointF(center.x() - 35, center.y()), QPointF(center.x() - 10, center.y()))
        painter.drawLine(QPointF(center.x() - 10, center.y()), QPointF(center.x() - 10, center.y() + 5))
        # Right Wing
        painter.drawLine(QPointF(center.x() + 10, center.y()), QPointF(center.x() + 35, center.y()))
        painter.drawLine(QPointF(center.x() + 10, center.y()), QPointF(center.x() + 10, center.y() + 5))

        # Draw roll indicator scale (top arc)
        painter.setPen(QPen(QColor(255, 255, 255, 100), 1))
        painter.drawArc(QRectF(center.x() - radius + 10, center.y() - radius + 10, (radius - 10)*2, (radius - 10)*2), 30*16, 120*16)
        
        # Roll tick marks
        for r in [-60, -45, -30, -15, 0, 15, 30, 45, 60]:
            rad = math.radians(-r - 90)
            x1 = center.x() + (radius - 10) * math.cos(rad)
            y1 = center.y() + (radius - 10) * math.sin(rad)
            x2 = center.x() + (radius - 16) * math.cos(rad)
            y2 = center.y() + (radius - 16) * math.sin(rad)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # Roll needle pointing to current roll
        rad_curr = math.radians(-self.roll - 90)
        nx = center.x() + (radius - 12) * math.cos(rad_curr)
        ny = center.y() + (radius - 12) * math.sin(rad_curr)
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(Theme.COLOR_ACCENT)))
        
        # Draw a small triangle pointing inwards
        arrow = QPolygonF()
        # Tip of arrow
        arrow.append(QPointF(nx, ny))
        # Base points
        rad_b1 = rad_curr + math.radians(4)
        rad_b2 = rad_curr - math.radians(4)
        arrow.append(QPointF(center.x() + (radius - 5) * math.cos(rad_b1), center.y() + (radius - 5) * math.sin(rad_b1)))
        arrow.append(QPointF(center.x() + (radius - 5) * math.cos(rad_b2), center.y() + (radius - 5) * math.sin(rad_b2)))
        painter.drawPolygon(arrow)

        painter.restore() # End clip region


class CompassWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.heading = 0.0 # 0 to 360 degrees
        self.setMinimumSize(100, 100)
        self.setMaximumSize(120, 120)

    def set_heading(self, heading):
        self.heading = heading % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        radius = min(width, height) / 2.0
        center = QPointF(width / 2.0, height / 2.0)

        # Draw background ring
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1.5))
        painter.setBrush(QBrush(QColor(16, 18, 21, 180)))
        painter.drawEllipse(center, radius - 2, radius - 2)

        # Draw rotating compass dial
        painter.save()
        painter.translate(center.x(), center.y())
        painter.rotate(-self.heading)

        # Draw ticks and labels
        font = QFont(Theme.FONT_FAMILY, 8, QFont.Weight.Bold)
        painter.setFont(font)

        for deg in range(0, 360, 15):
            rad = math.radians(deg - 90)
            is_cardinal = deg % 90 == 0
            is_subcardinal = deg % 45 == 0 and not is_cardinal
            
            # Tick length
            t_len = 8 if is_cardinal else (6 if is_subcardinal else 3)
            pen_w = 2.0 if is_cardinal else (1.0 if is_subcardinal else 0.7)
            
            painter.setPen(QPen(QColor(Theme.COLOR_ACCENT) if is_cardinal else QColor(255, 255, 255, 120), pen_w))
            
            x1 = (radius - 2) * math.cos(rad)
            y1 = (radius - 2) * math.sin(rad)
            x2 = (radius - 2 - t_len) * math.cos(rad)
            y2 = (radius - 2 - t_len) * math.sin(rad)
            
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
            
            # Text label
            if is_cardinal:
                label = {0: "N", 90: "E", 180: "S", 270: "W"}[deg]
                painter.setPen(QPen(QColor(Theme.COLOR_ACCENT) if deg == 0 else QColor(255, 255, 255, 220), 1))
                # Position text
                tx = (radius - 16) * math.cos(rad)
                ty = (radius - 16) * math.sin(rad)
                rect = QRectF(tx - 10, ty - 6, 20, 12)
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)
            elif is_subcardinal:
                label = {45: "NE", 135: "SE", 225: "SW", 315: "NW"}[deg]
                painter.setPen(QPen(QColor(255, 255, 255, 130), 1))
                tx = (radius - 16) * math.cos(rad)
                ty = (radius - 16) * math.sin(rad)
                rect = QRectF(tx - 10, ty - 6, 20, 12)
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)

        painter.restore()

        # Static indicator (pointer at top pointing to current heading)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(Theme.COLOR_CRITICAL)))
        
        arrow = QPolygonF()
        arrow.append(QPointF(center.x(), center.y() - radius + 2))
        arrow.append(QPointF(center.x() - 6, center.y() - radius + 10))
        arrow.append(QPointF(center.x() + 6, center.y() - radius + 10))
        painter.drawPolygon(arrow)

        # Draw digital heading readout in center
        painter.setPen(QPen(QColor(255, 255, 255), 1))
        font_c = QFont(Theme.FONT_FAMILY, 9, QFont.Weight.Bold)
        painter.setFont(font_c)
        rect_c = QRectF(center.x() - 25, center.y() - 9, 50, 18)
        painter.drawText(rect_c, Qt.AlignmentFlag.AlignCenter, f"{int(self.heading)}°")


class TelemetryOverlayBlock(QWidget):
    def __init__(self, title, unit="", parent=None):
        super().__init__(parent)
        self.value = 0.0
        self.unit = unit
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: rgba(16, 18, 21, 0.65);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QLabel {{
                background: transparent;
                border: none;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(1)

        self.title_label = QLabel(title.upper())
        self.title_label.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 8px; font-weight: bold;")
        
        self.value_label = QLabel(f"0.0 {unit}")
        self.value_label.setStyleSheet(f"color: {Theme.COLOR_TEXT_PRIMARY}; font-size: 13px; font-weight: bold;")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_value(self, val, custom_str=None):
        self.value = val
        if custom_str:
            self.value_label.setText(custom_str)
        else:
            if isinstance(val, float):
                self.value_label.setText(f"{val:.1f} {self.unit}")
            else:
                self.value_label.setText(f"{val} {self.unit}")


class TelemetryDashboardOverlay(QWidget):
    """Container widget overlaying FPV feed with telemetry grids"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Master layout covering the screen
        layout = QGridLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Left HUD Column: Speed, Altitude
        self.air_speed_widget = TelemetryOverlayBlock("Air Speed", "m/s")
        self.ground_speed_widget = TelemetryOverlayBlock("Ground Speed", "m/s")
        self.altitude_widget = TelemetryOverlayBlock("Altitude", "m")
        self.vertical_speed_widget = TelemetryOverlayBlock("Vert Speed", "m/s")

        left_hud = QVBoxLayout()
        left_hud.setSpacing(6)
        left_hud.addWidget(self.air_speed_widget)
        left_hud.addWidget(self.ground_speed_widget)
        left_hud.addWidget(self.altitude_widget)
        left_hud.addWidget(self.vertical_speed_widget)
        left_hud.addStretch()

        # Center Column: Horizon & Compass
        self.horizon = ArtificialHorizon()
        self.compass = CompassWidget()

        center_hud = QVBoxLayout()
        center_hud.setSpacing(8)
        center_hud.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        center_hud.addWidget(self.compass)
        center_hud.addStretch()
        center_hud.addWidget(self.horizon)

        # Right HUD Column: Distance to Home, Heading, Mode, Current Draw
        self.dist_home_widget = TelemetryOverlayBlock("Dist To Home", "m")
        self.heading_widget = TelemetryOverlayBlock("Heading", "°")
        self.mode_widget = TelemetryOverlayBlock("Flight Mode")
        self.current_draw_widget = TelemetryOverlayBlock("Current Draw", "A")

        right_hud = QVBoxLayout()
        right_hud.setSpacing(6)
        right_hud.addWidget(self.dist_home_widget)
        right_hud.addWidget(self.heading_widget)
        right_hud.addWidget(self.mode_widget)
        right_hud.addWidget(self.current_draw_widget)
        right_hud.addStretch()

        # Assemble layout
        layout.addLayout(left_hud, 0, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(center_hud, 0, 1, Qt.AlignmentFlag.AlignCenter)
        layout.addLayout(right_hud, 0, 2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 2)
        layout.setColumnStretch(2, 1)

    def update_telemetry(self, data):
        if not data.get("connected", False):
            # Show empty or default states
            self.mode_widget.set_value(0, "DISCONNECTED")
            return

        self.horizon.set_attitude(data.get("roll", 0.0), data.get("pitch", 0.0))
        self.compass.set_heading(data.get("heading", 0.0))
        
        self.air_speed_widget.set_value(data.get("air_speed", 0.0))
        self.ground_speed_widget.set_value(data.get("ground_speed", 0.0))
        self.altitude_widget.set_value(data.get("altitude", 0.0))
        
        vs = data.get("vertical_speed", 0.0)
        vs_sign = "+" if vs >= 0 else ""
        self.vertical_speed_widget.set_value(vs, f"{vs_sign}{vs:.1f} m/s")
        
        self.dist_home_widget.set_value(data.get("dist_to_home", 0))
        self.heading_widget.set_value(int(data.get("heading", 0.0)))
        
        mode = data.get("flight_mode", "STABILIZE")
        # Color flight modes based on safety/complexity
        mode_style = "color: #FFFFFF; font-size: 11px; font-weight: bold;"
        if mode in ["FAILSAFE", "RTH"]:
            mode_style = f"color: {Theme.COLOR_CRITICAL}; font-size: 11px; font-weight: bold;"
        elif mode in ["AUTO", "MISSION"]:
            mode_style = f"color: {Theme.COLOR_ACCENT}; font-size: 11px; font-weight: bold;"
        self.mode_widget.value_label.setStyleSheet(mode_style)
        self.mode_widget.set_value(0, mode)
        
        curr = data.get("current_draw", 0.0)
        cell = data.get("cell_voltage", 4.20)
        self.current_draw_widget.set_value(curr, f"{curr:.1f}A ({cell:.2f}V/c)")
