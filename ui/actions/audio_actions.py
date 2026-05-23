from pathlib import Path

from PySide6.QtCore import Qt, QThread, Slot
from PySide6.QtWidgets import QMessageBox

from utils.logger import get_logger
from workers.audio_extraction_worker import AudioExtractionWorker

logger = get_logger(__name__)


class AudioActions:
    def __init__(self, app_actions, state):
        self.app_actions = app_actions
        self.state = state

    def extract_audio(self) -> None:
        video_path = self.state.get_video_path()

        if video_path is None:
            QMessageBox.warning(self.app_actions.window, "No Video", "Please load a video first.")
            return

        if self.app_actions.timeline_store is None:
            QMessageBox.warning(
                self.app_actions.window,
                "No Timeline",
                "Load a video first so the timeline is initialised.",
            )
            return

        logger.info("Starting Demucs audio extraction for: %s", video_path)
        if getattr(self.app_actions, "status_bar", None) is not None:
            self.app_actions.status_bar.set_progress(0, "Starting audio extraction…")

        thread = QThread()
        worker = AudioExtractionWorker(video_path=video_path)

        worker.moveToThread(thread)
        thread.worker = worker
        self.app_actions.running_threads.append(thread)
        self.app_actions._workers.append(worker)

        thread.started.connect(worker.run)

        worker.progress_changed.connect(self.on_extraction_progress, Qt.QueuedConnection)
        worker.finished.connect(self.on_extraction_finished, Qt.QueuedConnection)
        worker.failed.connect(self.on_extraction_failed, Qt.QueuedConnection)

        worker.finished.connect(thread.quit)
        worker.failed.connect(thread.quit)

        thread.finished.connect(lambda t=thread: self.app_actions._on_worker_thread_finished(t))

        thread.start()

    def generate_voice(self) -> None:
        QMessageBox.information(self.app_actions.window, "Generate Voice", "Generate voice is not implemented yet.")

    def mix_audio(self) -> None:
        QMessageBox.information(self.app_actions.window, "Mix Audio", "Mix audio is not implemented yet.")

    def export_video(self) -> None:
        QMessageBox.information(self.app_actions.window, "Export Video", "Export video is not implemented yet.")

    @Slot(int, str)
    def on_extraction_progress(self, value: int, message: str) -> None:
        if getattr(self.app_actions, "status_bar", None) is not None:
            self.app_actions.status_bar.set_progress(value, message)

    @Slot(object)
    def on_extraction_finished(self, result) -> None:
        if getattr(self.app_actions, "status_bar", None) is not None:
            self.app_actions.status_bar.set_progress(100, "Audio extraction complete")

        if result is not None:
            self._add_extracted_tracks_to_timeline(result)
            self.app_actions.playback_actions.setup_stem_players(result)

    def _add_extracted_tracks_to_timeline(self, result) -> None:
        if self.app_actions.timeline_store is None:
            return

        duration_ms = 0
        if getattr(self.app_actions.video_preview, "player", None) is not None:
            duration_ms = self.app_actions.video_preview.player.duration()

        if duration_ms <= 0 and self.app_actions.timeline_store is not None:
            frame_count = max((item.end_frame for item in self.app_actions.timeline_store.items), default=1)
            duration_ms = int(frame_count / max(self.app_actions.timeline_store.fps, 1.0) * 1000)

        self.app_actions.timeline_actions.add_separated_audio_tracks(result, duration_ms)

    @Slot(object)
    def on_extraction_failed(self, error) -> None:
        if getattr(self.app_actions, "status_bar", None) is not None:
            self.app_actions.status_bar.set_progress(0, "Audio extraction failed")

        QMessageBox.critical(
            self.app_actions.window,
            "Extraction Failed",
            f"Audio extraction failed:\n\n{error}",
        )
