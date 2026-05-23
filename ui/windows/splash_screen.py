from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QProgressBar,
)


class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Starting e-dubber")
        self.setFixedSize(420, 240)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.title_label = QLabel("e-dubber")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 28px;
                font-weight: bold;
            }
        """)

        self.message_label = QLabel("Starting...")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setStyleSheet("""
            QLabel {
                color: #d1d5db;
                font-size: 14px;
            }
        """)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #374151;
                border: none;
                border-radius: 4px;
            }

            QProgressBar::chunk {
                background-color: #22c55e;
                border-radius: 4px;
            }
        """)

        self.container = QWidget()
        self.container.setStyleSheet("""
            QWidget {
                background-color: #111827;
                border-radius: 18px;
            }
        """)

        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(32, 32, 32, 32)
        container_layout.setSpacing(18)

        container_layout.addStretch()
        container_layout.addWidget(self.title_label)
        container_layout.addWidget(self.message_label)
        container_layout.addWidget(self.progress_bar)
        container_layout.addStretch()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.container)

    @Slot(int, str)
    def update_progress(self, value: int, message: str):
        self.progress_bar.setValue(value)
        self.message_label.setText(message)