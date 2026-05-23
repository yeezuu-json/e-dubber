from PySide6.QtCore import Slot

from app.timeline_store import TimelineStore
from models.timeline_item import TimelineItem
from models.timeline_track import TimelineTrack
from utils.logger import get_logger

logger = get_logger(__name__)


class TimelineActions:
    def __init__(self, app_actions):
        self.app_actions = app_actions

    @Slot(int)
    def load_timeline_for_video(self, duration_ms: int) -> None:
        store = TimelineStore(fps=30.0)

        video_track = TimelineTrack(
            name="Video",
            kind="video",
            order=0,
            muted=False,
            visible=True,
        )
        audio_track = TimelineTrack(
            name="Raw Audio",
            kind="audio",
            order=1,
            muted=False,
            visible=True,
        )
        store.tracks = [video_track, audio_track]

        frame_count = max(1, int(duration_ms / 1000.0 * store.fps))
        source_path = ""
        if self.app_actions.video_preview and getattr(self.app_actions.video_preview, "video_path", None) is not None:
            source_path = str(self.app_actions.video_preview.video_path)

        video_item = TimelineItem(
            track_id=video_track.id,
            type="video",
            from_frame=0,
            duration_in_frames=frame_count,
            source_path=source_path,
            label="Video",
        )
        audio_item = TimelineItem(
            track_id=audio_track.id,
            type="raw_audio",
            from_frame=0,
            duration_in_frames=frame_count,
            source_path=source_path,
            label="Raw Audio",
        )
        store.items = [video_item, audio_item]
        store._rebuild_indexes()

        self.app_actions.timeline_store = store
        self.app_actions.current_timeline_cache = store
        self.app_actions.timeline_widget.set_timeline_store(store, duration_ms)

    def add_separated_audio_tracks(self, result, duration_ms: int) -> None:
        if self.app_actions.timeline_store is None:
            return

        store = self.app_actions.timeline_store

        raw_track = next((track for track in store.tracks if track.name == "Raw Audio"), None)
        if raw_track is not None:
            raw_track.muted = True

        next_order = max((track.order for track in store.tracks), default=-1) + 1

        background_track = TimelineTrack(
            name="Background",
            kind="audio",
            order=next_order,
            muted=False,
            visible=True,
        )
        vocal_track = TimelineTrack(
            name="Vocals",
            kind="audio",
            order=next_order + 1,
            muted=False,
            visible=True,
        )

        frame_count = max(1, int(duration_ms / 1000.0 * store.fps))

        background_item = TimelineItem(
            track_id=background_track.id,
            type="background",
            from_frame=0,
            duration_in_frames=frame_count,
            source_path=str(result.background),
            label="Background",
        )
        vocal_item = TimelineItem(
            track_id=vocal_track.id,
            type="vocal",
            from_frame=0,
            duration_in_frames=frame_count,
            source_path=str(result.vocals),
            label="Vocals",
        )

        store.add_track(background_track)
        store.add_track(vocal_track)
        store.add_item(background_item)
        store.add_item(vocal_item)

        self.app_actions.timeline_widget.set_timeline_store(store, duration_ms)

    @Slot(int)
    def on_timeline_seek(self, frame: int) -> None:
        fps = self.app_actions.timeline_store.fps if self.app_actions.timeline_store else 30.0
        ms = int(frame / max(fps, 1.0) * 1000)
        self.app_actions.playback_actions.seek_all(ms)

    @Slot(object, int)
    def on_clip_clicked(self, item, frame: int) -> None:
        fps = self.app_actions.timeline_store.fps if self.app_actions.timeline_store else 30.0
        ms = int(frame / max(fps, 1.0) * 1000)
        self.app_actions.playback_actions.seek_all(ms)
        logger.info("Clip clicked: %s → seek to %dms (frame %d)", item.label, ms, frame)

    @Slot(str, int)
    def on_clip_drag_adjusted(self, item_id: str, delta_frames: int) -> None:
        logger.info("Clip drag: item=%s delta=%d frames", item_id, delta_frames)
