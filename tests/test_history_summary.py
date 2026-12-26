import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

import pytest

from pomodoro_timer.core.history import SessionHistory


def test_summary_migrates_existing_database(tmp_path):
    path = tmp_path / "legacy.db"
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""
            CREATE TABLE sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mode TEXT NOT NULL, duration_seconds INTEGER NOT NULL,
                completed_at TEXT NOT NULL
            )
        """)
        connection.executemany(
            "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
            [("focus", 1500, "2024-01-01T12:00:00+00:00"),
             ("short_break", 300, "2024-01-01T13:00:00+00:00")],
        )
    history = SessionHistory(path)
    assert history.summary() == (1, 1500, 1)
    assert len(history.get_sessions()) == 2
    assert SessionHistory(path).summary() == (1, 1500, 1)
    history.add_session("focus", 900)
    assert history.summary() == (2, 2400, 1)
    assert history.count_completed_focus_sessions() == 2
    assert history.filtered_sessions()[0] == 3
    assert history.filtered_sessions("focus")[0] == 2
    assert history.delete_sessions_older_than(30) == 2
    assert history.summary() == (1, 900, 0)
    history.clear_history()
    assert history.summary() == (0, 0, 0)


def test_summary_updates_and_rolls_back(tmp_path):
    history = SessionHistory(tmp_path / "history.db")
    history.add_session("focus", 1500)
    with history._connect() as connection:
        connection.execute("UPDATE sessions SET mode = 'short_break', duration_seconds = 300")
    assert history.summary() == (0, 0, 1)
    with history._connect() as connection:
        connection.execute("UPDATE sessions SET mode = 'focus', duration_seconds = 600")
    assert history.summary() == (1, 600, 0)
    with pytest.raises(RuntimeError):
        with history._connect() as connection:
            connection.execute("DELETE FROM sessions")
            raise RuntimeError("abort transaction")
    assert history.summary() == (1, 600, 0)
    assert len(history.get_sessions()) == 1
    with closing(sqlite3.connect(history.database_path)) as connection, connection:
        connection.execute(
            "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
            ("focus", 300, datetime.now().astimezone().isoformat()),
        )
    assert history.summary() == (2, 900, 0)
    assert SessionHistory(history.database_path).summary() == (2, 900, 0)
