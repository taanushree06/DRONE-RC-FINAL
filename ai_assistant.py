from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QCheckBox
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont
import random
from theme import Theme

class AICameraFeed(QWidget):
    """Camera view with simulated target lock boxes overlaying the video feed"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.time_tick = 0.0
        
        # Detection states (toggled by right checkboxes)
        self.detect_person = True
        self.detect_vehicle = True
        self.detect_obstacle = True
        self.target_lock = True

        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self._tick)
        self.sim_timer.start(40)

    def _tick(self):
        self.time_tick += 0.04
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Camera frame backdrop
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(12, 14, 18)))
        painter.drawRect(0, 0, w, h)

        # Draw a synthetic video background (e.g. lines, circle grids simulating lens focus)
        painter.setPen(QPen(QColor(255, 255, 255, 6), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QRectF(w/2 - 100, h/2 - 100, 200, 200))
        painter.drawLine(0, int(h/2), w, int(h/2))
        painter.drawLine(int(w/2), 0, int(w/2), h)

        # Drawing loop helpers
        import math
        
        # 1. Person Detection Bounding Box
        if self.detect_person:
            # Drifting target box
            px = w / 2 - 120 + 40 * math.sin(self.time_tick * 0.4)
            py = h / 2 - 50 + 20 * math.cos(self.time_tick * 0.7)
            bw, bh = 45, 90
            
            painter.setPen(QPen(QColor(Theme.COLOR_ACCENT), 1.5))
            painter.drawRect(QRectF(px, py, bw, bh))
            
            # Corner markers
            painter.setBrush(QBrush(QColor(Theme.COLOR_ACCENT)))
            self._draw_box_corners(painter, px, py, bw, bh, 6)
            
            # Label
            painter.setPen(QPen(QColor(Theme.COLOR_ACCENT), 1))
            painter.setFont(QFont(Theme.FONT_FAMILY, 7, QFont.Weight.Bold))
            painter.drawText(int(px), int(py - 4), "PERSON [94%]")

        # 2. Vehicle Detection Box
        if self.detect_vehicle:
            vx = w / 2 + 100 + 60 * math.cos(self.time_tick * 0.3)
            vy = h / 2 + 10 + 30 * math.sin(self.time_tick * 0.5)
            vw, vh = 100, 60
            
            painter.setPen(QPen(QColor(Theme.COLOR_SUCCESS), 1.5))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(QRectF(vx, vy, vw, vh))
            self._draw_box_corners(painter, vx, vy, vw, vh, 6)
            
            painter.setPen(QPen(QColor(Theme.COLOR_SUCCESS), 1))
            painter.setFont(QFont(Theme.FONT_FAMILY, 7, QFont.Weight.Bold))
            painter.drawText(int(vx), int(vy - 4), "VEHICLE [89%]")

        # 3. Obstacle Warning Box
        if self.detect_obstacle:
            # Alert pulse color
            pulse = int(127 + 127 * math.sin(self.time_tick * 8.0))
            obs_color = QColor(255, 152, 0, pulse) # pulsating orange warning
            
            ox = w / 2 - 40
            oy = h / 2 - 100 + 10 * math.sin(self.time_tick * 1.5)
            ow, oh = 80, 50
            
            painter.setPen(QPen(obs_color, 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(QRectF(ox, oy, ow, oh))
            
            painter.setPen(QPen(QColor(Theme.COLOR_WARNING), 1))
            painter.setFont(QFont(Theme.FONT_FAMILY, 7, QFont.Weight.Bold))
            painter.drawText(int(ox), int(oy - 4), "OBSTACLE COLLISION WARNING")

        # 4. Target Tracking Crosshair
        if self.target_lock:
            # Active lock vector marker tracking the person
            tx = w / 2 - 120 + 40 * math.sin(self.time_tick * 0.4) + 22
            ty = h / 2 - 50 + 20 * math.cos(self.time_tick * 0.7) + 45
            
            painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1))
            painter.drawEllipse(QRectF(tx - 12, ty - 12, 24, 24))
            
            painter.drawLine(int(tx - 18), int(ty), int(tx - 6), int(ty))
            painter.drawLine(int(tx + 6), int(ty), int(tx + 18), int(ty))
            painter.drawLine(int(tx), int(ty - 18), int(tx), int(ty - 6))
            painter.drawLine(int(tx), int(ty + 6), int(tx), int(ty + 18))
            
            painter.setPen(QPen(QColor(Theme.COLOR_CRITICAL), 1))
            painter.setFont(QFont(Theme.FONT_FAMILY, 7, QFont.Weight.Bold))
            painter.drawText(int(tx + 16), int(ty + 3), "TRK: TGT01")

        # Static framing
        painter.setPen(QPen(QColor(255, 255, 255, 40), 1))
        painter.drawRect(5, 5, w - 10, h - 10)

    def _draw_box_corners(self, painter, x, y, w, h, len_c):
        # Draw small lines at corners to represent target reticle box
        painter.save()
        painter.setPen(QPen(painter.pen().color(), 3))
        
        # Top-left
        painter.drawLine(int(x), int(y), int(x + len_c), int(y))
        painter.drawLine(int(x), int(y), int(x), int(y + len_c))
        
        # Top-right
        painter.drawLine(int(x + w), int(y), int(x + w - len_c), int(y))
        painter.drawLine(int(x + w), int(y), int(x + w), int(y + len_c))
        
        # Bottom-left
        painter.drawLine(int(x), int(y + h), int(x + len_c), int(y + h))
        painter.drawLine(int(x), int(y + h), int(x), int(y + h - len_c))
        
        # Bottom-right
        painter.drawLine(int(x + w), int(y + h), int(x + w - len_c), int(y + h))
        painter.drawLine(int(x + w), int(y + h), int(x + w), int(y + h - len_c))
        painter.restore()


class AIAssistantScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Main horizontal splits
        workspace = QHBoxLayout()
        workspace.setSpacing(8)

        # 1. Left Video Window
        video_panel = QFrame()
        video_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
        """)
        video_layout = QVBoxLayout(video_panel)
        video_layout.setContentsMargins(4, 4, 4, 4)
        
        self.camera_feed = AICameraFeed(self)
        video_layout.addWidget(self.camera_feed)
        
        workspace.addWidget(video_panel, stretch=6)

        # 2. Right AI Settings Panel
        ai_panel = QFrame()
        ai_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QCheckBox {{
                font-size: 11px;
                color: {Theme.COLOR_TEXT_PRIMARY};
            }}
        """)
        ai_layout = QVBoxLayout(ai_panel)
        ai_layout.setContentsMargins(10, 10, 10, 10)
        ai_layout.setSpacing(8)

        title = QLabel("AI ACCELERATOR DETECTIONS")
        title.setStyleSheet("font-size: 9px; font-weight: bold; color: rgba(255,255,255,0.4);")
        ai_layout.addWidget(title)

        # Checkbox controls
        self.chk_person = QCheckBox("Person Detection")
        self.chk_person.setChecked(True)
        self.chk_person.clicked.connect(self._settings_changed)
        
        self.chk_vehicle = QCheckBox("Vehicle Detection")
        self.chk_vehicle.setChecked(True)
        self.chk_vehicle.clicked.connect(self._settings_changed)

        self.chk_track = QCheckBox("Object Tracking")
        self.chk_track.setChecked(True)
        self.chk_track.clicked.connect(self._settings_changed)

        self.chk_lock = QCheckBox("Target Lock Alert")
        self.chk_lock.setChecked(True)
        self.chk_lock.clicked.connect(self._settings_changed)

        self.chk_landing = QCheckBox("Precision Landing Assist")
        self.chk_obstacle = QCheckBox("Obstacle Collision Guard")
        self.chk_obstacle.setChecked(True)
        self.chk_obstacle.clicked.connect(self._settings_changed)

        ai_layout.addWidget(self.chk_person)
        ai_layout.addWidget(self.chk_vehicle)
        ai_layout.addWidget(self.chk_track)
        ai_layout.addWidget(self.chk_lock)
        ai_layout.addWidget(self.chk_landing)
        ai_layout.addWidget(self.chk_obstacle)
        ai_layout.addStretch()

        workspace.addWidget(ai_panel, stretch=3)
        layout.addLayout(workspace)

        # 3. Bottom AI Status Panel
        status_panel = QFrame()
        status_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QLabel {{
                font-size: 10px;
                font-weight: bold;
                color: {Theme.COLOR_TEXT_SECONDARY};
            }}
        """)
        status_layout = QHBoxLayout(status_panel)
        status_layout.setContentsMargins(12, 6, 12, 6)

        model_lbl = QLabel("MODEL: Hailo-8 Mobilenet-SSD v2")
        model_lbl.setStyleSheet(f"color: {Theme.COLOR_ACCENT};")
        
        fps_lbl = QLabel("INFERENCE: 32 FPS")
        latency_lbl = QLabel("LATENCY: 12.4 ms")
        
        # HW Usage
        npu_lbl = QLabel("HAILO NPU: 42%")
        cpu_lbl = QLabel("PI CPU: 22%")

        status_layout.addWidget(model_lbl)
        status_layout.addStretch()
        status_layout.addWidget(fps_lbl)
        status_layout.addStretch()
        status_layout.addWidget(latency_lbl)
        status_layout.addStretch()
        status_layout.addWidget(npu_lbl)
        status_layout.addStretch()
        status_layout.addWidget(cpu_lbl)

        layout.addWidget(status_panel)

    def _settings_changed(self):
        # Sync toggles to feed renderer
        self.camera_feed.detect_person = self.chk_person.isChecked()
        self.camera_feed.detect_vehicle = self.chk_vehicle.isChecked()
        self.camera_feed.target_lock = self.chk_lock.isChecked()
        self.camera_feed.detect_obstacle = self.chk_obstacle.isChecked()
