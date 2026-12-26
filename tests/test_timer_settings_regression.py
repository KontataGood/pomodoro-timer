from pomodoro_timer.core.timer import PomodoroTimer, TimerMode


def test_new_durations_apply_to_all_modes(qapp):
    timer = PomodoroTimer()
    timer.set_mode(TimerMode.SHORT_BREAK)
    timer.start()
    timer.apply_settings(focus_minutes=40, short_break_minutes=8,
                         long_break_minutes=20, sessions_before_long_break=3)
    assert not timer.is_running
    for mode, seconds in [(TimerMode.SHORT_BREAK, 480),
                          (TimerMode.FOCUS, 2400),
                          (TimerMode.LONG_BREAK, 1200)]:
        timer.set_mode(mode)
        assert timer.remaining_seconds == seconds
