import shutil
import sys
from pathlib import Path

# Define paths
BASE_DIR = Path(__file__).resolve().parent.parent

__USER_HOME = Path.home()
CONFIG_DIR = __USER_HOME / ".config" / "e-dubber"

if getattr(sys, "frozen", False):
    # If the application is frozen (e.g., by PyInstaller), use the executable's directory
    ASSETS_DIR = Path(sys.executable).parent / "assets"
    
    # Bundled: store user config in ~/.freecut-ai/config/
    CONFIG_DIR = __USER_HOME / ".config" / "e-dubber"
    
    # Bundled default read-only config path (inside the executable's directory)
    _BUNDLED_CONFIG_DIR  = Path(sys._MEIPASS) / "config"
    BUNDLED_CONFIG_FILE  = _BUNDLED_CONFIG_DIR / "config.json"
    
else:
    # If not frozen, use the source directory for assets
    ASSETS_DIR = BASE_DIR / "assets"
    
    # During development, store user config in the project directory
    CONFIG_DIR = BASE_DIR / "configs"
    
    # Default read-only config path (inside the source directory)
    BUNDLED_CONFIG_FILE = BASE_DIR / "configs" / "config.json"
    
CONFIG_FILE = CONFIG_DIR / "config.json"
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
ICONS_DIR = ASSETS_DIR / "icons"
THEMES_DIR = ASSETS_DIR / "themes"
LOGS_DIR = BASE_DIR / "logs"
LOG_FILE = LOGS_DIR / "app.log"

# Built-in voice samples directory (read-only)
VOICE_LIBRARIES_DIR = ASSETS_DIR / "storages" / "voice_libraries"
BUILT_IN_VOICE_SAMPLES_DIR = VOICE_LIBRARIES_DIR / "samples"
USER_VOICE_LIBRARIES_DIR = VOICE_LIBRARIES_DIR / "users"

# ── FFmpeg / ffprobe resolution ───────────────────────────────────────────────
# When bundled with PyInstaller, ffmpeg/ffprobe live in a bin/ sub-directory
# next to the executable.  In dev they must be on PATH.
    
def _ffmpeg_bin_dir() -> Path:
    """Return the directory that contains the bundled ffmpeg/ffprobe binaries."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "bin"
    return BASE_DIR / "bin"


def find_ffmpeg() -> str:
    """Return the absolute path to ffmpeg, preferring the bundled copy."""
    ext = ".exe" if sys.platform == "win32" else ""
    bundled = _ffmpeg_bin_dir() / f"ffmpeg{ext}"
    if bundled.exists():
        return str(bundled)
    on_path = shutil.which("ffmpeg")
    if on_path:
        return on_path
    raise FileNotFoundError(
        "ffmpeg not found. Add ffmpeg to PATH or place it in the bin/ folder."
    )


def find_ffprobe() -> str:
    """Return the absolute path to ffprobe, preferring the bundled copy."""
    ext = ".exe" if sys.platform == "win32" else ""
    bundled = _ffmpeg_bin_dir() / f"ffprobe{ext}"
    if bundled.exists():
        return str(bundled)
    on_path = shutil.which("ffprobe")
    if on_path:
        return on_path
    raise FileNotFoundError(
        "ffprobe not found. Add ffprobe to PATH or place it in the bin/ folder."
    )
    
# ── Persistent per-user cache ─────────────────────────────────────────────────
# These directories survive app restarts so expensive AI steps can be reused.
CACHE_DIR = Path.home() / ".freecut-ai" / "cache"
PROJECTS_CACHE_DIR = CACHE_DIR / "projects"   # timeline JSON files
TTS_CACHE_DIR      = CACHE_DIR / "tts"        # edge-tts MP3 output
STEMS_CACHE_DIR    = CACHE_DIR / "stems"      # Demucs WAV stems
MODEL_CACHE_DIR    = CACHE_DIR / "models"     # Model files