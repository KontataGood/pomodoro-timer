from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.ui.statistics_page import StatisticsPage


def test_statistics_page(qapp, tmp_path):
    history = SessionHistory(tmp_path / "history.db")
    history.add_session("focus", 1500)
    history.add_session("short_break", 300)
    page = StatisticsPage(history, "en")
    assert page.stats_focus_value.text() == "1"
    assert page.stats_time_value.text() == "25 min"
    assert len(page.statistics_chart.daily_values) == 7
    assert page.statistics_chart.daily_values[-1][1:] == (1500, 1)
    page.language = "ru"
    page.retranslate()
    page.refresh()
    assert page.statistics_heading.text() == "Статистика"
    assert page.stats_time_value.text() == "25 мин"
    history.clear_history()
    page.refresh()
    assert page.stats_focus_value.text() == "0"
    page.close()
