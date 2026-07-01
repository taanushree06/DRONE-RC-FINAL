from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QLinearGradient
import random
from theme import Theme

class SignalGraphWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rssi_history = []
        self.lq_history = []
        self.max_points = 60
        self.setMinimumHeight(110)
        self.setStyleSheet(f"background-color: {Theme.COLOR_BG}; border-radius: 8px;")

    def add_data(self, rssi, lq):
        self.rssi_history.append(rssi)
        self.lq_history.append(lq)
        if len(self.rssi_history) > self.max_points:
            self.rssi_history.pop(0)
            self.lq_history.pop(0)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        # Draw grid
        grid_pen = QPen(QColor(255, 255, 255, 12), 1, Qt.PenStyle.DashLine)
        painter.setPen(grid_pen)
        rows = 4
        cols = 6
        for r in range(1, rows):
            y = int(height * r / rows)
            painter.drawLine(0, y, width, y)
        for c in range(1, cols):
            x = int(width * c / cols)
            painter.drawLine(x, 0, x, height)

        if not self.rssi_history:
            return

        # Dimensions & padding
        pad_top = 10
        pad_bottom = 15
        pad_left = 35
        pad_right = 10
        plot_w = width - pad_left - pad_right
        plot_h = height - pad_top - pad_bottom

        # Helper to map RSSI to Y (-120 dBm to -30 dBm range)
        def get_rssi_y(val):
            val = max(-120, min(-30, val))
            pct = (val - (-120)) / ((-30) - (-120))
            return pad_top + plot_h * (1.0 - pct)

        # Helper to map LQ to Y (0% to 100%)
        def get_lq_y(val):
            val = max(0, min(100, val))
            pct = val / 100.0
            return pad_top + plot_h * (1.0 - pct)

        # Draw Axis Labels
        painter.setPen(QPen(QColor(Theme.COLOR_TEXT_SECONDARY), 1))
        painter.setFont(QFont(Theme.FONT_FAMILY, 7))
        painter.drawText(5, int(get_rssi_y(-30)), "-30dBm")
        painter.drawText(5, int(get_rssi_y(-75)), "-75dBm")
        painter.drawText(5, int(get_rssi_y(-120)), "-120dBm")

        # Step size
        n = len(self.rssi_history)
        step = plot_w / (self.max_points - 1) if self.max_points > 1 else plot_w

        # Draw curves
        rssi_points = []
        lq_points = []
        for i in range(n):
            x = pad_left + i * step
            rssi_points.append(QPointF(x, get_rssi_y(self.rssi_history[i])))
            lq_points.append(QPointF(x, get_lq_y(self.lq_history[i])))

        # Draw RSSI Fill and Line (Amber/Orange)
        if len(rssi_points) > 1:
            # Create path for fill
            painter.save()
            grad = QLinearGradient(0, pad_top, 0, pad_top + plot_h)
            grad.setColorAt(0, QColor(Theme.COLOR_WARNING + "28")) # Faint transparent orange
            grad.setColorAt(1, QColor(Theme.COLOR_WARNING + "00"))
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.PenStyle.NoPen)
            
            fill_poly = [QPointF(pad_left, pad_top + plot_h)] + rssi_points + [QPointF(rssi_points[-1].x(), pad_top + plot_h)]
            painter.drawPolygon(fill_poly)
            painter.restore()

            # Line
            painter.setPen(QPen(QColor(Theme.COLOR_WARNING), 1.5))
            for i in range(len(rssi_points) - 1):
                painter.drawLine(rssi_points[i], rssi_points[i+1])

        # Draw LQ Line (Cyan/Accent)
        if len(lq_points) > 1:
            painter.setPen(QPen(QColor(Theme.COLOR_ACCENT), 1.5))
            for i in range(len(lq_points) - 1):
                painter.drawLine(lq_points[i], lq_points[i+1])

        # Legend Overlay
        painter.setPen(QPen(QColor(255, 255, 255, 200), 1))
        painter.setFont(QFont(Theme.FONT_FAMILY, 8, QFont.Weight.Bold))
        painter.drawText(width - 150, 15, f"RSSI: {self.rssi_history[-1]} dBm")
        
        painter.setPen(QPen(QColor(Theme.COLOR_ACCENT), 1))
        painter.drawText(width - 70, 15, f"LQ: {self.lq_history[-1]}%")


class SignalQualityHeatmap(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.channels = 24  # 24 RF bins
        # Initialize values
        self.channel_levels = [random.randint(20, 80) for _ in range(self.channels)]
        self.channel_history = [[val] for val in self.channel_levels]
        self.max_history = 8
        self.setMinimumHeight(100)

    def scan_tick(self):
        for i in range(self.channels):
            # Noise drift
            diff = random.randint(-8, 8)
            new_val = max(5, min(95, self.channel_levels[i] + diff))
            self.channel_levels[i] = new_val
            
            self.channel_history[i].append(new_val)
            if len(self.channel_history[i]) > self.max_history:
                self.channel_history[i].pop(0)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        # Grid settings
        cell_gap = 2
        col_w = (width - (self.channels + 1) * cell_gap) / self.channels
        row_h = (height - (self.max_history + 1) * cell_gap) / self.max_history

        for col in range(self.channels):
            history = self.channel_history[col]
            for row in range(self.max_history):
                # Ensure we have data
                if row < len(history):
                    val = history[row]
                else:
                    val = 0
                
                # Determine cell color based on noise level (0-100)
                # Lower noise is green, higher is red
                if val < 40:
                    c = QColor(Theme.COLOR_SUCCESS) # clean
                elif val < 70:
                    # Orange/Yellow
                    c = QColor(Theme.COLOR_WARNING)
                else:
                    c = QColor(Theme.COLOR_CRITICAL)
                
                # Fade color for older historical rows (top rows = oldest, bottom = newest)
                alpha = int(255 * (row + 1) / self.max_history)
                c.setAlpha(alpha)

                x = cell_gap + col * (col_w + cell_gap)
                y = cell_gap + row * (row_h + cell_gap)

                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(c))
                painter.drawRoundedRect(QRectF(x, y, col_w, row_h), 2, 2)

        # Label channels
        painter.setPen(QPen(QColor(255, 255, 255, 80), 1))
        painter.setFont(QFont(Theme.FONT_FAMILY, 6))
        painter.drawText(QRectF(5, height - 12, 100, 10), Qt.AlignmentFlag.AlignLeft, "Ch 1 (868/915Mhz)")
        painter.drawText(QRectF(width - 105, height - 12, 100, 10), Qt.AlignmentFlag.AlignRight, f"Ch {self.channels} (ELRS Hop)")
