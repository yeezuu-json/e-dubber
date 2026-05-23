import json
import subprocess
import tempfile

from pathlib import Path
from typing import Optional

from utils.logger import get_logger
from configs.paths import find_ffmpeg, find_ffprobe
from models.subtitle_segment import SubtitleSegment

_log = get_logger(__name__)

class AudioService:
    def extract_audio_for_transcription(self, video_path: Path) -> Optional[Path]:
        temp_dir = Path(tempfile.gettempdir()) / "e-dubber"
        temp_dir.mkdir(parents=True, exist_ok=True)

        output_path = temp_dir / f"{video_path.stem}_transcribe.wav"

        command = [
            find_ffmpeg(),
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "wav",
            str(output_path),
        ]

        self._run_ffmpeg(command)
        return output_path if output_path.exists() else None

    def extract_audio_segment(
        self,
        video_path: Path,
        output_path: Path,
        start_time: str,
        duration: str,
        channels: int = 1,
        sample_rate: int = 16000,
    ) -> Optional[Path]:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            find_ffmpeg(),
            "-y",
            "-i",
            str(video_path),
            "-ss",
            start_time,
            "-t",
            duration,
            "-vn",
            "-ac",
            str(channels),
            "-ar",
            str(sample_rate),
            "-f",
            "wav",
            str(output_path),
        ]

        self._run_ffmpeg(command)
        return output_path if output_path.exists() else None

    def export_to_mp3(
        self,
        video_path: Path,
        output_path: Path,
        bitrate: str = "320k",
        progress_callback=None,
    ) -> Path:
        if progress_callback:
            progress_callback(10, "Converting to MP3…")

        command = [
            find_ffmpeg(),
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-b:a",
            bitrate,
            "-f",
            "mp3",
            str(output_path),
        ]

        self._run_ffmpeg(command)

        if progress_callback:
            progress_callback(100, "MP3 export complete")

        return output_path

    def mix_dubbed_track(
        self,
        segments: list[SubtitleSegment],
        total_duration_ms: int,
        output_path: Path,
    ) -> Path:
        valid = [s for s in segments if s.audio_path and Path(s.audio_path).exists()]
        missing = [s for s in segments if s.audio_path and not Path(s.audio_path).exists()]

        if missing:
            _log.warning(
                "mix_dubbed_track: %d segment(s) have audio_path set but the file is missing (%s).",
                len(missing),
                missing[0].audio_path,
            )

        if not valid:
            raise ValueError(
                "No TTS audio files found on disk. Please re-run Generate Voice before exporting."
            )

        total_seconds = total_duration_ms / 1000.0
        output_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            find_ffmpeg(),
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r=44100:cl=mono:d={total_seconds}",
        ]

        for seg in valid:
            command += ["-i", str(seg.audio_path)]

        filter_parts: list[str] = []
        mix_inputs = ["[0]"]

        for index, seg in enumerate(valid, start=1):
            delay_ms = self._srt_time_to_ms(seg.start_time)
            filter_parts.append(
                f"[{index}]aresample=44100,adelay={delay_ms}:all=1[d{index}]"
            )
            mix_inputs.append(f"[d{index}]")

        n_inputs = len(mix_inputs)
        mix_filter = "".join(mix_inputs) + f"amix=inputs={n_inputs}:normalize=0:dropout_transition=0[out]"
        filter_complex = ";".join(filter_parts + [mix_filter])

        command += [
            "-filter_complex",
            filter_complex,
            "-map",
            "[out]",
            "-t",
            str(total_seconds),
            "-ar",
            "44100",
            "-ac",
            "2",
            str(output_path),
        ]

        self._run_ffmpeg(command)
        _log.info("mix_dubbed_track: mixed %d segments into %s", len(valid), output_path)
        return output_path

    def export_dubbed_video(
        self,
        video_path: Path,
        segments: list[SubtitleSegment],
        output_path: Path,
        background_path: Optional[Path] = None,
        background_volume: float = 0.8,
        dubbed_volume: float = 1.0,
        progress_callback=None,
    ) -> Path:
        if progress_callback:
            progress_callback(5, "Mixing dubbed voice segments…")

        _log.info(
            "export_dubbed_video: starting — %d segments, bg=%s",
            len(list(segments)),
            bool(background_path),
        )

        total_ms = int(self.get_duration_seconds(video_path) * 1000)

        temp_dir = Path(tempfile.gettempdir()) / "e-dubber"
        temp_dir.mkdir(parents=True, exist_ok=True)
        dubbed_wav = temp_dir / f"{video_path.stem}_dubbed_mix.wav"

        self.mix_dubbed_track(segments, total_ms, dubbed_wav)

        if progress_callback:
            progress_callback(50, "Encoding final video…")

        command = [find_ffmpeg(), "-y", "-i", str(video_path)]
        has_bg = background_path is not None and background_path.exists()

        if has_bg:
            command += ["-i", str(background_path)]

        command += ["-i", str(dubbed_wav)]
        dubbed_input_index = 2 if has_bg else 1

        if has_bg:
            filter_complex = (
                f"[1]volume={background_volume}[bg];"
                f"[{dubbed_input_index}]volume={dubbed_volume}[dub];"
                "[bg][dub]amix=inputs=2:normalize=0:dropout_transition=0[audio]"
            )
            command += [
                "-filter_complex",
                filter_complex,
                "-map",
                "0:v",
                "-map",
                "[audio]",
            ]
        else:
            command += [
                "-map",
                "0:v",
                "-map",
                f"{dubbed_input_index}:a",
            ]

        command += [
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            "-ac",
            "2",
            str(output_path),
        ]

        self._run_ffmpeg(command)

        if progress_callback:
            progress_callback(100, "Export complete!")

        _log.info("export_dubbed_video: done → %s", output_path)
        return output_path

    def get_duration_seconds(self, media_path: Path) -> float:
        command = [
            find_ffprobe(),
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(media_path),
        ]

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        data = json.loads(result.stdout)
        return float(data["format"]["duration"])

    @staticmethod
    def _srt_time_to_ms(time_str: str) -> int:
        try:
            h, m, rest = time_str.split(":")
            s, ms = rest.replace(".", ",").split(",")
            return int(h) * 3_600_000 + int(m) * 60_000 + int(s) * 1_000 + int(ms)
        except Exception:
            return 0

    def _run_ffmpeg(self, cmd: list[str], timeout: int = 600) -> None:
        full_cmd = [cmd[0], "-loglevel", "error"] + cmd[1:]
        _log.info("FFmpeg: %s", " ".join(str(c) for c in full_cmd))

        proc = subprocess.Popen(
            full_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        try:
            _, stderr_data = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            raise RuntimeError(
                f"FFmpeg timed out after {timeout}s. Command: {' '.join(str(c) for c in full_cmd)}"
            )

        stderr_text = stderr_data.decode("utf-8", errors="replace")
        if proc.returncode != 0:
            _log.error("FFmpeg failed (code %d): %s", proc.returncode, stderr_text[-3000:])
            raise RuntimeError(
                f"FFmpeg exited with code {proc.returncode}.\n\n{stderr_text[-3000:]}"
            )

        if stderr_text.strip():
            _log.debug("FFmpeg stderr: %s", stderr_text[-500:])
