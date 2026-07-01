from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PyQt6.QtCore import Qt
from theme import Theme

class AlertDialog(QDialog):
    def __init__(self, title, message, severity="critical", parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(320, 180)

        # Style sheet mapping
        accent_color = Theme.COLOR_CRITICAL if severity == "critical" else Theme.COLOR_WARNING
        self.setStyleSheet(f"""
            #dialogFrame {{
                background-color: rgba(26, 30, 36, 0.95);
                border: 2px solid {accent_color};
                border-radius: 12px;
            }}
            QLabel {{
                background: transparent;
            }}
            #titleLabel {{
                font-size: 14px;
                font-weight: bold;
                color: {accent_color};
            }}
            #messageLabel {{
                font-size: 12px;
                color: {Theme.COLOR_TEXT_PRIMARY};
            }}
        """)
        
        self.init_ui(title, message, severity)

    def init_ui(self, title, message, severity):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        frame = QFrame(self)
        frame.setObjectName("dialogFrame")
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(16, 16, 16, 16)
        frame_layout.setSpacing(12)

        # Title block
        title_label = QLabel(title.upper())
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Message text
        message_label = QLabel(message)
        message_label.setObjectName("messageLabel")
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.ok_button = QPushButton("ACKNOWLEDGE")
        if severity == "critical":
            self.ok_button.setProperty("class", "CriticalButton")
            self.ok_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {Theme.COLOR_CRITICAL};
                    color: #FFFFFF;
                    font-size: 11px;
                    font-weight: bold;
                    border: none;
                    border-radius: 6px;
                    min-height: 32px;
                }}
                QPushButton:hover {{
                    background-color: #ff5c54;
                }}
            """)
        else:
            self.ok_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {Theme.COLOR_WARNING};
                    color: #101215;
                    font-size: 11px;
                    font-weight: bold;
                    border: none;
                    border-radius: 6px;
                    min-height: 32px;
                }}
                QPushButton:hover {{
                    background-color: #ffb74d;
                }}
            """)

        self.ok_button.clicked.connect(self.accept)
        btn_layout.addWidget(self.ok_button)

        frame_layout.addWidget(title_label)
        frame_layout.addWidget(message_label)
        frame_layout.addStretch()
        frame_layout.addLayout(btn_layout)

        main_layout.addWidget(frame)
