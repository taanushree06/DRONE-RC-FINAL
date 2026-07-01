from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget, QSlider, QComboBox, QCheckBox, QScrollArea
from PyQt6.QtCore import Qt, pyqtSignal
from theme import Theme

class SettingsScreen(QWidget):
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
        title_label = QLabel("SYSTEM CONFIGURATION & OPERATING SETTINGS")
        title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: rgba(255, 255, 255, 0.4);")
        header.addWidget(title_label)
        layout.addLayout(header)

        # Workspace: Left categories list (scrollable), Right options layout
        workspace = QHBoxLayout()
        workspace.setSpacing(8)

        # Left categories list panel
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        list_container = QFrame()
        list_container.setStyleSheet(f"""
            QFrame {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                border-bottom: 1px solid rgba(255, 255, 255, 0.04);
                text-align: left;
                padding: 10px 12px;
                font-size: 11px;
                color: {Theme.COLOR_TEXT_SECONDARY};
                font-weight: bold;
                border-radius: 0px;
            }}
            QPushButton:hover {{
                color: #FFFFFF;
                background-color: rgba(255, 255, 255, 0.03);
            }}
            QPushButton:checked {{
                color: {Theme.COLOR_ACCENT};
                background-color: rgba(0, 200, 255, 0.05);
                border-left: 3px solid {Theme.COLOR_ACCENT};
            }}
        """)
        list_layout = QVBoxLayout(list_container)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.setSpacing(0)

        categories = [
            "Display", "Controller Calibration", "Radio Settings", 
            "WiFi Connection", "AI Accelerator Configuration", "System Updates"
        ]

        self.cat_group = []
        for idx, cat in enumerate(categories):
            btn = QPushButton(cat.upper())
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            list_layout.addWidget(btn)
            self.cat_group.append(btn)

        list_layout.addStretch()
        scroll_area.setWidget(list_container)
        
        workspace.addWidget(scroll_area, stretch=3)

        # Right settings options panel
        self.options_stack = QStackedWidget()
        self.options_stack.setStyleSheet(f"""
            QStackedWidget {{
                background-color: {Theme.COLOR_PANEL};
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }}
            QLabel {{
                background: transparent;
            }}
        """)

        # Add pages to Stack
        self.options_stack.addWidget(self._create_display_page())
        self.options_stack.addWidget(self._create_calibration_page())
        self.options_stack.addWidget(self._create_radio_page())
        self.options_stack.addWidget(self._create_wifi_page())
        self.options_stack.addWidget(self._create_ai_page())
        self.options_stack.addWidget(self._create_updates_page())

        workspace.addWidget(self.options_stack, stretch=5)
        layout.addLayout(workspace)

        # Connect category buttons
        for idx, btn in enumerate(self.cat_group):
            btn.clicked.connect(self._category_clicked)

    def _category_clicked(self):
        sender = self.sender()
        for idx, btn in enumerate(self.cat_group):
            if btn == sender:
                btn.setChecked(True)
                self.options_stack.setCurrentIndex(idx)
            else:
                btn.setChecked(False)

    def _create_display_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("DISPLAY CONFIGURATION")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        # Brightness Slider
        layout.addWidget(QLabel("Screen Brightness:"))
        brightness_slider = QSlider(Qt.Orientation.Horizontal)
        brightness_slider.setRange(20, 100)
        brightness_slider.setValue(80)
        brightness_slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                border: 1px solid rgba(255,255,255,0.1);
                height: 6px;
                background: rgba(0,0,0,0.3);
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {Theme.COLOR_ACCENT};
                width: 16px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 8px;
            }}
        """)
        layout.addWidget(brightness_slider)

        # Sleep Timeout
        layout.addWidget(QLabel("Sleep Timeout:"))
        sleep_box = QComboBox()
        sleep_box.addItems(["Never", "1 Minute", "5 Minutes", "10 Minutes"])
        sleep_box.setCurrentText("5 Minutes")
        layout.addWidget(sleep_box)

        # Outdoor mode
        chk_outdoor = QCheckBox("Enable High Contrast Outdoor Mode")
        layout.addWidget(chk_outdoor)

        layout.addStretch()
        return page

    def _create_calibration_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("RC CONTROLLER CALIBRATION")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        info = QLabel("Calibrate the dual hardware joysticks on the smart controller shell. Ensure both sticks are centered.")
        info.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 10px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        calib_btn = QPushButton("CALIBRATE STICK ENDPOINTS")
        calib_btn.setStyleSheet(f"background-color: {Theme.COLOR_SEC_ACCENT}; color: #FFFFFF; font-weight: bold;")
        layout.addWidget(calib_btn)

        layout.addStretch()
        return page

    def _create_radio_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("RADIO PROTOCOLS & BAUDRATES")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        # Protocol Select
        layout.addWidget(QLabel("Active Radio Link:"))
        proto_box = QComboBox()
        proto_box.addItems(["ExpressLRS (ELRS)", "HM30 Telemetry Link", "Direct MAVLink Radio"])
        proto_box.setCurrentText("ExpressLRS (ELRS)")
        layout.addWidget(proto_box)

        # Baud Rate
        layout.addWidget(QLabel("Baud Rate Configuration:"))
        baud_box = QComboBox()
        baud_box.addItems(["57600 bps", "115200 bps", "460800 bps", "921600 bps"])
        baud_box.setCurrentText("115200 bps")
        layout.addWidget(baud_box)

        layout.addStretch()
        return page

    def _create_wifi_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("WIFI NETWORKING SETUP")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        wifi_list = QComboBox()
        wifi_list.addItems(["QGTech_Base_AP (Connected)", "Field_Telemetry_HQ", "Mobile_Hotspot_UAV", "Search_Add_Network..."])
        layout.addWidget(wifi_list)

        disconnect_btn = QPushButton("DISCONNECT WIFI")
        disconnect_btn.setStyleSheet(f"color: {Theme.COLOR_CRITICAL};")
        layout.addWidget(disconnect_btn)

        layout.addStretch()
        return page

    def _create_ai_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("AI ACCELERATOR ENGINE")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        # NPU selection
        layout.addWidget(QLabel("AI Hardware Accelerator:"))
        npu_box = QComboBox()
        npu_box.addItems(["Hailo-8 M.2 Module", "Google Coral TPU USB", "Raspberry Pi CPU (Fallback)"])
        npu_box.setCurrentText("Hailo-8 M.2 Module")
        layout.addWidget(npu_box)

        # Precision
        layout.addWidget(QLabel("Inference Optimization Mode:"))
        precision_box = QComboBox()
        precision_box.addItems(["FP16 Precision", "INT8 Quantized (Optimized)", "FP32 Full"])
        precision_box.setCurrentText("INT8 Quantized (Optimized)")
        layout.addWidget(precision_box)

        layout.addStretch()
        return page

    def _create_updates_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        title = QLabel("FIRMWARE & OPERATING SYSTEM UPDATES")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {Theme.COLOR_ACCENT};")
        layout.addWidget(title)

        info = QLabel("QGTech GCS version: v1.4.2-stable\nRaspberry Pi OS kernel: 6.1.21-v8\nNPU Driver: HailoRT v4.12.0")
        info.setStyleSheet(f"color: {Theme.COLOR_TEXT_SECONDARY}; font-size: 10px;")
        layout.addWidget(info)

        update_btn = QPushButton("CHECK FOR SYSTEM UPDATES")
        update_btn.setProperty("class", "AccentButton")
        update_btn.setStyleSheet(f"background-color: {Theme.COLOR_ACCENT}; color: #101215; font-weight: bold; border: none;")
        update_btn.clicked.connect(self._check_updates)
        layout.addWidget(update_btn)

        layout.addStretch()
        return page

    def _check_updates(self):
        from widgets.alert import AlertDialog
        dialog = AlertDialog("Update Status", "Your Ground Control Station OS is up to date.", "warning", self)
        dialog.exec()
