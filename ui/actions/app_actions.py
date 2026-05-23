from ui.actions.audio_actions import AudioActions
from ui.actions.playback_actions import PlaybackActions
from ui.actions.timeline_actions import TimelineActions
from ui.actions.video_actions import VideoActions


class AppActions:
    def __init__(self, window, state):
        self.window = window
        self.state = state

        self.video_preview = None
        self.timeline_widget = None
        self.timeline_store = None
        self.current_timeline_cache = None
        self._stem_players = {}
        self._dubbed_voice_player = None
        self.running_threads = []
        self._workers = []
        self.status_bar = None

        self.video_actions = VideoActions(self, window, state)
        self.timeline_actions = TimelineActions(self)
        self.playback_actions = PlaybackActions(self)
        self.audio_actions = AudioActions(self, state)

        self.import_video = self.video_actions.import_video
        self.load_video = self.video_actions.load_video
        self.set_video = self.video_actions.set_video
        self.transcribe = self.video_actions.transcribe
        self.export = self.video_actions.export
        self.on_video_changed = self.video_actions.on_video_changed
        self._on_video_duration_changed = self.video_actions.on_video_duration_changed

        self._load_timeline_for_video = self.timeline_actions.load_timeline_for_video
        self._on_timeline_seek = self.timeline_actions.on_timeline_seek
        self._on_clip_clicked = self.timeline_actions.on_clip_clicked
        self._on_clip_drag_adjusted = self.timeline_actions.on_clip_drag_adjusted

        self._sync_stem_playback = self.playback_actions.sync_stem_playback
        self._sync_dubbed_voice_position = self.playback_actions.sync_dubbed_voice_position
        self._seek_all = self.playback_actions.seek_all
        self._on_track_mute_toggled = self.playback_actions.on_track_mute_toggled
        self._setup_stem_players = self.playback_actions.setup_stem_players

        self.extract_audio = self.audio_actions.extract_audio
        self.generate_voice = self.audio_actions.generate_voice
        self.mix_audio = self.audio_actions.mix_audio
        self.export_video = self.audio_actions.export_video
        self.on_extraction_progress = self.audio_actions.on_extraction_progress
        self.on_extraction_finished = self.audio_actions.on_extraction_finished
        self.on_extraction_failed = self.audio_actions.on_extraction_failed

    def _on_worker_thread_finished(self, thread):
        if thread in self.running_threads:
            self.running_threads.remove(thread)

        if getattr(self, '_workers', None):
            self._workers = [w for w in self._workers if getattr(w, 'thread', None) is not thread]

        try:
            thread.deleteLater()
        except Exception:
            pass
