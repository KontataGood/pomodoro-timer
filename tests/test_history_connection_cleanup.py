from pomodoro_timer.core.history import SessionHistory


def test_history_releases_database_file(tmp_path):
    path = tmp_path / "history.db"
    history = SessionHistory(path)
    history.add_session("focus", 1500)
    assert history.count_completed_focus_sessions() == 1
    assert len(history.get_sessions()) == 1
    history.delete_sessions_older_than(30)
    history.clear_history()
    path.unlink()
    assert not path.exists()
