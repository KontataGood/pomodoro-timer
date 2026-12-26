from unittest.mock import Mock

from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPixmap, QColor
from pomodoro_timer.core.timer import TimerMode
from pomodoro_timer.ui.tray_controller import TrayController


def test_tray_controller(qapp, tmp_path):
    window = QWidget()
    icon_path = tmp_path / "icon.png"
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor("black"))
    assert pixmap.save(str(icon_path))
    timer = Mock(remaining_seconds=1500, mode=TimerMode.FOCUS, is_running=False)
    commands = Mock()
    show, mini, toggle, quit_app = Mock(), Mock(), Mock(), Mock()
    tray = TrayController(window, timer, commands, icon_path, "en",
                          show, mini, toggle, quit_app)
    try:
        assert tray.tray_status_action.text() == "Focus · 25:00 · Paused"
        assert tray.tray_toggle_action.text() == "Resume"
        assert not tray.tray_icon.icon().isNull()
        tray.tray_toggle_action.trigger()
        toggle.assert_called_once()
        tray.tray_reset_action.trigger()
        commands.reset.assert_called_once()
        timer.is_running = True
        tray._update_tray_status()
        assert tray.tray_toggle_action.text() == "Pause"
        tray.language = "ru"
        tray._retranslate_tray_menu()
        assert tray.quit_action.text() == "Выход"
    finally:
        tray.tray_icon.hide()
        window.close()


def test_tray_icon_cache(qapp, tmp_path):
    window = QWidget()
    icon_path = tmp_path / "icon.png"
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor("black"))
    assert pixmap.save(str(icon_path))
    timer = Mock(remaining_seconds=1500, mode=TimerMode.FOCUS, is_running=False)
    tray = TrayController(window, timer, Mock(), icon_path, "en",
                          Mock(), Mock(), Mock(), Mock())
    try:
        initial_key = tray.tray_icon.icon().cacheKey()
        for seconds in range(1499, 1399, -1):
            timer.remaining_seconds = seconds
            tray._update_tray_status()
            assert tray.tray_icon.icon().cacheKey() == initial_key
        assert tray.tray_status_action.text() == "Focus · 23:20 · Paused"
        assert len(tray._icon_cache) == 1
        for mode in TimerMode:
            for running in (False, True):
                timer.mode = mode
                timer.is_running = running
                tray._update_tray_status()
                assert not tray.tray_icon.icon().isNull()
        assert len(tray._icon_cache) == 6
        assert len({icon.cacheKey() for icon in tray._icon_cache.values()}) == 6
        timer.mode = TimerMode.FOCUS
        timer.is_running = False
        tray._update_tray_status()
        assert tray.tray_icon.icon().cacheKey() == initial_key
    finally:
        tray.tray_icon.hide()
        window.close()
