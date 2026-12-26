from pomodoro_timer.core.timer import PomodoroTimer, TimerMode
from pomodoro_timer.services.timer_controller import TimerController


def test_toggle_and_reset(qapp):
    timer = PomodoroTimer()
    controller = TimerController(timer)
    try:
        controller.toggle()
        assert timer.is_running
        controller.toggle()
        assert not timer.is_running
        controller.toggle()
        controller.reset()
        assert not timer.is_running
        assert timer.remaining_seconds == timer.duration_for()
    finally:
        timer.pause()


def test_mode_and_settings(qapp):
    timer = PomodoroTimer()
    controller = TimerController(timer)
    try:
        controller.toggle()
        controller.set_mode(TimerMode.SHORT_BREAK)
        assert not timer.is_running
        assert timer.mode == TimerMode.SHORT_BREAK
        controller.apply_settings(
            focus_minutes=30, short_break_minutes=7,
            long_break_minutes=20, sessions_before_long_break=3,
        )
        assert timer.remaining_seconds == 420
        assert timer.duration_for(TimerMode.FOCUS) == 1800
        assert timer.sessions_before_long_break == 3
    finally:
        timer.pause()
