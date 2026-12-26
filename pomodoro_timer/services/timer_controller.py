"""Shared timer commands for the main window, tray and mini timer."""
from pomodoro_timer.core.timer import PomodoroTimer, TimerMode


class TimerController:
    def __init__(self, timer: PomodoroTimer) -> None:
        self.timer = timer

    def toggle(self) -> None:
        if self.timer.is_running:
            self.timer.pause()
        else:
            self.timer.start()

    def reset(self) -> None:
        self.timer.reset()

    def set_mode(self, mode: TimerMode) -> None:
        self.timer.set_mode(mode)

    def apply_settings(self, **settings: int) -> None:
        self.timer.apply_settings(**settings)
