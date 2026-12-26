from datetime import datetime, timedelta
from unittest.mock import Mock

from PySide6.QtWidgets import QMessageBox
from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.ui.history_page import HistoryPage


def test_history_filters(qapp, tmp_path):
    history = SessionHistory(tmp_path / "history.db")
    now = datetime.now().astimezone()
    with history._connect() as connection:
        connection.executemany(
            "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
            [("focus", 1500, now.isoformat()),
             ("short_break", 300, (now - timedelta(days=10)).isoformat())],
        )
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


def test_history_clear_confirmation(qapp, monkeypatch, tmp_path):
    history = SessionHistory(tmp_path / "history.db")
    history.add_session("focus", 1500)
    page = HistoryPage(history, "en")
    cleared = Mock()
    page.history_cleared.connect(cleared)
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.No)
    page.clear_history()
    assert history.summary() == (1, 1500, 0)
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes)
    page.clear_history()
    assert history.summary() == (0, 0, 0)
    cleared.assert_called_once()
    page.close()
