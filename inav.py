from PyQt6.QtCore import QObject, pyqtSignal

class INAVModule(QObject):
    nav_status_updated = pyqtSignal(dict)

    def __init__(self, msp_handler, mavlink_handler, parent=None):
        super().__init__(parent)
        self.msp = msp_handler
        self.mav = mavlink_handler

    def get_nav_status(self):
        self.msp.send_command(152)   # MSP_NAV_STATUS

    def set_return_to_home(self):
        self.msp.send_command(246)   # MSP_SET_WP with RTH