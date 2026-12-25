from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction

class Tray(QSystemTrayIcon):
    def __init__(self, icon, window, monitor):
        super().__init__(QIcon(str(icon)))
        self.window, self.monitor = window, monitor
        menu = QMenu()
        open_action = QAction("Open ExitZone", self); open_action.triggered.connect(self.window.showNormal)
        on_action = QAction("Enable Auto Timezone", self); on_action.triggered.connect(self.window.enable_auto)
        off_action = QAction("Disable Auto Timezone", self); off_action.triggered.connect(self.window.disable_auto)
        check_action = QAction("Check IP Now", self); check_action.triggered.connect(self.monitor.check)
        default_action = QAction("Apply Default Time Zone", self)
        default_action.triggered.connect(self.monitor.apply_default_timezone)
        quit_action = QAction("Exit Application", self); quit_action.triggered.connect(self.window.quit_app)
        for action in (open_action, on_action, off_action, check_action, default_action, quit_action):
            menu.addAction(action)
        self.setContextMenu(menu)
        self.activated.connect(lambda reason: self.window.showNormal() if reason == QSystemTrayIcon.Trigger else None)
