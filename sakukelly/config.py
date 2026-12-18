"""Configuración y constantes compartidas de Sakukelly Music (reproductor 100% local).

Módulo sin dependencias de Qt más allá de Path, para que cualquier otro
módulo (database, dsp, metadata, lyrics, services, ui) lo pueda importar
sin arrastrar toda la aplicación.
"""
from pathlib import Path
import sys, shutil

IS_WINDOWS = (sys.platform == "win32")

if IS_WINDOWS:
    _legacy_home = Path.home() / "AppData" / "Local" / "sakukelly"
    _new_home = Path.home() / "AppData" / "Local" / "rechord"
    HOME = _legacy_home if _legacy_home.exists() else (_new_home if _new_home.exists() else _legacy_home)
    APP_ICON = str(Path(__file__).parent / "assets" / "sakukelly.svg")
else:
    _legacy_home = Path.home() / ".local/share/sakukelly"
    _new_home = Path.home() / ".local/share/rechord"
    HOME = _legacy_home if _legacy_home.exists() else (_new_home if _new_home.exists() else _legacy_home)
    _sys_icon = Path("/usr/share/icons/hicolor/scalable/apps/sakukelly.svg")
    APP_ICON = str(_sys_icon) if _sys_icon.exists() else str(Path(__file__).parent / "assets" / "sakukelly.svg")

HOME.mkdir(parents=True, exist_ok=True)


def get_ffmpeg_bin():
    if IS_WINDOWS:
        _bin_dir = Path(__file__).parent.parent / "bin"
        _ff_exe = _bin_dir / "ffmpeg.exe"
        return str(_ff_exe) if _ff_exe.exists() else (shutil.which("ffmpeg") or "ffmpeg")
    user_ff = HOME / "bin" / "ffmpeg"
    if user_ff.exists():
        return str(user_ff)
    pkg_ff = Path(__file__).parent / "bin" / "ffmpeg"
    if pkg_ff.exists():
        return str(pkg_ff)
    sys_ff = Path("/usr/lib/sakukelly/bin/ffmpeg")
    if sys_ff.exists():
        return str(sys_ff)
    return shutil.which("ffmpeg") or "/usr/bin/ffmpeg"


FFMPEG = get_ffmpeg_bin()
EXT = {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac", ".opus", ".wma", ".ape", ".mka", ".aiff", ".aif", ".alac"}
SETTINGS_FILE = HOME / "settings.json"
APP_ID = "sakukelly"
APP_NAME = "Sakukelly Music"
APP_VERSION = "7.1.2"
SINGLE_INSTANCE_KEY = "sakukelly-single-instance-v1"

COVER_CACHE = HOME / "covers"
COVER_CACHE.mkdir(parents=True, exist_ok=True)
AMBIENT_CACHE = HOME / "ambient_bg.png"
LYRICS_CACHE = HOME / "lyrics"
LYRICS_CACHE.mkdir(parents=True, exist_ok=True)
GAPLESS_MS = 120
REPLAYGAIN_TARGET_LUFS = -14.0
MPRIS_ART_CACHE = HOME / "mpris_art.png"
MPRIS_BUS_NAME = "org.mpris.MediaPlayer2.sakukelly"
MPRIS_OBJECT_PATH = "/org/mpris/MediaPlayer2"
MPRIS_ROOT_IFACE = "org.mpris.MediaPlayer2"
MPRIS_PLAYER_IFACE = "org.mpris.MediaPlayer2.Player"


THEMES = {
    # Clásicos ReChord / Elegantes
    "rechord":   {"label": "Obsidiana",         "deep": "#000000", "mid": "#0D0D0F", "surface": "#141416", "border": "#2C2C2E", "accent": "#FFFFFF", "accent2": "#D1D1D6", "text": "#FFFFFF", "dim": "#9A9AA2", "red": "#FA2D48"},
    "gold":      {"label": "Negro & Dorado",    "deep": "#050505", "mid": "#110E08", "surface": "#19150C", "border": "#3F3216", "accent": "#D4AF37", "accent2": "#F5D76E", "text": "#FFF8E1", "dim": "#B8A679", "red": "#FA2D48"},
    "amoled":    {"label": "AMOLED Puro",       "deep": "#000000", "mid": "#050506", "surface": "#0C0C0E", "border": "#242426", "accent": "#FFFFFF", "accent2": "#AEAEB2", "text": "#FFFFFF", "dim": "#9A9AA2", "red": "#FA2D48"},
    "vinyl":     {"label": "Vinyl Esmeralda",   "deep": "#06110E", "mid": "#0D201B", "surface": "#132B24", "border": "#24473D", "accent": "#4BE3AC", "accent2": "#A8F5D8", "text": "#F2FBF7", "dim": "#9AC0B1", "red": "#FA2D48"},
    # Dopamínicos
    "cyberpunk": {"label": "Cyberpunk Neón",    "deep": "#090014", "mid": "#16032B", "surface": "#21073E", "border": "#4D1773", "accent": "#FF2A85", "accent2": "#00F0FF", "text": "#FFFFFF", "dim": "#C9B0E3", "red": "#FF2A85"},
    "aurora":    {"label": "Aurora Dopamina",   "deep": "#041216", "mid": "#08222A", "surface": "#0D303A", "border": "#1B5260", "accent": "#00F5A0", "accent2": "#00D9F5", "text": "#F4FFFC", "dim": "#98D1C7", "red": "#FF4D6D"},
    "solar":     {"label": "Solar Pop",         "deep": "#160802", "mid": "#291005", "surface": "#381608", "border": "#662C12", "accent": "#FF6B00", "accent2": "#FFD60A", "text": "#FFF8F0", "dim": "#D6AF92", "red": "#FF3B30"},
    "vapor":     {"label": "Vaporwave",         "deep": "#120622", "mid": "#210B3D", "surface": "#2D1152", "border": "#582491", "accent": "#FF71CE", "accent2": "#01CDFE", "text": "#FFF5FC", "dim": "#C8AEE6", "red": "#FF4D8D"},
    "ruby":      {"label": "Rubí Terciopelo",   "deep": "#140407", "mid": "#24080E", "surface": "#310B14", "border": "#61192A", "accent": "#FF2E54", "accent2": "#FF9EB1", "text": "#FFF5F7", "dim": "#CFA0AA", "red": "#FF2E54"},
    "noche":     {"label": "Noche Estrellada",  "deep": "#090B14", "mid": "#111524", "surface": "#171C2E", "border": "#2C3554", "accent": "#8E7AFF", "accent2": "#33E0FF", "text": "#FFFFFF", "dim": "#A9B0CF", "red": "#FA2D48"},
    "sunset":    {"label": "Atardecer",         "deep": "#1A0A14", "mid": "#2D1122", "surface": "#3B172D", "border": "#612A4C", "accent": "#FF6B6B", "accent2": "#FFB347", "text": "#FFF3F3", "dim": "#D6AFC9", "red": "#FF453A"},
    "mono":      {"label": "Monocromo",         "deep": "#0A0A0A", "mid": "#141416", "surface": "#1C1C1E", "border": "#303034", "accent": "#FFFFFF", "accent2": "#A1A1AA", "text": "#FFFFFF", "dim": "#9A9AA2", "red": "#FA2D48"},
}

VINYL_FINISHES = {
    "artwork": "Color de la carátula",
    "classic": "Vinilo negro clásico",
    "gold":    "Obsidiana dorada",
    "emerald": "Esmeralda",
    "smoke":   "Humo translúcido",
}
