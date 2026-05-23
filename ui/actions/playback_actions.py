from PySide6.QtCore import Slot, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import QMessageBox

from utils.logger import get_logger

logger = get_logger(__name__)


class PlaybackActions:
    def __init__(self, app_actions):
        self.app_actions = app_actions

    @Slot(str, bool)
    def on_track_mute_toggled(self, track_id: str, muted: bool) -> None:
        logger.info("Track mute toggled: track=%s muted=%s", track_id, muted)

        if track_id == "track_khmer_voice" and self.app_actions._dubbed_voice_player is not None:
            self.app_actions._dubbed_voice_player.set_muted(muted)
            if not muted:
                is_playing = (
                    self.app_actions.video_preview.player.playbackState()
                    == QMediaPlayer.PlaybackState.PlayingState
                )
                if is_playing:
                    self.app_actions._dubbed_voice_player.play()
                    self.app_actions._dubbed_voice_player.on_position_changed(
                        self.app_actions.video_preview.player.position()
                    )
        elif track_id in self.app_actions._stem_players:
            player, output = self.app_actions._stem_players[track_id]
            output.setMuted(muted)
            is_playing = (
                self.app_actions.video_preview.player.playbackState()
                == QMediaPlayer.PlaybackState.PlayingState
            )
            if is_playing:
                if muted:
                    player.pause()
                else:
                    player.setPosition(self.app_actions.video_preview.player.position())
                    player.play()
        elif track_id in ("track_video", "track_raw_audio"):
            self.app_actions.video_preview.audio_output.setMuted(muted)

        if self.app_actions.current_timeline_cache:
            for track in self.app_actions.current_timeline_cache.tracks:
                if track.id == track_id:
                    track.muted = muted
                    break

    @Slot(object)
    def sync_stem_playback(self, state: QMediaPlayer.PlaybackState) -> None:
        pos = self.app_actions.video_preview.player.position()
        for player, output in self.app_actions._stem_players.values():
            if state == QMediaPlayer.PlaybackState.PlayingState:
                if not output.isMuted():
                    player.setPosition(pos)
                    player.play()
            elif state == QMediaPlayer.PlaybackState.PausedState:
                player.pause()
            else:
                player.stop()

        if self.app_actions._dubbed_voice_player is not None:
            if state == QMediaPlayer.PlaybackState.PlayingState:
                self.app_actions._dubbed_voice_player.play()
                self.app_actions._dubbed_voice_player.on_position_changed(pos)
            elif state == QMediaPlayer.PlaybackState.PausedState:
                self.app_actions._dubbed_voice_player.pause()
            else:
                self.app_actions._dubbed_voice_player.stop()

    @Slot(int)
    def sync_dubbed_voice_position(self, pos_ms: int) -> None:
        if self.app_actions._dubbed_voice_player is not None:
            self.app_actions._dubbed_voice_player.on_position_changed(pos_ms)

    def seek_all(self, ms: int) -> None:
        self.app_actions.video_preview.player.setPosition(ms)
        for player, _ in self.app_actions._stem_players.values():
            player.setPosition(ms)
        if self.app_actions._dubbed_voice_player is not None:
            self.app_actions._dubbed_voice_player.seek(ms)

    def setup_stem_players(self, result) -> None:
        stem_map = {
            "track_raw_audio": result.raw,
            "track_background": result.background,
            "track_vocal": result.vocals,
        }

        for track_id, path in stem_map.items():
            if track_id in self.app_actions._stem_players:
                old_player, _ = self.app_actions._stem_players.pop(track_id)
                old_player.stop()
                old_player.deleteLater()

            output = QAudioOutput(self.app_actions.window)
            player = QMediaPlayer(self.app_actions.window)
            player.setAudioOutput(output)
            player.setSource(QUrl.fromLocalFile(str(path)))

            muted = True
            if self.app_actions.current_timeline_cache:
                for track in self.app_actions.current_timeline_cache.tracks:
                    if track.id == track_id:
                        muted = track.muted
                        break
            output.setMuted(muted)

            self.app_actions._stem_players[track_id] = (player, output)

        self.app_actions.video_preview.audio_output.setMuted(True)
        logger.info("Stem players set up for %s", list(stem_map.keys()))
