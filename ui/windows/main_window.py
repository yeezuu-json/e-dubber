from PySide6.QtWidgets import QMainWindow

from ui.actions.app_actions import AppActions
from ui.layouts.editor_layout import EditorLayout
from app.state import AppState


class MainWindow(QMainWindow):
    def __init__(self, config):
        super().__init__()

        self.config = config
        self.state = AppState()

        self.setWindowTitle(self.config.app_name)
        self.resize(1200, 800)

        self.actions = AppActions(self, self.state)

        # Use actions, not action
        self.editor_layout = EditorLayout(actions=self.actions, state=self.state, config=self.config)

        self.setCentralWidget(self.editor_layout)