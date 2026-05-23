from pathlib import Path

from PySide6.QtCore import Slot
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QFileDialog, QMessageBox

from app.state import AppState
from utils.logger import get_logger

logger = get_logger(__name__)


class VideoActions:
    def __init__(self, app_actions, window, state: AppState):
        self.app_actions = app_actions
        self.window = window
        self.state = state

        self.import_video_action = self._create_action(
            text="Import Video",
            shortcut="Ctrl+O",
            callback=self.import_video,
        )

        self.transcribe_action = self._create_action(
            text="Transcribe",
            shortcut="Ctrl+T",
            callback=self.transcribe,
        )

        self.export_action = self._create_action(
            text="Export",
            shortcut="Ctrl+E",
            callback=self.export,
        )

    def _create_action(self, text: str, shortcut: str | None, callback):
        action = QAction(text, self.window)
        action.setText(text)

        if shortcut:
            action.setShortcut(shortcut)

        action.triggered.connect(callback)
        return action

    def load_video(self):
        self.import_video()

    def set_video(self, video_path: Path):
        self.state.set_video(video_path)

    def import_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self.window,
            "Import Video",
            "",
            "Video Files (*.mp4 *.mov *.mkv *.avi)",
        )

        if not file_path:
            logger.warning("No video file selected")
            return

        video_path = Path(file_path)
        logger.info("Selected video file: %s", video_path)
        self.set_video(video_path)

    @Slot(object)
    def on_video_changed(self, project):
        if self.app_actions.video_preview is None or self.app_actions.timeline_widget is None:
            return

        if self.app_actions.video_preview.duration > 0:
            self.app_actions.timeline_actions.load_timeline_for_video(
                self.app_actions.video_preview.duration
            )

    @Slot(int)
    def on_video_duration_changed(self, duration: int):
        if self.app_actions.video_preview is None or self.app_actions.timeline_widget is None:
            return

        if duration <= 0:
            return

        self.app_actions.timeline_actions.load_timeline_for_video(duration)

    def transcribe(self):
        QMessageBox.information(self.window, "Transcribe", "Start transcription")

    def export(self):
        QMessageBox.information(self.window, "Export", "Start export")
