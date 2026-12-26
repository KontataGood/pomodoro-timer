from datetime import datetime, timedelta, timezone

from pomodoro_timer.core.history import SessionHistory


def test_queries(tmp_path):
    history = SessionHistory(tmp_path / "history.db")
    today = datetime.now().astimezone().date()
    midnight = datetime.combine(today, datetime.min.time()).astimezone()
    before = (midnight - timedelta(seconds=1)).astimezone(timezone.utc)
    after = (midnight + timedelta(seconds=1)).astimezone(timezone.utc)
    with history._connect() as connection:
        connection.executemany(
            "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
            [("focus", 1500, before.isoformat()),
             ("short_break", 300, after.isoformat())]
            + [("focus", 60, after.isoformat())] * 120,
        )
    assert history.summary() == (121, 8700, 1)
    count, rows = history.filtered_sessions("focus", today)
    assert count == 120
    assert len(rows) == 100
    assert rows[0]["id"] > rows[-1]["id"]
    assert history.focus_by_day(today - timedelta(days=1), today) == {
        today - timedelta(days=1): (1500, 1), today: (7200, 120)
    }
    assert SessionHistory(history.database_path).summary() == (121, 8700, 1)
    history.clear_history()
    assert history.summary() == (0, 0, 0)
    assert history.filtered_sessions() == (0, [])
