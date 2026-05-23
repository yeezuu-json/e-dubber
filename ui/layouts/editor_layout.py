from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame,
)

from app.state import AppState
from configs.config import Config
from ui.widgets.timeline_widget import TimelineWidget
from ui.widgets.toolbar_widget import ToolbarWidget
from ui.widgets.video_preview_widget import VideoPreviewWidget


class EditorLayout(QWidget):
    def __init__(self, actions, state: AppState, config: Config):
        super().__init__()

        self.actions = actions
        self.config = config
        self.state = state

        self._build_ui()

        self.actions.video_preview = self.video_preview
        self.actions.timeline_widget = self.timeline_area
        self.connect_signals()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        left_panel = self._create_left_panel()
        content = self._create_right_content()

        root.addWidget(left_panel)
        root.addWidget(content, stretch=1)

    def _create_left_panel(self):
        lef_panel = QFrame()
        lef_panel.setObjectName("VideoPreview")
        lef_panel.setFixedWidth(330)

        layout = QVBoxLayout(lef_panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.video_preview = VideoPreviewWidget()
        layout.addWidget(self.video_preview, 1)

        return lef_panel

    def _create_right_content(self):
        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        title = QLabel("AI Dubbing Workspace")
        title.setObjectName("PageTitle")

        # Tools bar
        self.toolbar = ToolbarWidget(config=self.config, state=self.state)
        self.timeline_area = TimelineWidget()

        layout.addWidget(title)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.timeline_area, 2)

        return content
    
    def connect_signals(self):
        self.toolbar.load_video_requested.connect(self.actions.video_actions.import_video)
        self.toolbar.extract_audio_requested.connect(self.actions.audio_actions.extract_audio)

        self.state.video_changed.connect(self.video_preview.set_video)
        self.state.video_changed.connect(self.actions.video_actions.on_video_changed)
        self.video_preview.player.durationChanged.connect(
            self.actions.video_actions.on_video_duration_changed
        )

        # ── Timeline ↔ Video player bidirectional sync ──────────────────
        self.video_preview.player.positionChanged.connect(
            self.timeline_area.set_playhead
        )
        self.video_preview.player.positionChanged.connect(
            self.actions.playback_actions.sync_dubbed_voice_position
        )
        self.video_preview.player.playbackStateChanged.connect(
            self.actions.playback_actions.sync_stem_playback
        )
        self.timeline_area.seek_requested.connect(self.actions.timeline_actions.on_timeline_seek)
        self.timeline_area.clip_clicked.connect(self.actions.timeline_actions.on_clip_clicked)
        self.timeline_area.mute_toggled.connect(self.actions.playback_actions.on_track_mute_toggled)
        self.timeline_area.drag_adjusted.connect(self.actions.timeline_actions.on_clip_drag_adjusted)
        # self.timeline_area.voice_library_requested.connect(self._open_voice_library)