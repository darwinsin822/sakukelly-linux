"""Safe output-volume mapping and one-time audio preference migration."""
import math


DEFAULT_OUTPUT_VOLUME = 1.0
LEGACY_DEFAULT_OUTPUT_VOLUME = 0.78
AUDIO_PREFERENCES_VERSION = 1


def output_volume(base_volume, track_gain=1.0):
    """Map user/track gain to Qt's supported [0, 1] output range."""
    try:
        base = float(base_volume)
        gain = float(track_gain)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if base < 0.0 or gain < 0.0:
        return 0.0
    value = base * gain
    if not math.isfinite(value):
        return 0.0
    return min(1.0, max(0.0, value))


def replaygain_multiplier(loudness_lufs, target_lufs=-14.0):
    """Return a bounded per-track gain; final output is still clamped by Qt."""
    try:
        loudness = float(loudness_lufs)
        target = float(target_lufs)
    except (TypeError, ValueError, OverflowError):
        return 1.0
    if not math.isfinite(loudness) or not math.isfinite(target) or not -70.0 < loudness < 0.0:
        return 1.0
    gain_db = max(-16.0, min(9.5, target - loudness))
    return 10.0 ** (gain_db / 20.0)


def migrate_audio_preferences(settings):
    """Move the old quiet default to unity and enable Spotify-style leveling once."""
    migrated = dict(settings) if isinstance(settings, dict) else {}
    try:
        version = int(migrated.get("audio_preferences_version", 0))
    except (TypeError, ValueError):
        version = 0
    if version >= AUDIO_PREFERENCES_VERSION:
        migrated.setdefault("replaygain", True)
        return migrated

    migrated["replaygain"] = True
    session = migrated.get("session")
    if isinstance(session, dict):
        session = dict(session)
        try:
            saved_volume = float(session.get("volume"))
        except (TypeError, ValueError):
            saved_volume = None
        if saved_volume is not None:
            if math.isclose(saved_volume, LEGACY_DEFAULT_OUTPUT_VOLUME, abs_tol=0.005):
                session["volume"] = DEFAULT_OUTPUT_VOLUME
            else:
                session["volume"] = output_volume(saved_volume)
        migrated["session"] = session
    migrated["audio_preferences_version"] = AUDIO_PREFERENCES_VERSION
    return migrated
