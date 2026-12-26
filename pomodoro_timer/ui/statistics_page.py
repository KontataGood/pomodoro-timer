"""Statistics page and its daily focus chart."""
from __future__ import annotations

from datetime import datetime, timedelta
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPalette
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.core.timer import TimerMode


class DailyFocusChart(QWidget):
    """Рисует столбчатый график фокусировки за последние семь дней."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.daily_values: list[tuple[str, int, int]] = []
        self.setMinimumHeight(260)

    def set_data(self, values: list[tuple[str, int, int]]) -> None:
        """Принимает подпись дня, секунды фокусировки и число сессий."""
        self.daily_values = values
        self.update()

    def paintEvent(self, event) -> None:
        """Отрисовывает сетку, столбцы и подписи дней."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(18, 14, -18, -12)
        if rect.width() <= 0 or rect.height() <= 0:
            return

        text_color = self.palette().color(QPalette.ColorRole.Text)
        muted_color = self.palette().color(QPalette.ColorRole.Mid)
        accent_color = QColor("#F16B66")

        # Оставляем место для подписей значений и дней недели.
        plot = rect.adjusted(34, 8, -8, -34)
        if plot.width() <= 0 or plot.height() <= 0:
            return

        values = self.daily_values or [
            ("", 0, 0) for _ in range(7)
        ]
        max_value = max((seconds for _, seconds, _ in values), default=0)
        scale_max = max(max_value, 3600)

        # Рисуем четыре горизонтальные линии сетки.
        painter.setPen(QPen(muted_color, 1, Qt.PenStyle.DotLine))
        for step in range(4):
            y = plot.bottom() - (plot.height() * step / 3)
            painter.drawLine(
                int(plot.left()), int(y), int(plot.right()), int(y)
            )

            minutes = int(scale_max * step / 3 / 60)
            painter.setPen(muted_color)
            painter.drawText(
                int(rect.left()), int(y - 8), 28, 16,
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"{minutes}м",
            )
            painter.setPen(QPen(muted_color, 1, Qt.PenStyle.DotLine))

        slot_width = plot.width() / max(len(values), 1)
        bar_width = min(34.0, slot_width * 0.48)

        for index, (day_label, seconds, session_count) in enumerate(values):
            center_x = plot.left() + slot_width * (index + 0.5)
            bar_height = (
                plot.height() * seconds / scale_max if seconds > 0 else 0
            )
            bar_rect = QRectF(
                center_x - bar_width / 2,
                plot.bottom() - bar_height,
                bar_width,
                max(bar_height, 2),
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(accent_color))
            painter.drawRoundedRect(bar_rect, 5, 5)

            # Над столбцом показываем количество завершённых фокус-сессий.
            painter.setPen(muted_color if session_count == 0 else text_color)
            painter.setFont(QFont("Segoe UI", 8))
            count_text = str(session_count)
            count_rect = QRectF(
                center_x - slot_width / 2,
                max(plot.top(), plot.bottom() - bar_height - 22),
                slot_width,
                18,
            )
            painter.drawText(
                count_rect,
                Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter,
                count_text,
            )

            painter.setPen(text_color)
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(
                int(center_x - slot_width / 2),
                int(plot.bottom() + 8),
                int(slot_width),
                22,
                Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                day_label,
            )

        painter.end()


def create_stat_card(
        title: str
) -> tuple[QFrame, QLabel]:
    """Создаёт небольшую карточку с названием и значением показателя."""

    card = QFrame()
    card.setObjectName("historyStatCard")

    card_layout = QVBoxLayout(card)
    card_layout.setContentsMargins(16, 12, 16, 12)
    card_layout.setSpacing(7)

    title_label = QLabel(title)
    title_label.setObjectName("historyStatTitle")
    card_layout.addWidget(title_label)

    value_label = QLabel("0")
    value_label.setObjectName("historyStatValue")
    card_layout.addWidget(value_label)

    return card, value_label



class StatisticsPage(QWidget):
    def __init__(self, history: SessionHistory, language: str, parent=None) -> None:
        """Создаёт страницу общей статистики и графика активности."""

        super().__init__(parent)
        self.history = history
        self.language = language
        self.setObjectName("statisticsPage")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 32, 36, 32)
        layout.setSpacing(18)

        self.statistics_heading = QLabel()
        self.statistics_heading.setObjectName("pageHeading")
        layout.addWidget(self.statistics_heading)

        self.statistics_description = QLabel()
        self.statistics_description.setObjectName("pageDescription")
        layout.addWidget(self.statistics_description)

        # Три показателя за всё время.
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)

        self.stats_focus_card, self.stats_focus_value = (
            create_stat_card("ФОКУС-СЕССИИ")
        )
        self.stats_time_card, self.stats_time_value = (
            create_stat_card("ВРЕМЯ ФОКУСИРОВКИ")
        )
        self.stats_average_card, self.stats_average_value = (
            create_stat_card("СРЕДНЕЕ ЗА СЕССИЮ")
        )

        # Вторичная строка показывает сравнение с предыдущими семью днями.
        self.stats_focus_detail = QLabel()
        self.stats_focus_detail.setObjectName("historyStatDetail")
        self.stats_focus_card.layout().addWidget(self.stats_focus_detail)

        self.stats_time_detail = QLabel()
        self.stats_time_detail.setObjectName("historyStatDetail")
        self.stats_time_card.layout().addWidget(self.stats_time_detail)

        self.stats_average_detail = QLabel()
        self.stats_average_detail.setObjectName("historyStatDetail")
        self.stats_average_card.layout().addWidget(self.stats_average_detail)

        cards_layout.addWidget(self.stats_focus_card)
        cards_layout.addWidget(self.stats_time_card)
        cards_layout.addWidget(self.stats_average_card)
        layout.addLayout(cards_layout)

        self.statistics_chart_title = QLabel()
        self.statistics_chart_title.setObjectName("sectionHeading")
        layout.addWidget(self.statistics_chart_title)

        self.statistics_chart_card = QFrame()
        self.statistics_chart_card.setObjectName("historyStatCard")
        chart_layout = QVBoxLayout(self.statistics_chart_card)
        chart_layout.setContentsMargins(14, 12, 14, 12)

        self.statistics_chart = DailyFocusChart()
        chart_layout.addWidget(self.statistics_chart)
        layout.addWidget(self.statistics_chart_card, 1)

        self.statistics_footer = QLabel()
        self.statistics_footer.setObjectName("historySummary")
        layout.addWidget(self.statistics_footer)

        self.retranslate()
        self.refresh()

    def retranslate(self) -> None:
        """Обновляет тексты страницы статистики на выбранном языке."""

        if self.language == "ru":
            self.statistics_heading.setText("Статистика")
            self.statistics_description.setText(
                "Твоя продуктивность на основе завершённых сессий"
            )
            self.statistics_chart_title.setText(
                "Фокусировка за последние 7 дней"
            )
            self.statistics_footer.setText(
                "Столбцы показывают время фокусировки, число над ними — "
                "завершённые сессии. Учитываются только фокус-сессии."
            )
            labels = (
                "◷  ФОКУС-СЕССИИ",
                "◉  ВСЕГО ФОКУСИРОВКИ",
                "↗  СРЕДНЕЕ ЗА СЕССИЮ",
            )
        else:
            self.statistics_heading.setText("Statistics")
            self.statistics_description.setText(
                "Your productivity based on completed sessions"
            )
            self.statistics_chart_title.setText(
                "Focus time over the last 7 days"
            )
            self.statistics_footer.setText(
                "Bars show focus time; numbers above them show completed "
                "sessions. Only focus sessions are included."
            )
            labels = (
                "◷  FOCUS SESSIONS",
                "◉  ALL-TIME FOCUS",
                "↗  AVERAGE SESSION",
            )

        for card, text in zip(
                (
                        self.stats_focus_card,
                        self.stats_time_card,
                        self.stats_average_card,
                ),
                labels,
        ):
            title = card.findChild(QLabel)
            if title is not None:
                title.setText(text)

    def refresh(self) -> None:
        """Пересчитывает показатели и обновляет график за семь дней."""

        if not hasattr(self, "statistics_chart"):
            return

        # Берём записи из той же SQLite-базы, что используется историей.
        sessions = self.history.get_sessions(limit=1_000_000)
        focus_sessions = [
            session for session in sessions
            if session["mode"] == TimerMode.FOCUS.value
        ]

        total_seconds = sum(
            int(session["duration_seconds"])
            for session in focus_sessions
        )
        focus_count = len(focus_sessions)
        average_seconds = (
            total_seconds // focus_count if focus_count else 0
        )

        # Сравниваем последние семь календарных дней с предыдущими семью.
        today = datetime.now().astimezone().date()
        current_start = today - timedelta(days=6)
        previous_start = today - timedelta(days=13)
        previous_end = current_start

        current_week_sessions = []
        previous_week_sessions = []
        for session in focus_sessions:
            session_day = datetime.fromisoformat(
                session["completed_at"]
            ).astimezone().date()
            if current_start <= session_day <= today:
                current_week_sessions.append(session)
            elif previous_start <= session_day < previous_end:
                previous_week_sessions.append(session)

        current_week_count = len(current_week_sessions)
        previous_week_count = len(previous_week_sessions)
        current_week_seconds = sum(
            int(session["duration_seconds"])
            for session in current_week_sessions
        )
        previous_week_seconds = sum(
            int(session["duration_seconds"])
            for session in previous_week_sessions
        )

        def comparison_text(current: int, previous: int) -> str:
            if previous == 0:
                if current == 0:
                    return "Нет изменений" if self.language == "ru" else "No change"
                return "Больше, чем ранее" if self.language == "ru" else "More than before"
            difference = current - previous
            percent = round(abs(difference) / previous * 100)
            if difference > 0:
                return (
                    f"↑ {percent}% к прошлой неделе"
                    if self.language == "ru"
                    else f"↑ {percent}% vs last week"
                )
            if difference < 0:
                return (
                    f"↓ {percent}% к прошлой неделе"
                    if self.language == "ru"
                    else f"↓ {percent}% vs last week"
                )
            return "Без изменений" if self.language == "ru" else "No change"

        def format_duration(seconds: int) -> str:
            total_minutes = seconds // 60
            hours, minutes = divmod(total_minutes, 60)
            if hours:
                return f"{hours} ч {minutes} мин" if self.language == "ru" else f"{hours} h {minutes} min"
            return f"{minutes} мин" if self.language == "ru" else f"{minutes} min"

        self.stats_focus_value.setText(str(focus_count))
        self.stats_time_value.setText(format_duration(total_seconds))
        self.stats_average_value.setText(format_duration(average_seconds))

        if self.language == "ru":
            self.stats_focus_detail.setText(
                comparison_text(current_week_count, previous_week_count)
            )
            self.stats_time_detail.setText(
                comparison_text(current_week_seconds, previous_week_seconds)
            )
            self.stats_average_detail.setText("За всё время")
        else:
            self.stats_focus_detail.setText(
                comparison_text(current_week_count, previous_week_count)
            )
            self.stats_time_detail.setText(
                comparison_text(current_week_seconds, previous_week_seconds)
            )
            self.stats_average_detail.setText("All time")

        # Собираем секунды фокусировки по локальным календарным датам.
        daily_totals: dict[object, int] = {}
        daily_counts: dict[object, int] = {}

        for session in focus_sessions:
            completed_at = datetime.fromisoformat(
                session["completed_at"]
            ).astimezone()
            session_day = completed_at.date()
            daily_totals[session_day] = (
                    daily_totals.get(session_day, 0)
                    + int(session["duration_seconds"])
            )
            daily_counts[session_day] = daily_counts.get(session_day, 0) + 1

        chart_values = []
        weekday_ru = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")
        weekday_en = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            label = (
                f"{weekday_ru[day.weekday()]} {day.day:02d}"
                if self.language == "ru"
                else f"{weekday_en[day.weekday()]} {day.day:02d}"
            )
            chart_values.append((
                label,
                daily_totals.get(day, 0),
                daily_counts.get(day, 0),
            ))

        self.statistics_chart.set_data(chart_values)

