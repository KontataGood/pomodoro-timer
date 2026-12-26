from unittest.mock import Mock

from PySide6.QtCore import QSettings
from pomodoro_timer.services.settings_service import SettingsService
from pomodoro_timer.ui.settings_page import SettingsPage


def test_settings_page(qapp, tmp_path):
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings = SettingsService(storage)
    settings.set("focus_minutes", 40)
    page = SettingsPage(settings, "en", "dark")
    assert page.selected_values()["timer_settings"]["focus_minutes"] == 40
    page.settings_focus_spin.setValue(50)
    assert page.selected_values()["timer_settings"]["focus_minutes"] == 50
    page.settings_cancel_button.click()
    assert page.selected_values()["timer_settings"]["focus_minutes"] == 40
    save = Mock()
    preview = Mock()
    page.save_requested.connect(save)
    page.preview_requested.connect(preview)
    page.settings_save_button.click()
    save.assert_called_once_with()
    page.settings_sound_combo.setCurrentIndex(1)
    page.settings_sound_preview_button.click()
    preview.assert_called_once_with("soft")
    page.language = "ru"
    page.retranslate()
    assert page.settings_focus_spin.suffix() == " мин"
    page.close()
