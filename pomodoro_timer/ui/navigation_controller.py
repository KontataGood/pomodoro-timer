"""Page navigation and crossfade transitions."""
from PySide6.QtCore import QObject, Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import QGraphicsOpacityEffect


class NavigationController(QObject):
    def __init__(self, window, pages, sidebar, settings, page_indices,
                 refresh_history, refresh_statistics, ensure_page=None):
        super().__init__(window)
        self.window = window
        self.pages = pages
        self.sidebar = sidebar
        self.settings = settings
        self.page_indices = page_indices
        self.refresh_history = refresh_history
        self.refresh_statistics = refresh_statistics
        self.ensure_page = ensure_page
        self._page_transition = None
        self._page_transition_overlay = None

    def switch_page(self, page_id: str) -> None:
        """Переключает раздел с коротким crossfade старого снимка."""

        if self.ensure_page is not None:
            self.ensure_page(page_id)
        if page_id not in self.page_indices:
            return

        target_index = self.page_indices[page_id]
        target_widget = self.pages.widget(target_index)
        if target_widget is None:
            return

        current_widget = self.pages.currentWidget()
        if current_widget is target_widget:
            self.sidebar.set_active_page(page_id)
            if page_id == "history":
                self.refresh_history()
            elif page_id == "statistics":
                self.refresh_statistics()
            self.settings.set("last_page", page_id)
            return

        # Завершаем предыдущий переход, если пользователь быстро нажимает меню.
        if self._page_transition is not None:
            self._page_transition.stop()
            self._page_transition.deleteLater()
            self._page_transition = None

        if self._page_transition_overlay is not None:
            old_overlay = self._page_transition_overlay
            old_overlay.hide()
            old_overlay.setGraphicsEffect(None)
            old_overlay.deleteLater()
            self._page_transition_overlay = None

        # Захватываем только изображение старой страницы.
        snapshot = None
        can_animate = (
            current_widget is not None
            and self.window.isVisible()
            and self.pages.isVisible()
            and self.pages.width() > 0
            and self.pages.height() > 0
        )
        if can_animate:
            snapshot = current_widget.grab()

        # Мгновенно переключаем реальную страницу.
        self.pages.setCurrentIndex(target_index)
        self.sidebar.set_active_page(page_id)
        self.settings.set("last_page", page_id)

        # Поверх новой страницы плавно растворяется QLabel со снимком старой.
        # Эффект применяется только к QLabel, а не к графикам/виджетам страницы.
        if snapshot is not None and not snapshot.isNull():
            from PySide6.QtWidgets import QLabel as _TransitionLabel

            overlay = _TransitionLabel(self.pages)
            overlay.setObjectName("pageTransitionOverlay")
            overlay.setPixmap(snapshot)
            overlay.setScaledContents(False)
            overlay.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            overlay.setGeometry(0, 0, snapshot.width(), snapshot.height())
            overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            overlay.setStyleSheet("background: transparent;")
            overlay_effect = QGraphicsOpacityEffect(overlay)
            overlay_effect.setOpacity(1.0)
            overlay.setGraphicsEffect(overlay_effect)
            overlay.show()
            overlay.raise_()

            animation = QPropertyAnimation(overlay_effect, b"opacity", self)
            animation.setDuration(155)
            animation.setStartValue(1.0)
            animation.setEndValue(0.0)
            animation.setEasingCurve(QEasingCurve.Type.OutCubic)

            self._page_transition = animation
            self._page_transition_overlay = overlay

            def finish_page_transition() -> None:
                if self._page_transition_overlay is overlay:
                    self._page_transition_overlay = None
                    self._page_transition = None
                overlay.hide()
                overlay.setGraphicsEffect(None)
                overlay.deleteLater()
                animation.deleteLater()

            animation.finished.connect(finish_page_transition)
            animation.start()

        # Обновляем данные после запуска перехода.
        if page_id == "history":
            self.refresh_history()
        elif page_id == "statistics":
            self.refresh_statistics()

    def save_sidebar_state(self) -> None:
        """Сохраняет состояние раскрытия боковой панели."""
        self.settings.set(
            "sidebar_expanded",
            self.sidebar.expanded,
        )

