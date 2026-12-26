from datetime import datetime, timedelta
from unittest.mock import Mock

from PySide6.QtWidgets import QMessageBox
from pomodoro_timer.core.timer import TimerMode
from pomodoro_timer.ui.history_page import HistoryPage


def test_history_filters(qapp):
    history = Mock()
    now = datetime.now().astimezone()
    history.get_sessions.return_value = [
        {"mode": TimerMode.FOCUS.value, "duration_seconds": 1500,
         "completed_at": now.isoformat()},
        {"mode": TimerMode.SHORT_BREAK.value, "duration_seconds": 300,
         "completed_at": (now - timedelta(days=10)).isoformat()},
    ]
    page = HistoryPage(history, "en")
    assert page.history_table.rowCount() == 2
    assert page.history_focus_value.text() == "1"
    page.history_type_filter.setCurrentIndex(1)
    assert page.history_table.rowCount() == 1
    page.history_type_filter.setCurrentIndex(0)
    page.history_period_filter.setCurrentIndex(1)
    assert page.history_table.rowCount() == 1
    assert page.history_breaks_value.text() == "1"
    page.close()


def test_history_clear_confirmation(qapp, monkeypatch):
    history = Mock()
    history.get_sessions.return_value = []
    page = HistoryPage(history, "en")
    cleared = Mock()
    page.history_cleared.connect(cleared)
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.No)
    page.clear_history()
    history.clear_history.assert_not_called()
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes)
    page.clear_history()
    history.clear_history.assert_called_once()
    cleared.assert_called_once()
    page.close()
