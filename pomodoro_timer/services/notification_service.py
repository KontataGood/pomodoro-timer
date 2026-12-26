"""System tray notifications for completed timer phases."""
from PySide6.QtWidgets import QSystemTrayIcon

from pomodoro_timer.core.timer import TimerMode
from pomodoro_timer.ui.translations import translate


class NotificationService:
    def __init__(self, tray_icon: QSystemTrayIcon) -> None:
        self._tray_icon = tray_icon

    def phase_completed(self, mode: TimerMode, language: str, enabled: bool) -> None:
        if not enabled or not self._tray_icon.supportsMessages():
            return
        key = "focus_completed" if mode == TimerMode.FOCUS else "break_completed"
        self._tray_icon.showMessage(
            translate(language, "notification_title"),
            translate(language, key),
            QSystemTrayIcon.MessageIcon.Information,
            5000,
        )
