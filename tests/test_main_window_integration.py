from PySide6.QtCore import QSettings

from pomodoro_timer.services.settings_service import SettingsService
from pomodoro_timer.ui import main_window


def test_main_window_integration(qapp, tmp_path, monkeypatch):
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings = SettingsService(storage)
    monkeypatch.setattr(main_window, "SettingsService", lambda: settings)
    monkeypatch.setattr(main_window.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(main_window, "set_autostart", lambda enabled: None)
    window = main_window.MainWindow()
    try:
        assert set(window.page_indices) == {"timer"}
        assert window.pages.count() == 1
        for page_id in ("history", "statistics", "settings", "timer"):
            window.navigation.switch_page(page_id)
            assert window.pages.currentIndex() == window.page_indices[page_id]
            assert settings.get("last_page") == page_id
        assert window.pages.count() == 4
        history_page = window.history_page
        window.navigation.switch_page("history")
        assert window.history_page is history_page
        assert window.pages.count() == 4
        window.navigation.switch_page("settings")
        window.settings_page.settings_focus_spin.setValue(35)
        window.settings_page.settings_retention_combo.setCurrentIndex(1)
        window.settings_page.settings_save_button.click()
        assert settings.get("focus_minutes") == 35
        assert settings.get("history_retention_days") == 30
        assert window.timer_settings["focus_minutes"] == 35
        window.timer_controller.toggle()
        assert window.timer.is_running
        window.timer_controller.toggle()
        assert not window.timer.is_running
    finally:
        if window.timer.is_running:
            window.timer_controller.toggle()
        window.tray_icon.hide()
        window.mini_timer.close()
        window.close()


def test_restored_page_and_mini_preferences(qapp, tmp_path, monkeypatch):
    storage = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings = SettingsService(storage)
    settings.set("last_page", "history")
    settings.set("snap_to_edges", False)
    monkeypatch.setattr(main_window, "SettingsService", lambda: settings)
    monkeypatch.setattr(main_window.Path, "home", lambda: tmp_path)
    window = main_window.MainWindow()
    try:
        assert set(window.page_indices) == {"timer", "history"}
        assert window.pages.currentWidget() is window.history_page
        assert window.mini_timer.snap_to_edges is False
        window.show()
        window.mini_timer.show()
        window.timer.start()
        window.close()
        assert window.timer.is_running
        assert not window.isVisible()
        window.timer.pause()
        window.close()
        assert not window.mini_timer.isVisible()
        assert not window.tray_icon.isVisible()
    finally:
        window.timer.pause()
        window.tray_icon.hide()
        window.mini_timer.close()
        window.close()
