from PySide6.QtCore import QSettings

from pomodoro_timer.services.settings_service import SettingsService, DEFAULTS


def test_defaults(tmp_path):
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    service = SettingsService(storage)
    for key, default in DEFAULTS.items():
        assert service.get(key) == default
        assert type(service.get(key)) is type(default)
    assert service.get("language", "ru") == "ru"


def test_persistence(tmp_path):
    path = str(tmp_path / "settings.ini")
    storage = QSettings(path, QSettings.Format.IniFormat)
    service = SettingsService(storage)
    service.set("sound_enabled", False)
    service.set("focus_minutes", 40)
    service.set("language", "ru")
    storage.sync()
    restored = SettingsService(QSettings(path, QSettings.Format.IniFormat))
    assert restored.get("sound_enabled") is False
    assert restored.get("language", "en") == "ru"
    assert restored.timer_settings() == {
        "focus_minutes": 40,
        "short_break_minutes": 5,
        "long_break_minutes": 15,
        "sessions_before_long_break": 4,
    }
