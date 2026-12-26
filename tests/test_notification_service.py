from unittest.mock import Mock

import pytest
from PySide6.QtWidgets import QSystemTrayIcon

from pomodoro_timer.core.timer import TimerMode
from pomodoro_timer.services.notification_service import NotificationService
from pomodoro_timer.ui.translations import translate


@pytest.mark.parametrize("language", ["en", "ru"])
@pytest.mark.parametrize("mode,key", [
    (TimerMode.FOCUS, "focus_completed"),
    (TimerMode.SHORT_BREAK, "break_completed"),
    (TimerMode.LONG_BREAK, "break_completed"),
])
def test_completion_message(language, mode, key):
    tray = Mock()
    tray.supportsMessages.return_value = True
    NotificationService(tray).phase_completed(mode, language, True)
    tray.showMessage.assert_called_once_with(
        translate(language, "notification_title"),
        translate(language, key),
        QSystemTrayIcon.MessageIcon.Information,
        5000,
    )


@pytest.mark.parametrize("enabled,supported", [(False, True), (True, False), (False, False)])
def test_suppressed_message(enabled, supported):
    tray = Mock()
    tray.supportsMessages.return_value = supported
    NotificationService(tray).phase_completed(TimerMode.FOCUS, "en", enabled)
    tray.showMessage.assert_not_called()
