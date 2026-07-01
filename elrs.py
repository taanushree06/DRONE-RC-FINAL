from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, QGridLayout
from PyQt6.QtCore import Qt, QTimer
from widgets.graphs import SignalGraphWidget, SignalQualityHeatmap
from theme import Theme

class ELRSScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
        # Local timer to trigger scanning ticks on the RF heatmap
        self.scan_timer = QTimer(self)
        self.scan_timer.timeout.connect(self.heatmap.scan_tick)
        self.scan_timer.start(800)

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Title
        header = QHBoxLayout()
        title_label = QLabel("EXPRESSLRS DIAGNOSTICS & RF LINK MONITOR")
        title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        header.addWidget(title_label)
        layout.addLayout(header)

        # Workspace: Left metrics grid, Right scrolling charts & heatmap
        workspace = QHBoxLayout()
        workspace.setSpacing(8)

        # Left metrics panel
        self.metrics_panel = QFrame()
        self.metrics_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QLabel {{
                background: transparent;
            }}
        """)
        metrics_layout = QVBoxLayout(self.metrics_panel)
        metrics_layout.setContentsMargins(8, 8, 8, 8)
        metrics_layout.setSpacing(6)

        grid = QGridLayout()
        grid.setSpacing(6)

        # Add data fields
        self.lbl_rssi = QLabel("RSSI: --- dBm")
        self.lbl_lq = QLabel("Link Quality: --%")
        self.lbl_snr = QLabel("SNR: -- dB")
        self.lbl_rate = QLabel("Packet Rate: 500Hz")
        self.lbl_mode = QLabel("RF Mode: F1000")
        self.lbl_power = QLabel("TX Power: 250mW")
        self.lbl_match = QLabel("Model Match: ON")
        self.lbl_failsafe = QLabel("Failsafe State: SAFE")

        labels = [
            ("RSSI Strength", self.lbl_rssi),
            ("Link Quality (LQ)", self.lbl_lq),
            ("Signal-Noise Ratio", self.lbl_snr),
            ("Active Packet Rate", self.lbl_rate),
            ("ELRS RF Mode", self.lbl_mode),
            ("Transmit Power", self.lbl_power),
            ("Model Match", self.lbl_match),
            ("Failsafe Status", self.lbl_failsafe)
        ]

        for idx, (title, lbl) in enumerate(labels):
            lbl_title = QLabel(title.upper())
            lbl_title.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
            
            lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #FFFFFF;")
            
            # Sub-panel for each metric
            sub_panel = QFrame()
            sub_panel.setStyleSheet("background-color: rgba(0, 0, 0, 0.2); border-radius: 6px; padding: 4px;")
            sub_layout = QVBoxLayout(sub_panel)
            sub_layout.setContentsMargins(4, 4, 4, 4)
            sub_layout.setSpacing(1)
            sub_layout.addWidget(lbl_title)
            sub_layout.addWidget(lbl)
            
            grid.addWidget(sub_panel, idx // 2, idx % 2)

        metrics_layout.addLayout(grid)
        
        # Details text
        desc = QLabel("ExpressLRS 3.3.0 is configured on UART1. Transmit power is set to Dynamic. Mode rate is 500Hz (Preset).")
        desc.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 9px;")
        desc.setWordWrap(True)
        metrics_layout.addWidget(desc)
        
        workspace.addWidget(self.metrics_panel, stretch=4)

        # Right graphs panel
        graphs_panel = QFrame()
        graphs_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
        """)
        graphs_layout = QVBoxLayout(graphs_panel)
        graphs_layout.setContentsMargins(6, 6, 6, 6)
        graphs_layout.setSpacing(6)

        graph_title = QLabel("LIVE LINK QUALITY & RSSI CURVE")
        graph_title.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        graphs_layout.addWidget(graph_title)

        self.graph = SignalGraphWidget(self)
        graphs_layout.addWidget(self.graph)

        heatmap_title = QLabel("RF CHANNEL INTERFERENCE / DYNAMIC HEATMAP")
        heatmap_title.setStyleSheet("font-size: 8px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        graphs_layout.addWidget(heatmap_title)

        self.heatmap = SignalQualityHeatmap(self)
        graphs_layout.addWidget(self.heatmap)

        workspace.addWidget(graphs_panel, stretch=4)

        layout.addLayout(workspace)

    def update_telemetry(self, data):
        if not data.get("connected", False):
            self.lbl_rssi.setText("RSSI: --- dBm")
            self.lbl_lq.setText("Link Quality: --%")
            self.lbl_snr.setText("SNR: -- dB")
            self.lbl_failsafe.setText("Failsafe State: NO LINK")
            self.lbl_failsafe.setStyleSheet("color: rgba(255, 255, 255, 0.4);")
            return

        rssi = data.get("rssi", -100)
        lq = data.get("lq", 0)
        snr = data.get("snr", 0.0)
        failsafe = data.get("failsafe_active", False)

        self.lbl_rssi.setText(f"RSSI: {rssi} dBm")
        self.lbl_lq.setText(f"Link Quality: {lq}%")
        self.lbl_snr.setText(f"SNR: {snr:.1f} dB")
        
        # Color updates
        if rssi > -70:
            self.lbl_rssi.setStyleSheet(f"color: {Theme.COLOR_SUCCESS}; font-size: 11px; font-weight: bold;")
        elif rssi > -90:
            self.lbl_rssi.setStyleSheet(f"color: {Theme.COLOR_WARNING}; font-size: 11px; font-weight: bold;")
        else:
            self.lbl_rssi.setStyleSheet(f"color: {Theme.COLOR_CRITICAL}; font-size: 11px; font-weight: bold;")

        if lq > 85:
            self.lbl_lq.setStyleSheet(f"color: {Theme.COLOR_SUCCESS}; font-size: 11px; font-weight: bold;")
        elif lq > 50:
            self.lbl_lq.setStyleSheet(f"color: {Theme.COLOR_WARNING}; font-size: 11px; font-weight: bold;")
        else:
            self.lbl_lq.setStyleSheet(f"color: {Theme.COLOR_CRITICAL}; font-size: 11px; font-weight: bold;")

        if failsafe:
            self.lbl_failsafe.setText("Failsafe State: ACTIVE")
            self.lbl_failsafe.setStyleSheet(f"color: {Theme.COLOR_CRITICAL}; font-size: 11px; font-weight: bold;")
        else:
            self.lbl_failsafe.setText("Failsafe State: SAFE")
            self.lbl_failsafe.setStyleSheet(f"color: {Theme.COLOR_SUCCESS}; font-size: 11px; font-weight: bold;")

        # Feed data to scrolling graph
        self.graph.add_data(rssi, lq)
