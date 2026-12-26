from __future__ import annotations

# Событие закрытия окна и инструменты для рисования круглого прогресса.
from PySide6.QtGui import QCloseEvent, QColor, QFont, QPainter, QPen, QPixmap
from math import ceil
from PySide6.QtCore import (
    Property,
    QAbstractAnimation,
    QEasingCurve,
    QPoint,
    QPropertyAnimation,
    QRectF,
    Qt,
    QSize,
)
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pomodoro_timer.core.timer import PomodoroTimer, TimerMode
from pomodoro_timer.services.timer_controller import TimerController
from pomodoro_timer.ui.translations import translate


class MiniTimerDial(QWidget):
    """Компактный круговой индикатор времени для плавающего окна."""

    def __init__(self, timer: PomodoroTimer, parent=None) -> None:
        super().__init__(parent)
        self.timer = timer
        self.remaining_seconds = timer.remaining_seconds
        self.theme = "dark"
        self.accent = QColor("#F16B66")
        self.track = QColor("#30364B")
        self.text_color = QColor("#F4F5FF")
        self._progress = 0.0
        self._ring_color = QColor(self.accent)
        self._static_cache_key = None
        self._static_layer = None
        self._pen_cache_key = None
        self._progress_pen = None

        # Анимации смягчают движение дуги и смену цвета между режимами.
        self.progress_animation = QPropertyAnimation(self, b"progress", self)
        self.progress_animation.setDuration(850)
        self.progress_animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

        self.color_animation = QPropertyAnimation(
            self, b"ringColor", self
        )
        self.color_animation.setDuration(300)
        self.color_animation.setEasingCurve(
            QEasingCurve.Type.InOutCubic
        )

        self.setMinimumSize(92, 92)
        self.setMaximumSize(92, 92)

    def _get_progress(self) -> float:
        return self._progress

    def _set_progress(self, value: float) -> None:
        old_angle = int(5760 * self._progress)
        self._progress = max(0.0, min(1.0, float(value)))
        if self.isVisible() and old_angle != int(5760 * self._progress):
            self.update()

    progress = Property(float, _get_progress, _set_progress)

    def _get_ring_color(self) -> QColor:
        return QColor(self._ring_color)

    def _set_ring_color(self, value: QColor) -> None:
        if self._ring_color != value:
            self._ring_color = QColor(value)
            if self.isVisible():
                self.update()

    ringColor = Property(QColor, _get_ring_color, _set_ring_color)

    def set_theme(self, theme: str) -> None:
        """Обновляет цвета индикатора под тему и текущий режим."""
        self.theme = theme
        if theme == "light":
            self.track = QColor("#D7DDEA")
            self.text_color = QColor("#202536")
        elif theme == "midnight":
            self.track = QColor("#27345B")
            self.text_color = QColor("#F1F3FF")
        else:
            self.track = QColor("#30364B")
            self.text_color = QColor("#F4F5FF")
        self._update_mode_color(animated=True)
        self.update()

    def _update_mode_color(self, animated: bool = False) -> None:
        """Выбирает акцентный цвет для фокуса или перерыва."""
        if self.timer.mode == TimerMode.FOCUS:
            color = {
                "dark": "#F16B66",
                "light": "#E65B56",
                "midnight": "#8F7BFF",
            }.get(self.theme, "#F16B66")
        elif self.timer.mode == TimerMode.SHORT_BREAK:
            color = "#55B98A"
        else:
            color = "#6C9EFF"
        target_color = QColor(color)
        self.accent = QColor(target_color)

        if (animated and self.isVisible()
                and self.color_animation.state() == QAbstractAnimation.State.Running
                and self.color_animation.endValue() == target_color):
            return
        if animated and self.isVisible() and self._ring_color != target_color:
            self.color_animation.stop()
            self.color_animation.setStartValue(self._ring_color)
            self.color_animation.setEndValue(target_color)
            self.color_animation.start()
        else:
            self.color_animation.stop()
            if self._ring_color != target_color:
                self._set_ring_color(target_color)

    def refresh(self, seconds: int | None = None) -> None:
        """Обновляет время и плавно перемещает дугу прогресса."""
        previous_seconds = self.remaining_seconds
        if seconds is not None:
            self.remaining_seconds = max(0, seconds)

        total = max(1, self.timer.duration_for(self.timer.mode))
        elapsed = max(0, min(total, total - self.remaining_seconds))
        target_progress = elapsed / total

        self._update_mode_color(animated=True)
        if previous_seconds != self.remaining_seconds and self.isVisible():
            self.update()
        if not self.isVisible():
            self.progress_animation.stop()
            self._set_progress(target_progress)
            return
        if (self.progress_animation.state() == QAbstractAnimation.State.Running
                and self.progress_animation.endValue() == target_progress):
            return
        self.progress_animation.stop()
        if self._progress != target_progress:
            self.progress_animation.setStartValue(self._progress)
            self.progress_animation.setEndValue(target_progress)
            self.progress_animation.start()

    def hideEvent(self, event) -> None:
        self.progress_animation.stop()
        self.color_animation.stop()
        self.refresh(self.remaining_seconds)
        super().hideEvent(event)

    def _render_geometry(self):
        side = min(self.width(), self.height())
        return QRectF(
            (self.width() - side) / 2 + 7,
            (self.height() - side) / 2 + 7,
            side - 14,
            side - 14,
        )

    def _static_background(self, rect):
        dpr = self.devicePixelRatioF()
        key = (self.width(), self.height(), dpr, self.track.rgba(),
               self.text_color.rgba(), self.remaining_seconds)
        if key == self._static_cache_key:
            return self._static_layer
        layer = QPixmap(ceil(self.width() * dpr), ceil(self.height() * dpr))
        layer.setDevicePixelRatio(dpr)
        layer.fill(Qt.GlobalColor.transparent)
        painter = QPainter(layer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        track_pen = QPen(self.track, 5)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawArc(rect, 90 * 16, -360 * 16)
        minutes, seconds = divmod(self.remaining_seconds, 60)
        painter.setPen(self.text_color)
        painter.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                         f"{minutes:02d}:{seconds:02d}")
        painter.end()
        self._static_layer = layer
        self._static_cache_key = key
        return layer

    def _get_progress_pen(self):
        key = self._ring_color.rgba()
        if key != self._pen_cache_key:
            pen = QPen(self._ring_color, 5)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            self._progress_pen = pen
            self._pen_cache_key = key
        return self._progress_pen

    def paintEvent(self, event) -> None:
        """Reuse the static track and text; draw the animated arc."""
        rect = self._render_geometry()
        layer = self._static_background(rect)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.drawPixmap(0, 0, layer)
        painter.setPen(self._get_progress_pen())
        painter.drawArc(rect, 90 * 16, -int(5760 * self._progress))
        painter.end()


class MiniTimer(QWidget):
    """Компактное плавающее окно для управления основным Pomodoro-таймером."""

    def __init__(self, timer: PomodoroTimer, parent=None, *,
                 controller: TimerController | None = None) -> None:
        super().__init__(parent)
        self.timer = timer
        self.controller = controller if controller is not None else TimerController(timer)
        self.snap_to_edges = True
        self._drag_position: QPoint | None = None

        # Убираем системную рамку и заголовок, оставляя окно поверх остальных.
        self.setWindowTitle("Pomodoro Mini Timer")
        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setMinimumSize(300, 220)
        self.setMaximumSize(300, 220)
        self.resize(300, 220)

        # Позиция мини-окна сохраняется между запусками приложения.
        self.position_settings = QSettings(
            "KontataGood", "PomodoroTimer"
        )
        self._restore_position()

        self._apply_theme()

        # Внешняя карточка с тонкой рамкой и скруглёнными углами.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 11)
        layout.setSpacing(7)

        # Заголовок одновременно служит удобной областью для перетаскивания.
        header = QHBoxLayout()
        header.setContentsMargins(2, 0, 2, 0)
        self.mode_label = QLabel()
        self.mode_label.setObjectName("modeLabel")
        self.mode_label.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self.mode_label.installEventFilter(self)
        header.addWidget(self.mode_label)
        header.addStretch(1)

        self.main_window_button = QPushButton(
            translate(self._language(), "mini_open")
        )
        self.main_window_button.setObjectName("headerActionButton")
        self.main_window_button.setFixedSize(78, 27)
        self.main_window_button.setToolTip(
            translate(self._language(), "show_main_window")
        )
        self.main_window_button.clicked.connect(self._show_main_window)
        header.addWidget(self.main_window_button)

        self.close_button = QPushButton(
            translate(self._language(), "mini_hide")
        )
        self.close_button.setObjectName("headerActionButton")
        self.close_button.setFixedSize(72, 27)
        self.close_button.setToolTip(
            translate(self._language(), "close_mini_timer")
        )
        self.close_button.clicked.connect(self.hide)
        header.addWidget(self.close_button)
        layout.addLayout(header)

        # Круговой индикатор повторно использует тот же объект таймера.
        self.dial = MiniTimerDial(self.timer, self)
        layout.addWidget(self.dial, alignment=Qt.AlignmentFlag.AlignCenter)
        self.dial.set_theme(getattr(self.parentWidget(), "theme", "dark"))

        # Быстрое переключение режимов использует общий основной таймер.
        mode_controls = QHBoxLayout()
        mode_controls.setSpacing(7)
        self.mode_buttons: dict[TimerMode, QPushButton] = {}
        self.mode_button_group = QButtonGroup(self)
        self.mode_button_group.setExclusive(True)
        mode_labels = {
            TimerMode.FOCUS: "mini_mode_focus",
            TimerMode.SHORT_BREAK: "mini_mode_short_break",
            TimerMode.LONG_BREAK: "mini_mode_long_break",
        }
        for mode, translation_key in mode_labels.items():
            button = QPushButton(translate(self._language(), translation_key))
            button.setObjectName("modeButton")
            button.setCheckable(True)
            button.setFixedHeight(30)
            button.clicked.connect(
                lambda checked=False, selected_mode=mode:
                    self.controller.set_mode(selected_mode)
            )
            self.mode_buttons[mode] = button
            self.mode_button_group.addButton(button)
            mode_controls.addWidget(button, 1)
        layout.addLayout(mode_controls)

        # Нижняя панель управления содержит компактные кнопки запуска и сброса.
        controls = QHBoxLayout()
        controls.setSpacing(10)
        controls.addStretch(1)

        self.toggle_button = QPushButton()
        self.toggle_button.setObjectName("primaryActionButton")
        self.toggle_button.setFixedSize(112, 32)
        self.toggle_button.clicked.connect(self._toggle_timer)
        controls.addWidget(self.toggle_button)

        self.reset_button = QPushButton(
            translate(self._language(), "mini_reset")
        )
        self.reset_button.setObjectName("secondaryActionButton")
        self.reset_button.setFixedSize(88, 32)
        self.reset_button.setToolTip(
            translate(self._language(), "restart")
        )
        self.reset_button.clicked.connect(self._reset_timer)
        controls.addWidget(self.reset_button)
        controls.addStretch(1)
        layout.addLayout(controls)

        # Мини-окно получает обновления от основного таймера.
        self.timer.tick.connect(self._update_time)
        self.timer.mode_changed.connect(self._update_mode)
        self.timer.running_changed.connect(self._update_running_state)

        self._update_time(self.timer.remaining_seconds)
        self._update_mode(self.timer.mode)
        self._update_running_state(self.timer.is_running)
        self._retranslate_ui()

    def _restore_position(self) -> None:
        """Восстанавливает позицию, если она находится на доступном экране."""
        saved_position = self.position_settings.value("mini_timer/position")
        if not isinstance(saved_position, QPoint):
            return

        screen = QApplication.screenAt(saved_position)
        if screen is None:
            screen = QApplication.primaryScreen()
        if screen is None:
            return

        available = screen.availableGeometry()
        x = max(
            available.left(),
            min(
                saved_position.x(),
                available.right() - self.width() + 1,
            ),
        )
        y = max(
            available.top(),
            min(
                saved_position.y(),
                available.bottom() - self.height() + 1,
            ),
        )
        self.move(QPoint(x, y))

    def _save_position(self) -> None:
        """Записывает координаты окна в настройки приложения."""
        self.position_settings.setValue(
            "mini_timer/position", self.pos()
        )

    def _apply_theme(self) -> None:
        """Подбирает цвета карточки и кнопок под текущую тему приложения."""
        main_window = self.parentWidget()
        theme = getattr(main_window, "theme", "dark")

        palettes = {
            "dark": {
                "background": "#111827",
                "surface": "#1B263B",
                "border": "#394966",
                "text": "#F3F4FF",
                "muted": "#AAB5D6",
                "button": "#242D49",
                "hover": "#303C60",
                "accent": "#8F7BFF",
            },
            "light": {
                "background": "#EEF2F8",
                "surface": "#FFFFFF",
                "border": "#D1DCEB",
                "text": "#202536",
                "muted": "#69738A",
                "button": "#E8ECF5",
                "hover": "#DDE3EF",
                "accent": "#7460E8",
            },
            "midnight": {
                "background": "#0B1224",
                "surface": "#14213D",
                "border": "#354A78",
                "text": "#F1F3FF",
                "muted": "#9BA8D0",
                "button": "#1B284B",
                "hover": "#293960",
                "accent": "#8F7BFF",
            },
        }
        c = palettes.get(theme, palettes["dark"])
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {c["background"]};
                color: {c["text"]};
                font-family: "Segoe UI", Arial, sans-serif;
            }}
            MiniTimer {{
                background-color: {c["surface"]};
                border: 1px solid {c["border"]};
                border-radius: 19px;
            }}
            QLabel#modeLabel {{
                color: {c["muted"]};
                background: transparent;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
            }}
            MiniTimerDial {{
                background: transparent;
                border: none;
            }}
            QPushButton {{
                background-color: {c["button"]};
                color: {c["text"]};
                border: 1px solid {c["border"]};
                border-radius: 11px;
                font-size: 15px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {c["hover"]};
                border-color: {c["accent"]};
            }}
            QPushButton#modeButton {{
                font-size: 10px;
                border-radius: 11px;
                padding: 3px 5px;
            }}
            QPushButton#headerActionButton {{
                font-size: 10px;
                font-weight: 700;
                border-radius: 8px;
                padding: 2px 6px;
            }}
            QPushButton#secondaryActionButton {{
                font-size: 12px;
                font-weight: 700;
                border-radius: 11px;
            }}
            QPushButton#modeButton:checked {{
                background-color: {c["accent"]};
                color: white;
                border-color: {c["accent"]};
            }}
            QPushButton:pressed {{
                background-color: {c["accent"]};
                color: white;
            }}
            QPushButton#primaryActionButton {{
                background-color: {c["accent"]};
                color: white;
                border: none;
                font-size: 12px;
                font-weight: 700;
                border-radius: 10px;
            }}
            QPushButton#primaryActionButton:hover {{
                background-color: {c["hover"]};
                border: 1px solid {c["accent"]};
            }}
        """)

    def set_theme(self, theme: str) -> None:
        """Применяет выбранную тему к карточке и круговому индикатору."""
        self._apply_theme()
        self.dial.set_theme(theme)

    def _language(self) -> str:
        """Возвращает язык главного окна приложения."""
        main_window = self.parentWidget()
        if main_window is not None:
            return main_window.language
        return "en"

    def _update_time(self, seconds: int) -> None:
        """Обновляет круговой индикатор времени."""
        self.dial.refresh(seconds)

    def _update_mode(self, mode: TimerMode) -> None:
        """Обновляет подпись режима и цвет кольца."""
        labels = {
            TimerMode.FOCUS: "focus",
            TimerMode.SHORT_BREAK: "short_break",
            TimerMode.LONG_BREAK: "long_break",
        }
        self.mode_label.setText(
            translate(self._language(), labels[mode]).upper()
        )
        for button_mode, button in self.mode_buttons.items():
            button.setChecked(button_mode == mode)
        self.dial.refresh(self.timer.remaining_seconds)

    def _update_running_state(self, running: bool) -> None:
        """Меняет символ основной кнопки в зависимости от состояния."""
        action_key = "pause" if running else (
            "start_focus"
            if self.timer.mode == TimerMode.FOCUS
            else "start_long_break"
            if self.timer.mode == TimerMode.LONG_BREAK
            else "start_break"
        )
        self.toggle_button.setText(
            translate(self._language(), action_key)
        )
        self.toggle_button.setToolTip(
            translate(self._language(), action_key)
        )

    def _toggle_timer(self) -> None:
        """Ставит основной таймер на паузу или запускает его."""
        self.controller.toggle()

    def _reset_timer(self) -> None:
        """Сбрасывает текущую фазу основного таймера."""
        self.controller.reset()

    def _show_main_window(self) -> None:
        """Скрывает мини-окно и выводит главное окно на передний план."""
        main_window = self.parentWidget()
        if main_window is None:
            return
        self.hide()
        main_window.showNormal()
        main_window.raise_()
        main_window.activateWindow()

    def _retranslate_ui(self) -> None:
        """Обновляет подсказки кнопок после смены языка."""
        self.main_window_button.setText(
            translate(self._language(), "mini_open")
        )
        self.main_window_button.setToolTip(
            translate(self._language(), "show_main_window")
        )
        self.close_button.setText(
            translate(self._language(), "mini_hide")
        )
        self.close_button.setToolTip(
            translate(self._language(), "close_mini_timer")
        )
        self.reset_button.setText(
            translate(self._language(), "mini_reset")
        )
        self.reset_button.setToolTip(
            translate(self._language(), "restart")
        )
        mode_labels = {
            TimerMode.FOCUS: "mini_mode_focus",
            TimerMode.SHORT_BREAK: "mini_mode_short_break",
            TimerMode.LONG_BREAK: "mini_mode_long_break",
        }
        for mode, button in self.mode_buttons.items():
            button.setText(translate(self._language(), mode_labels[mode]))
        self._update_mode(self.timer.mode)
        self._update_running_state(self.timer.is_running)

    def eventFilter(self, watched, event) -> bool:
        """Позволяет перетаскивать окно за верхнюю строку режима."""
        if watched is self.mode_label:
            if event.type() == event.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    self._drag_position = (
                        event.globalPosition().toPoint()
                        - self.frameGeometry().topLeft()
                    )
                    return True
            elif event.type() == event.Type.MouseMove:
                if (
                    event.buttons() & Qt.MouseButton.LeftButton
                    and self._drag_position is not None
                ):
                    self.move(
                        event.globalPosition().toPoint()
                        - self._drag_position
                    )
                    return True
            elif event.type() == event.Type.MouseButtonRelease:
                if event.button() == Qt.MouseButton.LeftButton:
                    self._drag_position = None
                    self._snap_to_screen_edge()
                    self._save_position()
                    return True
        return super().eventFilter(watched, event)

    def closeEvent(self, event: QCloseEvent) -> None:
        """Сохраняет позицию и закрывает окно, не останавливая таймер."""
        self._save_position()
        if self.timer.is_running:
            event.ignore()
            self.hide()
            return
        event.accept()

    def mousePressEvent(self, event) -> None:
        """Начинает перемещение окна при захвате свободной области."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        """Перемещает окно вслед за курсором."""
        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self._drag_position is not None
        ):
            self.move(
                event.globalPosition().toPoint() - self._drag_position
            )
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        """При отпускании мыши приклеивает окно к ближайшему краю."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = None
            self._snap_to_screen_edge()
            self._save_position()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _snap_to_screen_edge(self) -> None:
        """Выравнивает окно по ближайшему краю рабочей области экрана."""
        if not self.snap_to_edges:
            return

        screen = QApplication.screenAt(self.frameGeometry().center())
        if screen is None:
            screen = QApplication.primaryScreen()
        if screen is None:
            return

        available = screen.availableGeometry()
        window = self.frameGeometry()
        distances = {
            "left": abs(window.left() - available.left()),
            "right": abs(available.right() - window.right()),
            "top": abs(window.top() - available.top()),
            "bottom": abs(available.bottom() - window.bottom()),
        }
        edge = min(distances, key=distances.get)
        if distances[edge] > 40:
            return

        x, y = window.x(), window.y()
        if edge == "left":
            x = available.left()
        elif edge == "right":
            x = available.right() - window.width() + 1
        elif edge == "top":
            y = available.top()
        elif edge == "bottom":
            y = available.bottom() - window.height() + 1

        x = max(
            available.left(),
            min(x, available.right() - window.width() + 1),
        )
        y = max(
            available.top(),
            min(y, available.bottom() - window.height() + 1),
        )
        self.move(QPoint(x, y))
