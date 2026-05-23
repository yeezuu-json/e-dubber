from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QWidget,
    QVBoxLayout,
)

from app.state import AppState
from models.subtitle_segment import SubtitleSegment


class TranscriptTableWidget(QWidget):
    def __init__(self, state: AppState):
        super().__init__()

        self.state = state
        self.updating_table = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.table = QTableWidget(0, 6)
        self.table.setObjectName("TranscriptTable")
        self.table.setHorizontalHeaderLabels([
            "#",
            "Start",
            "End",
            "Text",
            "Gender",
            "Audio",
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.SelectedClicked)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(260)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

        self.table.itemChanged.connect(self.on_item_changed)

        self.state.transcript_changed.connect(self.update_segments)
        self.state.translation_changed.connect(self.update_segments)

        self.update_segments(self.state.get_transcript())

    def update_segments(self, segments: list[SubtitleSegment]):
        self.updating_table = True
        self.table.setRowCount(0)

        for segment in segments:
            row = self.table.rowCount()
            self.table.insertRow(row)

            index_item = QTableWidgetItem(str(segment.index))
            index_item.setFlags(index_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, index_item)

            start_item = QTableWidgetItem(segment.start_time)
            start_item.setFlags(start_item.flags() | Qt.ItemIsEditable)
            self.table.setItem(row, 1, start_item)

            end_item = QTableWidgetItem(segment.end_time)
            end_item.setFlags(end_item.flags() | Qt.ItemIsEditable)
            self.table.setItem(row, 2, end_item)

            text_item = QTableWidgetItem(segment.display_text)
            text_item.setFlags(text_item.flags() | Qt.ItemIsEditable)
            self.table.setItem(row, 3, text_item)

            gender_item = QTableWidgetItem(segment.gender)
            gender_item.setFlags(gender_item.flags() | Qt.ItemIsEditable)
            self.table.setItem(row, 4, gender_item)

            audio_text = segment.audio_path or segment.voice or ""
            audio_item = QTableWidgetItem(audio_text)
            audio_item.setFlags(audio_item.flags() | Qt.ItemIsEditable)
            self.table.setItem(row, 5, audio_item)

        self.updating_table = False

    def on_item_changed(self, item: QTableWidgetItem):
        if self.updating_table:
            return

        row = item.row()
        column = item.column()
        segments = self.state.get_transcript()

        if row < 0 or row >= len(segments):
            return

        segment = segments[row]
        text_value = item.text().strip()

        if column == 1:
            segment.start_time = text_value
        elif column == 2:
            segment.end_time = text_value
        elif column == 3:
            if self.state.has_khmer_translation:
                segment.khmer_text = text_value
            else:
                segment.original_text = text_value
        elif column == 4:
            segment.gender = text_value if text_value else "unknown"
        elif column == 5:
            if text_value.endswith(".wav") or text_value.endswith(".mp3") or text_value.endswith(".ogg"):
                segment.audio_path = text_value
            else:
                segment.voice = text_value

        self.state.update_segments_from_table(segments)
