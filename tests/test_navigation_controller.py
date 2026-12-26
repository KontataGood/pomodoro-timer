from unittest.mock import Mock

from PySide6.QtWidgets import QWidget, QStackedWidget
from pomodoro_timer.ui.navigation_controller import NavigationController


def test_navigation(qapp):
    window = QWidget()
    pages = QStackedWidget(window)
    pages.addWidget(QWidget())
    pages.addWidget(QWidget())
    pages.addWidget(QWidget())
    sidebar, settings = Mock(), Mock()
    history, statistics = Mock(), Mock()
    controller = NavigationController(
        window, pages, sidebar, settings,
        {"timer": 0, "history": 1, "statistics": 2},
        history, statistics,
    )
    controller.switch_page("unknown")
    assert pages.currentIndex() == 0
    settings.set.assert_not_called()
    controller.switch_page("history")
    assert pages.currentIndex() == 1
    sidebar.set_active_page.assert_called_with("history")
    settings.set.assert_called_with("last_page", "history")
    history.assert_called_once()
    controller.switch_page("history")
    assert history.call_count == 2
    controller.switch_page("statistics")
    assert pages.currentIndex() == 2
    statistics.assert_called_once()
    sidebar.expanded = True
    controller.save_sidebar_state()
    settings.set.assert_called_with("sidebar_expanded", True)
    window.close()
