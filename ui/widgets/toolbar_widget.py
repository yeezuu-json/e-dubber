from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
)

from app.state import AppState
from configs.config import Config
from ui.widgets.app_button import AppButton
from ui.widgets.app_icon import app_icon
from ui.widgets.transcript_table_widget import TranscriptTableWidget
from utils.font_manager import get_google_sans

class ToolbarWidget(QWidget):
    load_video_requested = Signal()
    extract_audio_requested = Signal()

    def __init__(self, config: Config, state: AppState):
        super().__init__()
        self.config = config
        self.state = state
        
        self.setObjectName("Toolbar")
        
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)
        
        title = QLabel(f"{config.app_name} - AI Dubbing Studio")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("mainTitle")
        title.setFont(get_google_sans(size=16, weight="Bold"))
        
        button_row = QHBoxLayout()
        button_row.setSpacing(8)

        load_video_button = AppButton(
            text="Load Video",
            icon=app_icon("folder-open", "fa6s.folder-open", color="#ffffff"),
            variant="primary",
            button_size="sm",
            on_click=self.load_video_requested.emit,
        )

        extract_audio_button = AppButton(
            text="Extract Audio",
            icon=app_icon("microphone", "fa6s.microphone", color="#ffffff"),
            variant="warning",
            button_size="sm",
            on_click=self.extract_audio_requested.emit,
        )
        
        auto_transcribe_button = AppButton(
            text="Auto-Transcribe",
            icon=app_icon("wave-sine", "fa6s.waveform", color="#ffffff"),
            variant="teal",
            button_size="sm",
        )
        
        import_khmer_srt_button = AppButton(
            text="Import Khmer SRT",
            icon=app_icon("file-import", "fa6s.file-import", color="#ffffff"),
            variant="teal",
            button_size="sm",
        )
        
        translate_srt_button = AppButton(
            text="Translate SRT",
            icon=app_icon("language", "fa6s.language", color="#ffffff"),
            variant="purple",
            button_size="sm",
        )
        
        generate_khmer_voice_button = AppButton(
            text="Generate Voice",
            icon=app_icon("robot", "fa6s.robot", color="#ffffff"),
            variant="purple",    
            button_size="sm",
        )
        
        button_row.addWidget(load_video_button)
        button_row.addWidget(extract_audio_button)
        button_row.addWidget(auto_transcribe_button)
        button_row.addWidget(import_khmer_srt_button)
        button_row.addWidget(translate_srt_button)
        button_row.addWidget(generate_khmer_voice_button)
        root.addWidget(title)
        root.addLayout(button_row)

        self.transcript_table = TranscriptTableWidget(self.state)
        root.addWidget(self.transcript_table)
