import json
from pathlib import Path

from taskem_all import database

DEFAULT_PATH = database.DEFAULT_PATH.parent / "settings.json"

# Bucharest, used until the user picks another place
DEFAULTS = {
    "weather_enabled": True,
    "latitude": 44.4268,
    "longitude": 26.1025,
}


def get_default_path(path: Path | None) -> Path:
    return path or DEFAULT_PATH


def load(path: Path | None = None) -> dict:
    """Read settings.json and return the settings as a dict.

    If the file is missing or broken, the defaults are returned.
    Unknown keys in the file are ignored.
    """
    path = get_default_path(path)
    settings = dict(DEFAULTS)

    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return settings

    if isinstance(saved, dict):
        for key in DEFAULTS:
            if key in saved:
                settings[key] = saved[key]

    return settings


def save(settings: dict, path: Path | None = None) -> None:
    """Write the settings dict to settings.json, creating the folder if needed."""
    path = get_default_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2), encoding="utf-8")