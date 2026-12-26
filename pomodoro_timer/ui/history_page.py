"""Standalone session history page."""
from __future__ import annotations

from datetime import datetime, timedelta
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QMessageBox)
from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.core.timer import TimerMode
from pomodoro_timer.ui.statistics_page import create_stat_card
from pomodoro_timer.ui.translations import translate


class HistoryPage(QWidget):
    history_cleared = Signal()

    def __init__(self, history: SessionHistory, language: str, parent=None) -> None:
        """Создаёт встроенную страницу со списком завершённых сессий."""

        # Создаём корневой виджет и компоновку страницы.
        super().__init__(parent)
        self.history = history
        self.language = language
        self.setObjectName("historyPage")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 32, 36, 32)
        layout.setSpacing(18)

        # Заголовок и пояснение страницы.
        self.history_heading = QLabel()
        self.history_heading.setObjectName("pageHeading")
        layout.addWidget(self.history_heading)

        self.history_description = QLabel()
        self.history_description.setObjectName("pageDescription")
        layout.addWidget(self.history_description)

        # Карточки со сводной статистикой по всей истории.
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)

        self.history_focus_card, self.history_focus_value = (
            create_stat_card("ФОКУС-СЕССИИ")
        )
        self.history_time_card, self.history_time_value = (
            create_stat_card("ВРЕМЯ ФОКУСИРОВКИ")
        )
        self.history_breaks_card, self.history_breaks_value = (
            create_stat_card("ПЕРЕРЫВЫ")
        )

        stats_layout.addWidget(self.history_focus_card)
        stats_layout.addWidget(self.history_time_card)
        stats_layout.addWidget(self.history_breaks_card)
        layout.addLayout(stats_layout)

        # Фильтры истории: тип сессии и период.
        filters_layout = QHBoxLayout()
        filters_layout.setSpacing(10)

        self.history_type_filter = QComboBox()
        self.history_type_filter.setObjectName("historyFilter")
        self.history_type_filter.addItem("Все типы", "all")
        self.history_type_filter.addItem("Фокус", TimerMode.FOCUS.value)
        self.history_type_filter.addItem(
            "Короткий перерыв", TimerMode.SHORT_BREAK.value
        )
        self.history_type_filter.addItem(
            "Длинный перерыв", TimerMode.LONG_BREAK.value
        )
        self.history_type_filter.currentIndexChanged.connect(
            lambda _index: self.refresh()
        )
        filters_layout.addWidget(self.history_type_filter)

        self.history_period_filter = QComboBox()
        self.history_period_filter.setObjectName("historyFilter")
        self.history_period_filter.addItem("За всё время", "all")
        self.history_period_filter.addItem("Последние 7 дней", "7")
        self.history_period_filter.addItem("Последние 30 дней", "30")
        self.history_period_filter.currentIndexChanged.connect(
            lambda _index: self.refresh()
        )
        filters_layout.addWidget(self.history_period_filter)
        filters_layout.addStretch(1)
        layout.addLayout(filters_layout)

        # Подпись с количеством записей, показанных в таблице.
        self.history_summary = QLabel()
        self.history_summary.setObjectName("historySummary")
        layout.addWidget(self.history_summary)

        # Таблица: дата, тип сессии и продолжительность.
        self.history_table = QTableWidget(0, 3)
        self.history_table.setObjectName("historyTable")
        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.history_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.history_table.setAlternatingRowColors(False)
        layout.addWidget(self.history_table, 1)

        # Нижняя панель действий.
        actions = QHBoxLayout()
        actions.addStretch(1)

        self.history_clear_button = QPushButton()
        self.history_clear_button.setObjectName("secondaryButton")
        self.history_clear_button.clicked.connect(self.clear_history)
        actions.addWidget(self.history_clear_button)

        layout.addLayout(actions)

        # Регистрируем страницу в общем стеке навигации.

        # Первичное заполнение таблицы и перевод подписей.
        self.refresh()

    def refresh(self) -> None:
        """Заново загружает записи из SQLite и обновляет таблицу."""

        if not hasattr(self, "history_table"):
            return

        # Заголовки столбцов берём из существующего словаря переводов.
        self.history_table.setHorizontalHeaderLabels(
            [
                translate(self.language, "history_date"),
                translate(self.language, "history_type"),
                translate(self.language, "history_duration"),
            ]
        )

        # Загружаем историю для точной статистики.
        # В таблице по-прежнему показываем только 100 последних записей.
        all_sessions = self.history.get_sessions(limit=1_000_000)

        # Применяем выбранные фильтры только к таблице, не к общей статистике.
        selected_type = self.history_type_filter.currentData()
        selected_period = self.history_period_filter.currentData()
        filtered_sessions = all_sessions

        if selected_type != "all":
            filtered_sessions = [
                session for session in filtered_sessions
                if session["mode"] == selected_type
            ]

        if selected_period != "all":
            days = int(selected_period)
            period_start = (
                    datetime.now().astimezone().date()
                    - timedelta(days=days - 1)
            )
            filtered_sessions = [
                session for session in filtered_sessions
                if datetime.fromisoformat(
                    session["completed_at"]
                ).astimezone().date() >= period_start
            ]

        sessions = filtered_sessions[:100]

        focus_sessions = [
            session for session in all_sessions
            if session["mode"] == TimerMode.FOCUS.value
        ]
        break_sessions = len(all_sessions) - len(focus_sessions)
        focus_seconds = sum(
            int(session["duration_seconds"])
            for session in focus_sessions
        )

        # Обновляем три карточки по всем сохранённым записям.
        self.history_focus_value.setText(str(len(focus_sessions)))

        total_minutes = focus_seconds // 60
        hours, minutes = divmod(total_minutes, 60)
        if hours:
            focus_time_text = f"{hours} ч {minutes} мин"
        else:
            focus_time_text = f"{minutes} мин"
        self.history_time_value.setText(focus_time_text)

        self.history_breaks_value.setText(str(break_sessions))

        self.history_table.setRowCount(len(sessions))

        # Подписи режимов совпадают с теми, что использует старое окно истории.
        mode_names = {
            TimerMode.FOCUS.value: translate(self.language, "focus"),
            TimerMode.SHORT_BREAK.value: translate(
                self.language, "short_break"
            ),
            TimerMode.LONG_BREAK.value: translate(
                self.language, "long_break"
            ),
        }

        # Заполняем таблицу от новых записей к старым.
        for row, session in enumerate(sessions):
            completed_at = datetime.fromisoformat(session["completed_at"])
            date_text = completed_at.astimezone().strftime(
                "%d.%m.%Y, %H:%M"
            )

            duration = int(session["duration_seconds"])
            minutes, seconds = divmod(duration, 60)
            duration_text = (
                f"{minutes} min"
                if seconds == 0
                else f"{minutes} min {seconds} sec"
            )

            values = (
                date_text,
                mode_names.get(session["mode"], session["mode"]),
                duration_text,
            )

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.history_table.setItem(row, column, item)

        # Показываем число всех записей и сколько из них выведено в таблицу.
        if sessions:
            if self.language == "ru":
                self.history_summary.setText(
                    f"Записей по фильтру: {len(filtered_sessions)}"
                    + (f" · показаны последние {len(sessions)}"
                       if len(filtered_sessions) > len(sessions) else "")
                )
            else:
                self.history_summary.setText(
                    f"Sessions matching filters: {len(filtered_sessions)}"
                    + (f" · showing latest {len(sessions)}"
                       if len(filtered_sessions) > len(sessions) else "")
                )
            self.history_table.setVisible(True)
        else:
            self.history_summary.setText(
                translate(self.language, "history_empty")
            )
            self.history_table.setVisible(False)

        self.history_heading.setText(
            translate(self.language, "history")
        )
        if self.language == "ru":
            self.history_focus_card.findChild(QLabel).setText("ФОКУС-СЕССИИ")
            self.history_time_card.findChild(QLabel).setText(
                "ВРЕМЯ ФОКУСИРОВКИ"
            )
            self.history_breaks_card.findChild(QLabel).setText("ПЕРЕРЫВЫ")
        else:
            self.history_focus_card.findChild(QLabel).setText("FOCUS SESSIONS")
            self.history_time_card.findChild(QLabel).setText("FOCUS TIME")
            self.history_breaks_card.findChild(QLabel).setText("BREAKS")
        self.history_description.setText(
            translate(self.language, "history_description")
            if self.language == "en"
            else "Завершённые фокус-сессии и перерывы"
        )
        self.history_clear_button.setText(
            translate(self.language, "clear_history")
        )

        if self.language == "ru":
            type_labels = [
                "Все типы", "Фокус", "Короткий перерыв", "Длинный перерыв"
            ]
            period_labels = [
                "За всё время", "Последние 7 дней", "Последние 30 дней"
            ]
        else:
            type_labels = [
                "All types", "Focus", "Short break", "Long break"
            ]
            period_labels = ["All time", "Last 7 days", "Last 30 days"]

        for index, label in enumerate(type_labels):
            self.history_type_filter.setItemText(index, label)
        for index, label in enumerate(period_labels):
            self.history_period_filter.setItemText(index, label)

        self.history_clear_button.setEnabled(bool(all_sessions))

    def clear_history(self) -> None:
        """Очищает историю после подтверждения пользователя."""

        answer = QMessageBox.question(
            self,
            translate(self.language, "clear_history"),
            translate(self.language, "confirm_clear_history"),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        # Удаляем записи из той же базы, которую использует таймер.
        self.history.clear_history()
        self.refresh()
        self.history_cleared.emit()

