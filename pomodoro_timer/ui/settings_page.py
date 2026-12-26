"""Standalone settings form; application side effects remain in MainWindow."""
from __future__ import annotations

import sys
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QScrollArea, QFrame, QWidget, QVBoxLayout, QHBoxLayout,
    QFormLayout, QLabel, QComboBox, QSpinBox, QCheckBox, QPushButton)
from pomodoro_timer.services.settings_service import SettingsService
from pomodoro_timer.ui.translations import translate


class SettingsPage(QScrollArea):
    save_requested = Signal()
    preview_requested = Signal(str)

    def __init__(self, settings: SettingsService, language: str, theme: str, parent=None) -> None:
        """Создаёт встроенную страницу настроек приложения."""

        # Обёртка с прокруткой нужна для небольших экранов.
        super().__init__(parent)
        self.settings = settings
        self.language = language
        self.theme = theme
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)

        page = QWidget()
        page.setObjectName("settingsPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(36, 32, 36, 28)
        layout.setSpacing(18)

        self.settings_heading = QLabel()
        self.settings_heading.setObjectName("pageHeading")
        layout.addWidget(self.settings_heading)

        self.settings_description = QLabel()
        self.settings_description.setObjectName("pageDescription")
        layout.addWidget(self.settings_description)

        # Основная карточка содержит все доступные параметры.
        card = QFrame()
        card.setObjectName("settingsCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(22, 20, 22, 20)
        card_layout.setSpacing(18)

        # Общие параметры приложения.
        self.settings_general_heading = QLabel()
        self.settings_general_heading.setObjectName("sectionHeading")
        card_layout.addWidget(self.settings_general_heading)

        general_form = QFormLayout()
        general_form.setHorizontalSpacing(24)
        general_form.setVerticalSpacing(14)

        self.settings_language_label = QLabel()
        self.settings_language_combo = QComboBox()
        self.settings_language_combo.addItem("Русский", "ru")
        self.settings_language_combo.addItem("English", "en")
        general_form.addRow(
            self.settings_language_label, self.settings_language_combo
        )

        self.settings_theme_label = QLabel()
        self.settings_theme_combo = QComboBox()
        self.settings_theme_combo.addItem("Dark", "dark")
        self.settings_theme_combo.addItem("Light", "light")
        self.settings_theme_combo.addItem("Midnight", "midnight")
        general_form.addRow(
            self.settings_theme_label, self.settings_theme_combo
        )

        card_layout.addLayout(general_form)

        # Длительность рабочих и восстановительных интервалов.
        self.settings_timer_heading = QLabel()
        self.settings_timer_heading.setObjectName("sectionHeading")
        card_layout.addWidget(self.settings_timer_heading)

        timer_form = QFormLayout()
        timer_form.setHorizontalSpacing(24)
        timer_form.setVerticalSpacing(14)

        self.settings_focus_label = QLabel()
        self.settings_focus_spin = QSpinBox()
        self.settings_focus_spin.setRange(1, 180)
        timer_form.addRow(self.settings_focus_label, self.settings_focus_spin)

        self.settings_short_break_label = QLabel()
        self.settings_short_break_spin = QSpinBox()
        self.settings_short_break_spin.setRange(1, 60)
        timer_form.addRow(
            self.settings_short_break_label, self.settings_short_break_spin
        )

        self.settings_long_break_label = QLabel()
        self.settings_long_break_spin = QSpinBox()
        self.settings_long_break_spin.setRange(1, 120)
        timer_form.addRow(
            self.settings_long_break_label, self.settings_long_break_spin
        )

        self.settings_sessions_label = QLabel()
        self.settings_sessions_spin = QSpinBox()
        self.settings_sessions_spin.setRange(1, 12)
        timer_form.addRow(
            self.settings_sessions_label, self.settings_sessions_spin
        )

        card_layout.addLayout(timer_form)

        # Поведение приложения, уведомления и хранение истории.
        self.settings_behavior_heading = QLabel()
        self.settings_behavior_heading.setObjectName("sectionHeading")
        card_layout.addWidget(self.settings_behavior_heading)

        behavior_form = QFormLayout()
        behavior_form.setHorizontalSpacing(24)
        behavior_form.setVerticalSpacing(14)

        self.settings_retention_label = QLabel()
        self.settings_retention_combo = QComboBox()
        self.settings_retention_combo.addItem("", 0)
        self.settings_retention_combo.addItem("", 30)
        self.settings_retention_combo.addItem("", 90)
        self.settings_retention_combo.addItem("", 180)
        behavior_form.addRow(
            self.settings_retention_label, self.settings_retention_combo
        )

        self.settings_snap_checkbox = QCheckBox()
        behavior_form.addRow(self.settings_snap_checkbox)

        self.settings_sound_checkbox = QCheckBox()
        behavior_form.addRow(self.settings_sound_checkbox)

        self.settings_sound_type_label = QLabel()
        sound_choice_row = QHBoxLayout()
        sound_choice_row.setContentsMargins(0, 0, 0, 0)
        sound_choice_row.setSpacing(10)

        self.settings_sound_combo = QComboBox()
        self.settings_sound_combo.addItem("", "classic")
        self.settings_sound_combo.addItem("", "soft")
        self.settings_sound_combo.addItem("", "digital")
        self.settings_sound_combo.setMinimumHeight(38)
        sound_choice_row.addWidget(self.settings_sound_combo, 1)

        self.settings_sound_preview_button = QPushButton()
        self.settings_sound_preview_button.setObjectName("secondaryButton")
        self.settings_sound_preview_button.setMinimumHeight(38)
        self.settings_sound_preview_button.setMinimumWidth(104)
        self.settings_sound_preview_button.clicked.connect(
            lambda: self.preview_requested.emit(self.settings_sound_combo.currentData())
        )
        sound_choice_row.addWidget(self.settings_sound_preview_button)

        sound_choice_widget = QWidget()
        sound_choice_widget.setObjectName("soundChoiceWidget")
        sound_choice_widget.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground, True
        )
        sound_choice_widget.setAutoFillBackground(False)
        sound_choice_widget.setStyleSheet(
            "QWidget#soundChoiceWidget {"
            " background: transparent;"
            " border: none;"
            " padding: 0px;"
            "}"
        )
        sound_choice_widget.setLayout(sound_choice_row)
        behavior_form.addRow(
            self.settings_sound_type_label, sound_choice_widget
        )

        self.settings_notifications_checkbox = QCheckBox()
        behavior_form.addRow(self.settings_notifications_checkbox)

        self.settings_autostart_checkbox = QCheckBox()
        self.settings_autostart_checkbox.setEnabled(
            sys.platform in ("win32", "darwin")
        )
        behavior_form.addRow(self.settings_autostart_checkbox)

        card_layout.addLayout(behavior_form)
        layout.addWidget(card)

        # Кнопки сохранения и отмены несохранённых изменений.
        buttons = QHBoxLayout()
        buttons.addStretch(1)

        self.settings_cancel_button = QPushButton()
        self.settings_cancel_button.setObjectName("secondaryButton")
        self.settings_cancel_button.clicked.connect(
            self.reload
        )
        buttons.addWidget(self.settings_cancel_button)

        self.settings_save_button = QPushButton()
        self.settings_save_button.setObjectName("primaryButton")
        self.settings_save_button.clicked.connect(
            self.save_requested.emit
        )
        buttons.addWidget(self.settings_save_button)

        layout.addLayout(buttons)
        layout.addStretch(1)

        self.setWidget(page)

        self.reload()
        self.retranslate()

    def reload(self) -> None:
        """Возвращает элементы страницы к сохранённым настройкам."""

        if not hasattr(self, "settings_language_combo"):
            return

        # Читаем актуальные значения из QSettings.
        language = self.settings.get("language", self.language)
        theme = self.settings.get("theme", self.theme)

        self.settings_language_combo.setCurrentIndex(
            max(0, self.settings_language_combo.findData(language))
        )
        self.settings_theme_combo.setCurrentIndex(
            max(0, self.settings_theme_combo.findData(theme))
        )

        self.settings_focus_spin.setValue(
            self.settings.get("focus_minutes")
        )
        self.settings_short_break_spin.setValue(
            self.settings.get("short_break_minutes")
        )
        self.settings_long_break_spin.setValue(
            self.settings.get("long_break_minutes")
        )
        self.settings_sessions_spin.setValue(
            self.settings.get("sessions_before_long_break")
        )

        retention = self.settings.get("history_retention_days")
        self.settings_retention_combo.setCurrentIndex(
            max(0, self.settings_retention_combo.findData(retention))
        )

        self.settings_snap_checkbox.setChecked(
            self.settings.get("snap_to_edges")
        )
        self.settings_sound_checkbox.setChecked(
            self.settings.get("sound_enabled")
        )
        sound_name = self.settings.get("completion_sound")
        sound_index = self.settings_sound_combo.findData(sound_name)
        self.settings_sound_combo.setCurrentIndex(
            sound_index if sound_index >= 0 else 0
        )
        self.settings_notifications_checkbox.setChecked(
            self.settings.get("notifications_enabled")
        )
        self.settings_autostart_checkbox.setChecked(
            self.settings.get("autostart_enabled")
        )

    def retranslate(self) -> None:
        """Обновляет подписи страницы настроек на выбранном языке."""

        if not hasattr(self, "settings_heading"):
            return

        is_ru = self.language == "ru"

        self.settings_heading.setText(
            translate(self.language, "settings")
        )
        self.settings_description.setText(
            "Параметры таймера и поведения приложения"
            if is_ru
            else "Configure your timer and app behavior"
        )
        self.settings_general_heading.setText(
            "Общие" if is_ru else "General"
        )
        self.settings_timer_heading.setText(
            "Интервалы Pomodoro" if is_ru else "Pomodoro intervals"
        )
        self.settings_behavior_heading.setText(
            "Поведение и уведомления" if is_ru else "Behavior and notifications"
        )

        # Обновляем подписи полей формы.
        self.settings_language_label.setText(
            translate(self.language, "language")
        )
        self.settings_theme_label.setText(
            translate(self.language, "theme")
        )
        self.settings_focus_label.setText(
            translate(self.language, "focus_duration")
        )
        self.settings_short_break_label.setText(
            translate(self.language, "short_break_duration")
        )
        self.settings_long_break_label.setText(
            translate(self.language, "long_break_duration")
        )
        self.settings_sessions_label.setText(
            translate(self.language, "sessions_before_long_break")
        )
        self.settings_retention_label.setText(
            translate(self.language, "history_retention")
        )

        self.settings_retention_combo.setItemText(
            0, translate(self.language, "retention_unlimited")
        )
        self.settings_retention_combo.setItemText(
            1, translate(self.language, "retention_30_days")
        )
        self.settings_retention_combo.setItemText(
            2, translate(self.language, "retention_90_days")
        )
        self.settings_retention_combo.setItemText(
            3, translate(self.language, "retention_180_days")
        )

        self.settings_snap_checkbox.setText(
            translate(self.language, "snap_to_edges")
        )
        self.settings_sound_checkbox.setText(
            translate(self.language, "sound_enabled")
        )
        self.settings_sound_type_label.setText(
            translate(self.language, "completion_sound")
        )
        self.settings_sound_combo.setItemText(
            0, translate(self.language, "sound_classic")
        )
        self.settings_sound_combo.setItemText(
            1, translate(self.language, "sound_soft")
        )
        self.settings_sound_combo.setItemText(
            2, translate(self.language, "sound_digital")
        )
        self.settings_sound_preview_button.setText(
            translate(self.language, "sound_preview")
        )
        self.settings_notifications_checkbox.setText(
            translate(self.language, "notifications_enabled")
        )
        self.settings_autostart_checkbox.setText(
            "Запускать вместе с системой"
            if is_ru
            else "Start with system"
        )
        self.settings_save_button.setText(
            translate(self.language, "save")
        )
        self.settings_cancel_button.setText(
            translate(self.language, "cancel")
        )

        suffix = " мин" if is_ru else " min"
        self.settings_focus_spin.setSuffix(suffix)
        self.settings_short_break_spin.setSuffix(suffix)
        self.settings_long_break_spin.setSuffix(suffix)

    def selected_values(self) -> dict:
        # Получаем выбранные значения из элементов управления.
        new_language = self.settings_language_combo.currentData()
        new_theme = self.settings_theme_combo.currentData()

        new_timer_settings = {
            "focus_minutes": self.settings_focus_spin.value(),
            "short_break_minutes": self.settings_short_break_spin.value(),
            "long_break_minutes": self.settings_long_break_spin.value(),
            "sessions_before_long_break": self.settings_sessions_spin.value(),
        }

        new_retention_days = int(
            self.settings_retention_combo.currentData()
        )
        new_snap_to_edges = self.settings_snap_checkbox.isChecked()
        new_sound_enabled = self.settings_sound_checkbox.isChecked()
        new_completion_sound = self.settings_sound_combo.currentData()
        new_notifications_enabled = (
            self.settings_notifications_checkbox.isChecked()
        )
        new_autostart_enabled = self.settings_autostart_checkbox.isChecked()

        return {
            "language": new_language,
            "theme": new_theme,
            "timer_settings": new_timer_settings,
            "retention_days": new_retention_days,
            "snap_to_edges": new_snap_to_edges,
            "sound_enabled": new_sound_enabled,
            "completion_sound": new_completion_sound,
            "notifications_enabled": new_notifications_enabled,
            "autostart_enabled": new_autostart_enabled,
        }
