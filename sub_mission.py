from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt, pyqtSignal, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QPolygonF
import math
from theme import Theme

class VectorMapWidget(QWidget):
    """Draws a premium simulated airfield vector map, flight path track, and current drone location"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(250, 250)
        
        # Define some hardcoded waypoint coordinates relative to map center
        self.waypoints = [
            QPointF(-100, -80),  # WP 1
            QPointF(40, -120),  # WP 2
            QPointF(120, -10),  # WP 3
            QPointF(0, 80),     # WP 4
        ]
        self.drone_pos = QPointF(-100, -80)
        self.active_wp_idx = 0
        self.heading = 0.0

    def update_drone_map_pos(self, data):
        # Animate drone flying along path
        if not self.waypoints:
            return
            
        target = self.waypoints[self.active_wp_idx]
        dx = target.x() - self.drone_pos.x()
        dy = target.y() - self.drone_pos.y()
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist < 2.0:
            # Advance to next waypoint
            self.active_wp_idx = (self.active_wp_idx + 1) % len(self.waypoints)
        else:
            # Move towards target
            step = 1.0 # movement speed on map
            self.drone_pos.setX(self.drone_pos.x() + (dx / dist) * step)
            self.drone_pos.setY(self.drone_pos.y() + (dy / dist) * step)
            
            # Heading calculated from vector movement
            self.heading = math.degrees(math.atan2(dy, dx)) + 90
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        center = QPointF(w / 2.0, h / 2.0)

        # Draw grid backdrop
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(16, 20, 24)))
        painter.drawRect(0, 0, w, h)

        # Concentric distance rings
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 10), 1, Qt.PenStyle.DashLine))
        painter.drawEllipse(center, 60, 60)
        painter.drawEllipse(center, 120, 120)
        painter.drawEllipse(center, 180, 180)

        # Draw scale text
        painter.setPen(QPen(QColor(255, 255, 255, 60), 1))
        painter.setFont(QFont(Theme.FONT_FAMILY, 7))
        painter.drawText(int(center.x() + 65), int(center.y() + 3), "50m")
        painter.drawText(int(center.x() + 125), int(center.y() + 3), "100m")

        # Draw a simulated runways or boundary lines
        painter.setPen(QPen(QColor(255, 255, 255, 15), 1.5))
        # Runway outline
        runway = QPolygonF([
            QPointF(center.x() - 140, center.y() + 40),
            QPointF(center.x() + 140, center.y() - 30),
            QPointF(center.x() + 130, center.y() - 50),
            QPointF(center.x() - 150, center.y() + 20),
        ])
        painter.setBrush(QBrush(QColor(255, 255, 255, 4)))
        painter.drawPolygon(runway)

        # Draw Waypoint Mission Track lines (dotted orange/blue line)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(Theme.COLOR_ACCENT + "88"), 1.5, Qt.PenStyle.DashLine))
        
        # Connect home point to WP1
        home_pos = center
        painter.drawLine(home_pos, center + self.waypoints[0])
        
        for idx in range(len(self.waypoints) - 1):
            p1 = center + self.waypoints[idx]
            p2 = center + self.waypoints[idx+1]
            painter.drawLine(p1, p2)
            
        # Connect last WP back to home
        painter.drawLine(center + self.waypoints[-1], home_pos)

        # Draw Waypoint Nodes
        font_wp = QFont(Theme.FONT_FAMILY, 8, QFont.Weight.Bold)
        painter.setFont(font_wp)
        for idx, wp in enumerate(self.waypoints):
            wp_screen = center + wp
            
            # Active WP is glowing cyan, others are secondary
            is_active = (idx == self.active_wp_idx)
            node_color = QColor(Theme.COLOR_ACCENT) if is_active else QColor(Theme.COLOR_TEXT_SECONDARY)
            
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(node_color))
            painter.drawEllipse(wp_screen, 6, 6)
            
            # Text tag
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            painter.drawText(QRectF(wp_screen.x() + 8, wp_screen.y() - 8, 40, 16), Qt.AlignmentFlag.AlignVCenter, f"WP{idx+1}")

        # Draw Home position (yellow H icon)
        painter.setPen(QPen(QColor(Theme.COLOR_WARNING), 1.5))
        painter.setBrush(QBrush(QColor(Theme.COLOR_WARNING + "33")))
        painter.drawEllipse(home_pos, 8, 8)
        painter.setFont(QFont(Theme.FONT_FAMILY, 8, QFont.Weight.Bold))
        painter.setPen(QPen(QColor(Theme.COLOR_WARNING), 1))
        painter.drawText(QRectF(home_pos.x() - 6, home_pos.y() - 6, 12, 12), Qt.AlignmentFlag.AlignCenter, "H")

        # Draw Drone Position symbol (rotating triangle with direction header vector)
        painter.save()
        drone_screen = center + self.drone_pos
        painter.translate(drone_screen.x(), drone_screen.y())
        painter.rotate(self.heading)

        # Direction vector line
        painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1, Qt.PenStyle.DashLine))
        painter.drawLine(0, 0, 0, -25)

        # Drone triangle
        painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1.5))
        painter.setBrush(QBrush(QColor(Theme.COLOR_CRITICAL)))
        
        drone_poly = QPolygonF([
            QPointF(0, -8),
            QPointF(-6, 6),
            QPointF(0, 2),
            QPointF(6, 6),
        ])
        painter.drawPolygon(drone_poly)
        painter.restore()


class SubMissionScreen(QWidget):
    # Emitted when exiting to central launcher
    back_to_launcher = pyqtSignal()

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
        
        title_label = QLabel("MISSION CONTROLLER — AUTONOMOUS MISSION PLANNER")
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #FFFFFF;")
        
        header.addWidget(back_btn)
        header.addWidget(title_label)
        header.addStretch()

        upload_btn = QPushButton("UPLOAD MISSION")
        upload_btn.setProperty("class", "AccentButton")
        upload_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #101215; font-size: 10px; font-weight: bold; padding: 4px 8px; border: none;")
        header.addWidget(upload_btn)
        
        layout.addLayout(header)

        # Main Area: Left (Map) + Right (Waypoint List Editor)
        main_area = QHBoxLayout()
        main_area.setSpacing(8)

        # Map Panel
        map_panel = QFrame()
        map_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
        """)
        map_layout = QVBoxLayout(map_panel)
        map_layout.setContentsMargins(4, 4, 4, 4)
        
        self.map_widget = VectorMapWidget(self)
        map_layout.addWidget(self.map_widget)
        
        main_area.addWidget(map_panel, stretch=5)

        # Waypoint Editor Panel
        editor_panel = QFrame()
        editor_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
        """)
        editor_layout = QVBoxLayout(editor_panel)
        editor_layout.setContentsMargins(6, 6, 6, 6)
        editor_layout.setSpacing(6)

        editor_title = QLabel("WAYPOINT SEQUENCE")
        editor_title.setStyleSheet("font-size: 10px; font-weight: bold; color: rgba(255,255,255,0.4);")
        editor_layout.addWidget(editor_title)

        # Waypoint sequence table
        self.wp_table = QTableWidget(4, 3)
        self.wp_table.setHorizontalHeaderLabels(["ID", "Alt (m)", "Action"])
        self.wp_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.wp_table.setStyleSheet("font-size: 9px;")
        
        wps = [
            ("WP 1", "30.0", "Hold 5s"),
            ("WP 2", "40.0", "None"),
            ("WP 3", "35.0", "Photo Trigger"),
            ("WP 4", "25.0", "Land Target")
        ]
        for r, (wp_id, alt, action) in enumerate(wps):
            self.wp_table.setItem(r, 0, QTableWidgetItem(wp_id))
            self.wp_table.setItem(r, 1, QTableWidgetItem(alt))
            self.wp_table.setItem(r, 2, QTableWidgetItem(action))
            
        editor_layout.addWidget(self.wp_table)

        # Editor controls
        edit_buttons = QHBoxLayout()
        edit_buttons.setSpacing(6)

        add_btn = QPushButton("+ ADD WP")
        add_btn.setStyleSheet("font-size: 9px; padding: 4px 6px;")
        clear_btn = QPushButton("CLEAR ALL")
        clear_btn.setStyleSheet("font-size: 9px; padding: 4px 6px;")

        edit_buttons.addWidget(add_btn)
        edit_buttons.addWidget(clear_btn)
        editor_layout.addLayout(edit_buttons)

        main_area.addWidget(editor_panel, stretch=3)
        layout.addLayout(main_area)

    def update_telemetry(self, data):
        # Update drone vector map pos during simulator ticks
        self.map_widget.update_drone_map_pos(data)
        
        # Highlight active waypoint index in waypoint list table
        curr_idx = self.map_widget.active_wp_idx
        self.wp_table.selectRow(curr_idx)
