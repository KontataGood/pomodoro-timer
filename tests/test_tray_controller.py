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
