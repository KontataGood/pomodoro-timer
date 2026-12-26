"""Main window theme palettes and Qt stylesheets."""

def build_stylesheet(theme: str) -> str:
    """Формирует CSS-стили для выбранной темы оформления."""
    # Для каждой темы задаём палитру; ниже эти значения подставляются в QSS.
    themes = {
        "dark": {
            "background": "#10131B",
            "text": "#F3F4F6",
            "card": "#1A2030",
            "border": "#30394D",
            "muted": "#989EAC",
            "badge": "#242C3D",
            "badge_text": "#B7BBC6",
            "button": "#293247",
            "button_hover": "#35415B",
            "button_text": "#E1E4EA",
            "mode_text": "#A7ADBA",
            "active_bg": "#3A292F",
            "active_border": "#C45E65",
            "accent": "#FF786F",
            "accent_hover": "#FF9288",
            "accent_text": "#171719",
            "active_text": "#FF8A84",
            "footer": "#666D7B",
        },
        "light": {
            "background": "#EEF1F7",
            "text": "#252936",
            "card": "#FCFDFF",
            "border": "#DCE2ED",
            "muted": "#747B8B",
            "badge": "#E6EBF4",
            "badge_text": "#596174",
            "button": "#E7ECF5",
            "button_hover": "#D8E0EF",
            "button_text": "#343A49",
            "mode_text": "#626A7B",
            "active_bg": "#FFE9E6",
            "active_border": "#E77B75",
            "accent": "#E76560",
            "accent_hover": "#D95752",
            "accent_text": "#FFFFFF",
            "active_text": "#C94F4A",
            "footer": "#858B99",
        },
        "midnight": {
            "background": "#0B1020",
            "text": "#F0F0FF",
            "card": "#141D38",
            "border": "#2D3B66",
            "muted": "#929BC0",
            "badge": "#1D2A4B",
            "badge_text": "#B5BDE0",
            "button": "#243154",
            "button_hover": "#30416D",
            "button_text": "#E0E5FF",
            "mode_text": "#A8A5FF",
            "active_bg": "#30295B",
            "active_border": "#8F82FF",
            "accent": "#9B8CFF",
            "accent_hover": "#B5AAFF",
            "accent_text": "#111020",
            "active_text": "#C0B5FF",
            "footer": "#747DA4",
        },
    }

    # Если тема неизвестна, используем тёмную палитру по умолчанию.
    c = themes.get(theme, themes["dark"])

    return f"""
    QMainWindow, QWidget {{
        background: {c["background"]};
        color: {c["text"]};
        font-family: Inter, "Segoe UI", Arial, sans-serif;
        font-size: 13px;
    }}
    QLabel#brand {{
        color: {c["text"]};
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
    }}
    QLabel#sessionBadge {{
        background: {c["badge"]};
        color: {c["badge_text"]};
        border: 1px solid {c["border"]};
        border-radius: 11px;
        padding: 7px 10px;
        font-size: 10px;
        font-weight: 700;
    }}
    QLabel#modeLabel {{
        color: {c["accent"]};
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 3px;
    }}
    QFrame#timerCard {{
        background: {c["card"]};
        border: 1px solid {c["border"]};
        border-radius: 26px;
    }}
    QLabel#cycleLabel {{
        color: {c["muted"]};
        font-size: 11px;
        font-weight: 600;
        padding-top: 2px;
    }}
    QProgressBar#cycleProgress {{
        background: {c["badge"]};
        border: none;
        border-radius: 3px;
    }}
    QProgressBar#cycleProgress::chunk {{
        background: {c["accent"]};
        border-radius: 3px;
    }}
    QLabel#timeLabel {{
        color: {c["text"]};
        font-size: 78px;
        font-weight: 850;
        padding: 5px 0 9px 0;
    }}
    QLabel#statusLabel {{
        color: {c["muted"]};
        font-size: 12px;
    }}
    QPushButton {{
        border: 1px solid transparent;
        border-radius: 12px;
        padding: 10px 12px;
        font-weight: 650;
    }}
    QPushButton:focus {{
        border: 1px solid {c["active_border"]};
    }}
    QPushButton#modeButton {{
        background: transparent;
        border: 1px solid {c["border"]};
        color: {c["mode_text"]};
        border-radius: 16px;
        padding: 11px 16px;
        min-height: 20px;
    }}
    QPushButton#modeButton:hover {{
        background: {c["button_hover"]};
        border-color: {c["active_border"]};
    }}
    QPushButton#modeButton[active="true"] {{
        background: {c["active_bg"]};
        border: 2px solid {c["active_border"]};
        color: {c["active_text"]};
        font-weight: 800;
    }}
    QPushButton#primaryButton {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {c["accent_hover"]}, stop:1 {c["accent"]});
        color: {c["accent_text"]};
        font-size: 14px;
        font-weight: 800;
        border-radius: 14px;
        padding: 12px 18px;
    }}
    QPushButton#primaryButton:hover {{
        background: {c["accent_hover"]};
    }}
    QPushButton#primaryButton:pressed {{
        background: {c["accent"]};
        border: 2px solid {c["active_border"]};
        padding-top: 2px;
    }}
    QPushButton#secondaryButton {{
        background: {c["button"]};
        border: 1px solid {c["border"]};
        color: {c["button_text"]};
        border-radius: 13px;
    }}
    QPushButton#secondaryButton:hover {{
        background: {c["button_hover"]};
    }}
    QPushButton#secondaryButton:pressed {{
        background: {c["button"]};
        border: 2px solid {c["active_border"]};
    }}
    QPushButton#modeButton:pressed {{
        background: {c["active_bg"]};
        border: 2px solid {c["active_border"]};
    }}
    QLabel#footer {{
        color: {c["footer"]};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 2px;
    }}
    QLabel#pageHeading {{
        color: {c["text"]};
        font-size: 28px;
        font-weight: 700;
    }}
    QLabel#pageDescription {{
        color: {c["muted"]};
        font-size: 13px;
    }}
    QLabel#historySummary {{
        color: {c["muted"]};
        font-size: 12px;
        padding: 4px 0;
    }}
    QFrame#historyStatCard {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {c["card"]}, stop:1 {c["badge"]});
        border: 1px solid {c["border"]};
        border-radius: 17px;
    }}
    QFrame#settingsCard {{
        background: {c["card"]};
        border: 1px solid {c["border"]};
        border-radius: 18px;
    }}
    QWidget#settingsPage {{
        background: {c["background"]};
    }}
    QFrame#settingsCard QLabel {{
        background: transparent;
    }}
    /* Подписи должны оставаться прозрачными на фоне страницы. */
    QLabel {{
        background: transparent;
        color: {c["text"]};
    }}
    QLabel#sectionHeading {{
        background: transparent;
        color: {c["text"]};
        font-size: 17px;
        font-weight: 700;
        padding: 3px 0;
        border: none;
    }}
    QComboBox#historyFilter {{
        min-width: 150px;
        padding: 8px 12px;
        border: 1px solid {c["border"]};
        border-radius: 10px;
        background: {c["card"]};
        color: {c["text"]};
    }}
    QComboBox#historyFilter:hover {{
        border-color: {c["active_border"]};
    }}
    QComboBox, QSpinBox {{
        background: {c["badge"]};
        color: {c["text"]};
        border: 1px solid {c["border"]};
        border-radius: 8px;
        padding: 7px 10px;
        min-width: 120px;
        min-height: 22px;
        selection-background-color: {c["active_bg"]};
    }}
    QComboBox:hover, QSpinBox:hover {{
        border-color: {c["active_border"]};
    }}
    QComboBox:focus, QSpinBox:focus {{
        border-color: {c["accent"]};
    }}
    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 28px;
        border: none;
        border-left: 1px solid {c["border"]};
        border-top-right-radius: 8px;
        border-bottom-right-radius: 8px;
        background: {c["button"]};
    }}
    QComboBox QAbstractItemView {{
        background: {c["card"]};
        color: {c["text"]};
        border: 1px solid {c["border"]};
        selection-background-color: {c["active_bg"]};
        selection-color: {c["text"]};
        outline: none;
        padding: 4px;
    }}
    QSpinBox::up-button, QSpinBox::down-button {{
        subcontrol-origin: border;
        subcontrol-position: right;
        width: 22px;
        border: none;
        background: {c["button"]};
    }}
    QSpinBox::up-button {{
        subcontrol-position: top right;
        border-top-right-radius: 7px;
    }}
    QSpinBox::down-button {{
        subcontrol-position: bottom right;
        border-bottom-right-radius: 7px;
    }}
    QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
        background: {c["button_hover"]};
    }}
    QCheckBox {{
        background: transparent;
        color: {c["text"]};
        spacing: 9px;
        padding: 2px 0;
    }}
    QCheckBox::indicator {{
        width: 17px;
        height: 17px;
        border: 1px solid {c["border"]};
        border-radius: 5px;
        background: {c["badge"]};
    }}
    QCheckBox::indicator:checked {{
        background: {c["accent"]};
        border-color: {c["accent"]};
    }}
    QCheckBox::indicator:hover {{
        border-color: {c["active_border"]};
    }}
    QLabel#historyStatTitle {{
        color: {c["muted"]};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
    }}
    QLabel#historyStatValue {{
        color: {c["text"]};
        font-size: 22px;
        font-weight: 700;
    }}
    QLabel#historyStatDetail {{
        color: {c["muted"]};
        font-size: 10px;
        font-weight: 500;
    }}
    QTableWidget#historyTable {{
        background: {c["card"]};
        color: {c["text"]};
        border: 1px solid {c["border"]};
        border-radius: 12px;
        gridline-color: {c["border"]};
        selection-background-color: {c["active_bg"]};
        selection-color: {c["text"]};
    }}
    QTableWidget#historyTable::item {{
        padding: 10px;
        border: none;
    }}
    QHeaderView::section {{
        background: {c["card"]};
        color: {c["muted"]};
        border: none;
        border-bottom: 1px solid {c["border"]};
        padding: 11px;
        font-weight: 700;
    }}
            /* Боковая панель навигации. */
    QFrame#sidebar {{
        background: {c["background"]};
        border-right: 1px solid {c["border"]};
    }}

    /* Кнопка раскрытия боковой панели. */
    QPushButton#sidebarToggle {{
        background: {c["card"]};
        color: {c["text"]};
        font-size: 23px;
        border: 1px solid {c["border"]};
        border-radius: 14px;
    }}

    QPushButton#sidebarToggle:hover {{
        background: {c["button_hover"]};
    }}

    /* Контейнеры пунктов навигации. */
    QFrame#sidebarItem {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 16px;
        margin: 2px 0;
    }}

    /* Активный пункт — единая плашка для иконки и текста. */
    QFrame#sidebarItem[active="true"] {{
        background: {c["card"]};
        border: 1px solid {c["border"]};
        border-left: 3px solid {c["accent"]};
        border-radius: 14px;
    }}

    /* Кнопки с иконками. */
    QPushButton#sidebarButton {{
        background: transparent;
        color: {c["muted"]};
        font-size: 23px;
        border: none;
        border-radius: 13px;
        padding: 0;
    }}

    QPushButton#sidebarButton:hover {{
    color: {c["text"]};
    }}

    /* Иконка активного раздела. */
    QFrame#sidebarItem[active="true"] QPushButton#sidebarButton {{
        color: {c["accent"]};
    }}

    /* Подписи разделов. */
    QPushButton#sidebarLabel {{
        color: {c["text"]};
        font-size: 13px;
        font-weight: 650;
        padding: 8px 4px;
        text-align: left;
    }}

    QFrame#sidebarItem[active="true"] QLabel#sidebarLabel {{
        color: {c["accent"]};
    }}
    """
