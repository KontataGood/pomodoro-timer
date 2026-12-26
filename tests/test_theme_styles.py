import pytest

from pomodoro_timer.ui.theme_styles import build_stylesheet


@pytest.mark.parametrize("theme,color", [
    ("dark", "#10131B"),
    ("light", "#EEF1F7"),
    ("midnight", "#0B1020"),
])
def test_theme_styles(theme, color):
    stylesheet = build_stylesheet(theme)
    assert f"background: {color};" in stylesheet
    assert "QMainWindow" in stylesheet
    assert "sidebarButton" in stylesheet


def test_unknown_theme_falls_back_to_dark():
    assert build_stylesheet("unknown") == build_stylesheet("dark")
