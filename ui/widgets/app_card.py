from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel


class AppCard(QFrame):
    def __init__(self, title: str, description: str = ""):
        super().__init__()

        self.setObjectName("AppCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")

        description_label = QLabel(description)
        description_label.setObjectName("CardDescription")
        description_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(description_label)
        layout.addStretch()