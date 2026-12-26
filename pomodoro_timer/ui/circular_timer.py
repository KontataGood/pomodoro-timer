from __future__ import annotations

# Импорты Qt для рисования, свойств и плавной анимации.
from PySide6.QtCore import (
    Qt,
    QAbstractAnimation,
    QRectF,
    QSize,
    Property,
    QPropertyAnimation,
    QEasingCurve,
)
# Импорты Qt для рисования и плавного перехода цветов.
from PySide6.QtGui import (
    QPainter,
    QPen,
    QColor,
    QFont,
    QPixmap,
)
from PySide6.QtWidgets import QWidget, QSizePolicy


class CircularTimer(QWidget):
    # Текущее значение прогресса, которое будет плавно изменяться.
    _progress = 1.0

    @Property(float)
    def progress(self) -> float:
        """Возвращает текущее значение анимируемого прогресса."""
        return self._progress

    @progress.setter
    def progress(self, value: float) -> None:
        """Обновляет прогресс и запускает перерисовку индикатора."""
        value = max(0.0, min(1.0, value))
        old_angle = int(5760 * self._progress)
        self._progress = value
        if self.isVisible() and old_angle != int(5760 * value):
            self.update()

    """Круговой индикатор времени для Pomodoro Timer."""

    def __init__(self, parent: QWidget | None = None) -> None:
        """Создаёт круговой таймер с начальными значениями."""
        super().__init__(parent)

        # Начальные параметры таймера.
        self.remaining_seconds = 25 * 60
        self.total_seconds = 25 * 60
        self.mode = "focus"
        self.theme = "dark"

        # Текущий цвет кольца и целевой цвет для анимации.
        self.current_color = QColor("#F05252")
        self._static_cache_key = None
        self._static_layer = None
        self._pen_cache_key = None
        self._arc_pens = ()

        # Создаём плавную анимацию изменения прогресса кольца.
        self.progress_animation = QPropertyAnimation(
            self,
            b"progress",
            self,
        )

        # Продолжительность анимации соответствует одному шагу таймера.
        self.progress_animation.setDuration(1000)

        # Используем линейное движение без ускорения и замедления.
        self.progress_animation.setEasingCurve(
            QEasingCurve.Type.Linear
        )


        self.color_animation = QPropertyAnimation(self, b"ringColor", self)
        self.color_animation.setDuration(300)
        self.color_animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        # Цветовая палитра кругового таймера для каждой темы.
        self.theme_colors = {
            "dark": {
                "track": "#2A2E38",
                "text": "#F3F4F6",
                "focus": "#F05252",
                "short_break": "#55B88A",
                "long_break": "#6597E8",
            },
            "light": {
                "track": "#E0E3EB",
                "text": "#252936",
                "focus": "#E76560",
                "short_break": "#399B70",
                "long_break": "#477CCB",
            },
            "midnight": {
                "track": "#293152",
                "text": "#F0F0FF",
                "focus": "#F05252",
                "short_break": "#55B88A",
                "long_break": "#6597E8",
            },
        }

        # Разрешаем таймеру адаптироваться к размеру рабочей области.
        # Минимальный размер позволяет интерфейсу помещаться в небольшом окне.
        self.setMinimumSize(220, 220)

        # Ограничиваем рекомендуемый размер, чтобы круг не становился огромным.
        self.setMaximumSize(420, 420)

        # Разрешаем виджету занимать свободное пространство.
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        # Фон виджета будет прозрачным.
        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

    def animate_color(self, target_color: QColor) -> None:
        """Плавно изменяет цвет кольца до заданного оттенка."""

        if not self.isVisible():
            self.color_animation.stop()
            self.ringColor = target_color
            return
        if (self.color_animation.state() == QAbstractAnimation.State.Running
                and self.color_animation.endValue() == target_color):
            return
        if self.current_color == target_color:
            self.color_animation.stop()
            return
        self.color_animation.stop()
        self.color_animation.setStartValue(self.current_color)
        self.color_animation.setEndValue(target_color)
        self.color_animation.start()

    # Свойство позволяет Qt плавно изменять цвет кольца.
    @Property(QColor)
    def ringColor(self) -> QColor:
        """Возвращает текущий цвет кольца."""
        return self.current_color

    @ringColor.setter
    def ringColor(self, color: QColor) -> None:
        """Устанавливает новый цвет и перерисовывает кольцо."""
        if self.current_color != color:
            self.current_color = color
            if self.isVisible():
                self.update()

    def set_time(
        self,
        remaining_seconds: int,
        total_seconds: int,
        mode: str,
    ) -> None:
        """Обновляет время и плавно анимирует изменение прогресса."""

        # Запоминаем предыдущий режим и длительность фазы.
        previous_remaining = self.remaining_seconds
        previous_mode = self.mode
        previous_total = self.total_seconds

        # Не допускаем отрицательных значений времени.
        self.remaining_seconds = max(0, remaining_seconds)
        self.total_seconds = max(1, total_seconds)

        # Поддерживаем как строку, так и Enum.
        self.mode = getattr(mode, "value", mode)

        # Выбираем цвет кольца для текущего режима и темы.
        colors = self.theme_colors[self.theme]

        if self.mode == "short_break":
            target_color = QColor(colors["short_break"])
        elif self.mode == "long_break":
            target_color = QColor(colors["long_break"])
        else:
            target_color = QColor(colors["focus"])

        # Запускаем плавную смену цвета, если оттенок изменился.
        self.animate_color(target_color)

        # Вычисляем новое значение прогресса.
        target_progress = (
            self.remaining_seconds / self.total_seconds
        )

        # При смене режима или длительности сразу устанавливаем прогресс.
        if (
            not self.isVisible()
            or previous_mode != self.mode
            or previous_total != self.total_seconds
        ):
            self.progress_animation.stop()
            self.progress = target_progress
            if self.isVisible():
                self.update()
            return

        if previous_remaining != self.remaining_seconds:
            self.update()
        if (self.progress_animation.state() == QAbstractAnimation.State.Running
                and self.progress_animation.endValue() == target_progress):
            return
        if self.progress == target_progress:
            self.progress_animation.stop()
            return

        # Останавливаем предыдущую анимацию перед запуском новой.
        self.progress_animation.stop()

        # Плавно перемещаем дугу к новому значению.
        self.progress_animation.setStartValue(self.progress)
        self.progress_animation.setEndValue(target_progress)
        self.progress_animation.start()


    def hideEvent(self, event) -> None:
        self.progress_animation.stop()
        self.color_animation.stop()
        self.set_time(self.remaining_seconds, self.total_seconds, self.mode)
        super().hideEvent(event)

    def set_theme(self, theme: str) -> None:
        """Меняет цветовую палитру кругового таймера."""

        # Если тема неизвестна, используем тёмную.
        if theme not in self.theme_colors:
            theme = "dark"

        self.theme = theme
        self.set_time(self.remaining_seconds, self.total_seconds, self.mode)
        self.update()

    def sizeHint(self) -> QSize:
        """Возвращает рекомендуемый размер виджета."""
        return QSize(360, 360)

    def _render_geometry(self):
        side = min(self.width(), self.height())
        pen_width = max(6.0, side * 0.027)
        diameter = side - (pen_width / 2 + 5) * 2
        circle = QRectF(
            (self.width() - diameter) / 2,
            (self.height() - diameter) / 2,
            diameter,
            diameter,
        )
        return side, pen_width, circle

    def _static_background(self, side, pen_width, circle):
        """Cache the track and text until size, DPI, theme or time changes."""
        dpr = self.devicePixelRatioF()
        key = (self.width(), self.height(), dpr, self.theme, self.remaining_seconds)
        if key == self._static_cache_key:
            return self._static_layer
        from math import ceil
        layer = QPixmap(ceil(self.width() * dpr), ceil(self.height() * dpr))
        layer.setDevicePixelRatio(dpr)
        layer.fill(Qt.GlobalColor.transparent)
        painter = QPainter(layer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = self.theme_colors[self.theme]
        track_pen = QPen(QColor(colors["track"]), pen_width)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(circle, 90 * 16, -360 * 16)
        minutes, seconds = divmod(self.remaining_seconds, 60)
        font = QFont("Inter")
        font.setBold(True)
        font.setWeight(QFont.Weight.DemiBold)
        font.setPixelSize(max(36, int(side * 0.16)))
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.5)
        painter.setFont(font)
        painter.setPen(QColor(colors["text"]))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                         f"{minutes:02d}:{seconds:02d}")
        painter.end()
        self._static_layer = layer
        self._static_cache_key = key
        return layer

    def _progress_pens(self, pen_width):
        key = (pen_width, self.current_color.rgba())
        if key != self._pen_cache_key:
            pens = []
            for multiplier, alpha in ((4.0, 5), (3.0, 8), (2.0, 13), (1.4, 18)):
                color = QColor(self.current_color)
                color.setAlpha(alpha)
                pen = QPen(color, pen_width * multiplier)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pens.append(pen)
            pen = QPen(self.current_color, pen_width)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pens.append(pen)
            self._arc_pens = tuple(pens)
            self._pen_cache_key = key
        return self._arc_pens

    def paintEvent(self, event) -> None:
        """Reuse static artwork and paint only the changing progress arc."""
        side, pen_width, circle = self._render_geometry()
        layer = self._static_background(side, pen_width, circle)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.drawPixmap(0, 0, layer)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        progress_angle = -int(5760 * self.progress)
        for pen in self._progress_pens(pen_width):
            painter.setPen(pen)
            painter.drawArc(circle, 90 * 16, progress_angle)
        painter.end()
