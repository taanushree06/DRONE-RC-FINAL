from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QButtonGroup
from PyQt6.QtCore import pyqtSignal, Qt
from theme import Theme

class NavigationBar(QWidget):
    # Signal emitted when a tab is changed, passing the tab index
    tab_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(48)
        self.setObjectName("navBar")
        self.setStyleSheet(f"""
            #navBar {{
                background-color: {Theme.COLOR_PANEL};
                border-top: 1px solid rgba(255, 255, 255, 0.08);
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: {Theme.COLOR_TEXT_SECONDARY};
                font-size: 13px;
                font-weight: bold;
                padding: 0px;
                min-width: 100px;
            }}
            QPushButton:hover {{
                color: #FFFFFF;
                background-color: rgba(255, 255, 255, 0.03);
            }}
            QPushButton:checked {{
                color: {Theme.COLOR_ACCENT};
                background-color: rgba(0, 200, 255, 0.05);
                border-bottom: 3px solid {Theme.COLOR_ACCENT};
            }}
        """)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.button_group.idClicked.connect(self._on_button_clicked)

        # Tab configuration
        tabs = [
            ("HOME", 0),
            ("APPLICATIONS", 1),
            ("ELRS", 2),
            ("AI ASSISTANT", 3),
            ("HEALTH", 4),
            ("SETTINGS", 5)
        ]

        for text, index in tabs:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setFixedHeight(48)
            if index == 0:
                btn.setChecked(True)
            layout.addWidget(btn)
            self.button_group.addButton(btn, index)

    def _on_button_clicked(self, index):
        self.tab_changed.emit(index)

    def select_tab(self, index):
        btn = self.button_group.button(index)
        if btn:
            btn.setChecked(True)
