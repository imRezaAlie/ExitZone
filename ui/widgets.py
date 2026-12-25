from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel

class InfoCard(QFrame):
    def __init__(self, title, value="—"):
        super().__init__()
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        self.caption = QLabel(title)
        self.caption.setObjectName("muted")
        self.value = QLabel(value)
        self.value.setWordWrap(True)
        self.value.setStyleSheet("font-size:15pt;font-weight:600;")
        layout.addWidget(self.caption)
        layout.addWidget(self.value)
    def set_value(self, value):
        self.value.setText(str(value))
