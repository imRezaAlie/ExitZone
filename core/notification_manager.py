from PySide6.QtWidgets import QSystemTrayIcon

def notify(tray, title, message):
    if tray and QSystemTrayIcon.isSystemTrayAvailable():
        tray.showMessage(title, message, QSystemTrayIcon.Information, 5000)
