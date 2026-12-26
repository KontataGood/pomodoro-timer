"""System tray menu and timer status icon."""
from PySide6.QtCore import QObject, Qt, QRectF
from PySide6.QtGui import QAction, QIcon, QPixmap, QColor, QPainter, QPen, QBrush
from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from pomodoro_timer.core.timer import TimerMode


class TrayController(QObject):
    def __init__(self, window, timer, timer_controller, icon_path, language, show_window, open_mini, toggle_timer, quit_app) -> None:
        """Настраивает значок и расширенное меню системного трея."""
        super().__init__(window)
        self.timer = timer
        self.timer_controller = timer_controller
        self.tray_icon_path = icon_path
        self.language = language
        self._show_main_window = show_window
        self._open_mini_timer = open_mini
        self._toggle_timer = toggle_timer
        self._quit_application = quit_app
        self._base_pixmap = QPixmap(str(self.tray_icon_path))
        self._icon_cache: dict[tuple[TimerMode, bool], QIcon] = {}
        self._last_icon_state: tuple[TimerMode, bool] | None = None
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon(self._base_pixmap))

        self.tray_menu = QMenu(window)

        # Основные действия меню.
        self.show_action = QAction(self)
        self.show_action.triggered.connect(self._show_main_window)
        self.tray_menu.addAction(self.show_action)

        self.mini_timer_action = QAction(self)
        self.mini_timer_action.triggered.connect(self._open_mini_timer)
        self.tray_menu.addAction(self.mini_timer_action)

        self.tray_menu.addSeparator()

        # Неактивная строка показывает время и режим без открытия окна.
        self.tray_status_action = QAction(self)
        self.tray_status_action.setEnabled(False)
        self.tray_menu.addAction(self.tray_status_action)

        self.tray_toggle_action = QAction(self)
        self.tray_toggle_action.triggered.connect(self._toggle_timer)
        self.tray_menu.addAction(self.tray_toggle_action)

        self.tray_reset_action = QAction(self)
        self.tray_reset_action.triggered.connect(self.timer_controller.reset)
        self.tray_menu.addAction(self.tray_reset_action)

        self.tray_menu.addSeparator()

        self.quit_action = QAction(self)
        self.quit_action.triggered.connect(self._quit_application)
        self.tray_menu.addAction(self.quit_action)

        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.activated.connect(self._tray_activated)
        self.tray_icon.show()

        self.notifications_available = QSystemTrayIcon.supportsMessages()
        self._retranslate_tray_menu()

    def _retranslate_tray_menu(self) -> None:
        """Обновляет подписи меню трея на текущем языке."""
        if not hasattr(self, "tray_icon"):
            return

        if self.language == "ru":
            self.show_action.setText("Открыть Pomodoro Timer")
            self.mini_timer_action.setText("Открыть мини-таймер")
            self.tray_reset_action.setText("Сбросить текущую сессию")
            self.quit_action.setText("Выход")
        else:
            self.show_action.setText("Open Pomodoro Timer")
            self.mini_timer_action.setText("Open mini timer")
            self.tray_reset_action.setText("Reset current session")
            self.quit_action.setText("Quit")

        self._update_tray_status()

    def _update_tray_status(self) -> None:
        """Обновляет время, режим и действие запуска/паузы в меню трея."""
        if not hasattr(self, "tray_status_action"):
            return

        minutes, seconds = divmod(
            max(0, self.timer.remaining_seconds), 60
        )
        time_text = f"{minutes:02d}:{seconds:02d}"

        mode_labels = {
            TimerMode.FOCUS: ("Фокус", "Focus"),
            TimerMode.SHORT_BREAK: ("Короткий перерыв", "Short break"),
            TimerMode.LONG_BREAK: ("Длинный перерыв", "Long break"),
        }
        ru_mode, en_mode = mode_labels[self.timer.mode]
        mode_text = ru_mode if self.language == "ru" else en_mode

        if self.language == "ru":
            state = "Работает" if self.timer.is_running else "На паузе"
            action_text = "Пауза" if self.timer.is_running else "Продолжить"
        else:
            state = "Running" if self.timer.is_running else "Paused"
            action_text = "Pause" if self.timer.is_running else "Resume"

        status_text = f"{mode_text} · {time_text} · {state}"
        if self.tray_status_action.text() != status_text:
            self.tray_status_action.setText(status_text)
        if self.tray_toggle_action.text() != action_text:
            self.tray_toggle_action.setText(action_text)
        self._update_tray_icon()

    def _update_tray_icon(self) -> None:
        """Обновляет значок трея по режиму и состоянию таймера."""
        if not hasattr(self, "tray_icon"):
            return

        key = (self.timer.mode, self.timer.is_running)
        if key == self._last_icon_state:
            return
        if key in self._icon_cache:
            self.tray_icon.setIcon(self._icon_cache[key])
            self._last_icon_state = key
            return

        pixmap = self._base_pixmap.copy()
        if pixmap.isNull():
            # Не подменяем иконку пустым изображением, если ресурс не найден.
            return

        # Цветной маркер различает фокус и два типа перерыва.
        mode_colors = {
            TimerMode.FOCUS: QColor("#F16B66"),
            TimerMode.SHORT_BREAK: QColor("#43B581"),
            TimerMode.LONG_BREAK: QColor("#4A90E2"),
        }
        marker_color = mode_colors.get(self.timer.mode, QColor("#989EAC"))

        # Рисуем небольшой индикатор в правом нижнем углу базовой иконки.
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        diameter = max(18, pixmap.width() // 3)
        margin = max(1, pixmap.width() // 32)
        badge = QRectF(
            pixmap.width() - diameter - margin,
            pixmap.height() - diameter - margin,
            diameter,
            diameter,
        )
        painter.setPen(QPen(QColor("#171A21"), max(1, diameter // 12)))
        painter.setBrush(QBrush(marker_color))
        painter.drawEllipse(badge)

        # На паузе рисуем две полосы; во время работы — белую точку.
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        if self.timer.is_running:
            dot_size = diameter * 0.22
            painter.drawEllipse(
                QRectF(
                    badge.center().x() - dot_size / 2,
                    badge.center().y() - dot_size / 2,
                    dot_size,
                    dot_size,
                )
            )
        else:
            bar_width = max(2, diameter * 0.13)
            bar_height = diameter * 0.42
            gap = diameter * 0.12
            first_x = badge.center().x() - gap / 2 - bar_width
            second_x = badge.center().x() + gap / 2
            top = badge.center().y() - bar_height / 2
            painter.drawRoundedRect(
                QRectF(first_x, top, bar_width, bar_height), 1, 1
            )
            painter.drawRoundedRect(
                QRectF(second_x, top, bar_width, bar_height), 1, 1
            )

        painter.end()
        icon = QIcon(pixmap)
        self._icon_cache[key] = icon
        self.tray_icon.setIcon(icon)
        self._last_icon_state = key

    def _tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """Открывает главное окно двойным или одиночным кликом по значку."""
        if reason in (
                QSystemTrayIcon.ActivationReason.Trigger,
                QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self._show_main_window()

