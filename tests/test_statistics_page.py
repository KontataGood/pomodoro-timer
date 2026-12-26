from datetime import datetime
from unittest.mock import Mock

from pomodoro_timer.ui.statistics_page import StatisticsPage


def test_statistics_page(qapp):
    history = Mock()
    history.get_sessions.return_value = [
        {"mode": "focus", "duration_seconds": 1500,
         "completed_at": datetime.now().astimezone().isoformat()},
        {"mode": "short_break", "duration_seconds": 300,
         "completed_at": datetime.now().astimezone().isoformat()},
    ]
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
    history.get_sessions.return_value = []
    page.refresh()
    assert page.stats_focus_value.text() == "0"
    page.close()
