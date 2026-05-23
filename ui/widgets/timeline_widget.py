from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app.timeline_store import TimelineStore
from ui.widgets.app_icon import app_icon
from ui.widgets.time_canvas import MainTimeline
from utils.font_manager import get_google_sans

class IconLabel(QWidget):
    def __init__(
        self,
        text: str,
        icon_name: str,
        fallback: str,
        color: str = "#374151",
        icon_size: int = 14,
    ):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        icon = QLabel()
        icon.setPixmap(
            app_icon(icon_name, fallback=fallback, color=color, size=icon_size)
            .pixmap(QSize(icon_size, icon_size))
        )

        label = QLabel(text)
        label.setFont(get_google_sans(size=9, weight="Medium"))
        label.setObjectName("controlLabel")

        layout.addWidget(icon)
        layout.addWidget(label)
        
        

class TimelineWidget(QWidget):
    seek_requested = Signal(int)
    clip_clicked = Signal(object, int)
    drag_adjusted = Signal(str, int)
    mute_toggled = Signal(str, bool)
    voice_library_requested = Signal()
    
    def __init__(self):
        super().__init__()
        
        self.setObjectName("TimelineWidget")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        title = QLabel("Timeline Editor — Fine Timing")
        title.setObjectName("sectionTitle")
        title.setFont(get_google_sans(size=10, weight="Bold"))

        controls_frame = QFrame()
        controls_frame.setObjectName("timelineControls")

        controls = QHBoxLayout(controls_frame)
        controls.setContentsMargins(10, 8, 10, 8)
        controls.setSpacing(10)
        
        # ── Zoom ────────────────────────────────────────────────────────
        zoom_label = IconLabel(
            text="Zoom",
            icon_name="zoom-in",
            fallback="fa6s.magnifying-glass-plus",
            color="#374151",
        )

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setObjectName("zoomSlider")
        self.zoom_slider.setFixedWidth(100)
        self.zoom_slider.setRange(1, 100)
        self.zoom_slider.setValue(50)
        self.zoom_slider.setToolTip("Zoom level (1-100)")
        
        self.zoom_value_label = QLabel("50%")
        self.zoom_value_label.setObjectName("zoomValueLabel")
        self.zoom_value_label.setFont(get_google_sans(size=9, weight="Medium"))
        self.zoom_value_label.setFixedWidth(30)
        
        self.zoom_slider.valueChanged.connect(self._on_zoom_changed)
        
        # ── Assemble controls ─────────────────────────────────────────────
        controls.addWidget(zoom_label)
        controls.addWidget(self.zoom_slider)
        controls.addWidget(self.zoom_value_label)
        
        controls.addWidget(self._divider())  # Spacer
        
        controls.addStretch()  # Pushes remaining controls to the right
        
        # ── Timeline widget ───────────────────────────────────────────────
        self.timeline = MainTimeline()
        self.timeline.setMinimumHeight(220)
        
        # Forwarn timeline signals upwards
        self.timeline.seek_requested.connect(self.seek_requested)
        self.timeline.clip_clicked.connect(self.clip_clicked)
        self.timeline.drag_adjusted.connect(self.drag_adjusted)
        self.timeline.mute_toggled.connect(self.mute_toggled)
        
        layout.addWidget(title)
        layout.addWidget(controls_frame)
        layout.addWidget(self.timeline, 1)
        
    # ---------------------------------------------------------------- zoom

    def _on_zoom_changed(self, value: int):
        ratio = round(value / 18.0, 1)
        self.zoom_value_label.setText(f"{ratio}x")
        self.timeline.set_zoom(float(value))

    # --------------------------------------------------------------- public

    def set_timeline_store(self, store: TimelineStore, duration_ms: int):
        self.timeline.set_store(store, duration_ms)

    def set_playhead(self, position_ms: int):
        self.timeline.set_playhead(position_ms)

    # ------------------------------------------------------------ helpers

    @staticmethod
    def _divider() -> QFrame:
        d = QFrame()
        d.setObjectName("verticalDivider")
        d.setFrameShape(QFrame.Shape.VLine)
        d.setFixedHeight(28)
        return d