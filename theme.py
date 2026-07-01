class Theme:
    # Color Palette
    COLOR_BG = "#101215"
    COLOR_PANEL = "#1A1E24"
    COLOR_ACCENT = "#00C8FF"
    COLOR_SEC_ACCENT = "#4A90E2"
    COLOR_SUCCESS = "#4CAF50"
    COLOR_WARNING = "#FF9800"
    COLOR_CRITICAL = "#FF3B30"
    COLOR_TEXT_PRIMARY = "#FFFFFF"
    COLOR_TEXT_SECONDARY = "#A8B0BC"

    # Font definitions
    FONT_FAMILY = "Segoe UI, Roboto, Helvetica, Arial, sans-serif"

    # Global stylesheet (QSS) for custom styling of standard widgets
    QSS = f"""
    QWidget {{
        font-family: '{FONT_FAMILY}';
        color: {COLOR_TEXT_PRIMARY};
    }}

    /* Main Window styling */
    QMainWindow {{
        background-color: {COLOR_BG};
    }}

    /* Scrollbars for touch screen interaction */
    QScrollBar:vertical {{
        border: none;
        background: rgba(255, 255, 255, 0.05);
        width: 8px;
        margin: 0px;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical {{
        background: rgba(255, 255, 255, 0.15);
        min-height: 20px;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {COLOR_ACCENT};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        border: none;
        background: none;
    }}

    QScrollBar:horizontal {{
        border: none;
        background: rgba(255, 255, 255, 0.05);
        height: 8px;
        margin: 0px;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal {{
        background: rgba(255, 255, 255, 0.15);
        min-width: 20px;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal:hover {{
        background: {COLOR_ACCENT};
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        border: none;
        background: none;
    }}

    /* Standard Glassmorphism Panel styles */
    .GlassPanel {{
        background-color: rgba(26, 30, 36, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
    }}
    .GlassPanelBorderAccent {{
        background-color: rgba(26, 30, 36, 0.85);
        border: 1.5px solid {COLOR_ACCENT};
        border-radius: 12px;
    }}
    .GlassPanelBorderCritical {{
        background-color: rgba(26, 30, 36, 0.85);
        border: 1.5px solid {COLOR_CRITICAL};
        border-radius: 12px;
    }}

    /* Labels */
    QLabel {{
        background: transparent;
    }}
    .LabelSecondary {{
        color: {COLOR_TEXT_SECONDARY};
    }}
    .HeaderLabel {{
        font-weight: bold;
        color: {COLOR_TEXT_PRIMARY};
    }}

    /* Buttons */
    QPushButton {{
        background-color: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 6px 12px;
        color: {COLOR_TEXT_PRIMARY};
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }}
    QPushButton:pressed {{
        background-color: rgba(0, 200, 255, 0.15);
        border: 1px solid {COLOR_ACCENT};
    }}
    QPushButton:disabled {{
        color: rgba(255, 255, 255, 0.2);
        background-color: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }}

    /* Specialized buttons */
    .AccentButton {{
        background-color: {COLOR_ACCENT};
        color: #101215;
        border: none;
        font-weight: bold;
    }}
    .AccentButton:hover {{
        background-color: #33d3ff;
    }}
    .AccentButton:pressed {{
        background-color: #00a0cc;
    }}

    .CriticalButton {{
        background-color: {COLOR_CRITICAL};
        color: #FFFFFF;
        border: none;
        font-weight: bold;
    }}
    .CriticalButton:hover {{
        background-color: #ff5c54;
    }}
    .CriticalButton:pressed {{
        background-color: #cc2f26;
    }}

    .SuccessButton {{
        background-color: {COLOR_SUCCESS};
        color: #FFFFFF;
        border: none;
        font-weight: bold;
    }}
    .SuccessButton:hover {{
        background-color: #66bb6a;
    }}
    .SuccessButton:pressed {{
        background-color: #388e3c;
    }}

    /* Input widgets */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
        background-color: rgba(16, 18, 21, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 6px;
        padding: 5px 8px;
        color: {COLOR_TEXT_PRIMARY};
    }}
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
        border: 1px solid {COLOR_ACCENT};
    }}
    QComboBox::drop-down {{
        border: none;
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 25px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {COLOR_PANEL};
        border: 1px solid rgba(255, 255, 255, 0.1);
        selection-background-color: {COLOR_ACCENT};
        selection-color: #101215;
    }}

    /* Table Widget styling */
    QTableWidget {{
        background-color: transparent;
        border: none;
        gridline-color: rgba(255, 255, 255, 0.05);
    }}
    QHeaderView::section {{
        background-color: rgba(255, 255, 255, 0.05);
        color: {COLOR_TEXT_SECONDARY};
        padding: 4px;
        border: none;
        font-weight: bold;
    }}
    QTableWidget::item {{
        padding: 4px;
    }}
    QTableWidget::item:selected {{
        background-color: rgba(0, 200, 255, 0.15);
        color: {COLOR_TEXT_PRIMARY};
    }}
    """
