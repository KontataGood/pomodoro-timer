from PySide6.QtCore import QAbstractAnimation
from pomodoro_timer.core.timer import PomodoroTimer, TimerMode
from pomodoro_timer.ui.circular_timer import CircularTimer
from pomodoro_timer.ui.mini_timer import MiniTimerDial

STOPPED = QAbstractAnimation.State.Stopped
RUNNING = QAbstractAnimation.State.Running


def test_circular_timer_hidden_and_duplicate_updates(qapp):
    dial = CircularTimer()
    try:
        dial.set_time(900, 1500, TimerMode.FOCUS)
        assert dial.progress == 0.6
        assert dial.progress_animation.state() == STOPPED
        dial.show()
        qapp.processEvents()
        dial.set_time(899, 1500, TimerMode.FOCUS)
        assert dial.progress_animation.state() == RUNNING
        dial.progress_animation.setCurrentTime(200)
        dial.set_time(899, 1500, TimerMode.FOCUS)
        assert dial.progress_animation.currentTime() == 200
        dial.hide()
        assert dial.progress_animation.state() == STOPPED
        assert dial.progress == 899 / 1500
        dial.set_time(200, 300, TimerMode.SHORT_BREAK)
        assert dial.color_animation.state() == STOPPED
        assert dial.progress == 200 / 300
    finally:
        dial.close()


def test_mini_dial_hidden_and_duplicate_updates(qapp):
    timer = PomodoroTimer()
    dial = MiniTimerDial(timer)
    try:
        dial.refresh(900)
        assert dial.progress == 0.4
        assert dial.progress_animation.state() == STOPPED
        dial.show()
        qapp.processEvents()
        dial.refresh(899)
        assert dial.progress_animation.state() == RUNNING
        dial.progress_animation.setCurrentTime(200)
        dial.refresh(899)
        assert dial.progress_animation.currentTime() == 200
        dial.hide()
        assert dial.progress_animation.state() == STOPPED
        assert dial.progress == 601 / 1500
        timer.set_mode(TimerMode.SHORT_BREAK)
        dial.refresh(200)
        assert dial.color_animation.state() == STOPPED
        assert dial.progress == 100 / 300
    finally:
        dial.close()


def test_circular_timer_render_cache(qapp):
    dial = CircularTimer()
    try:
        dial.resize(280, 280)
        dial.set_time(900, 1500, TimerMode.FOCUS)
        geometry = dial._render_geometry()
        layer = dial._static_background(*geometry)
        assert not layer.isNull()
        assert dial._static_background(*geometry) is layer
        pens = dial._progress_pens(geometry[1])
        assert len(pens) == 5
        assert dial._progress_pens(geometry[1]) is pens
        dial.progress = 0.59
        assert dial._static_background(*geometry) is layer
        dial.set_time(899, 1500, TimerMode.FOCUS)
        next_layer = dial._static_background(*geometry)
        assert next_layer is not layer
        dial.set_theme("light")
        assert dial._static_background(*geometry) is not next_layer
        assert dial._progress_pens(geometry[1]) is not pens
        dial.resize(320, 320)
        resized = dial._static_background(*dial._render_geometry())
        assert resized.width() / resized.devicePixelRatio() >= 320
    finally:
        dial.close()


def test_mini_dial_render_cache(qapp):
    timer = PomodoroTimer()
    dial = MiniTimerDial(timer)
    try:
        dial.resize(92, 92)
        dial.refresh(900)
        rect = dial._render_geometry()
        layer = dial._static_background(rect)
        assert not layer.isNull()
        assert dial._static_background(rect) is layer
        pen = dial._get_progress_pen()
        assert dial._get_progress_pen() is pen
        dial.progress = 0.41
        assert dial._static_background(rect) is layer
        dial.refresh(899)
        next_layer = dial._static_background(rect)
        assert next_layer is not layer
        dial.set_theme("light")
        assert dial._static_background(rect) is not next_layer
        assert dial._get_progress_pen() is not pen
        timer.set_mode(TimerMode.SHORT_BREAK)
        dial.refresh(200)
        assert dial.progress == 100 / 300
        assert dial.progress_animation.state() == STOPPED
        assert dial.color_animation.state() == STOPPED
    finally:
        dial.close()
