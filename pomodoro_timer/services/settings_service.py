"""Centralized application settings with the existing QSettings storage."""
from PySide6.QtCore import QSettings


DEFAULTS = {
    "completion_sound": "classic",
    "history_retention_days": 0,
    "sound_enabled": True,
    "notifications_enabled": True,
    "language": "en",
    "theme": "dark",
    "focus_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "sessions_before_long_break": 4,
    "sidebar_expanded": False,
    "last_page": "timer",
    "snap_to_edges": True,
    "autostart_enabled": False,
}

TIMER_KEYS = (
    "focus_minutes",
    "short_break_minutes",
    "long_break_minutes",
    "sessions_before_long_break",
)


class SettingsService:
    def __init__(self, storage: QSettings | None = None) -> None:
        self._storage = (
            storage if storage is not None
            else QSettings("KontataGood", "PomodoroTimer")
        )

    def get(self, key: str, fallback=None):
        default = DEFAULTS[key]
        return self._storage.value(
            key, default if fallback is None else fallback, type=type(default)
        )

    def set(self, key: str, value) -> None:
        self._storage.setValue(key, value)

    def timer_settings(self) -> dict[str, int]:
        return {key: self.get(key) for key in TIMER_KEYS}
