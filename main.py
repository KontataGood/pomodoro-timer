
import sys
import os
from time import perf_counter

_START = perf_counter()
import ctypes

from pomodoro_timer.version import APP_VERSION

from PySide6.QtWidgets import QApplication

from pomodoro_timer.ui.main_window import MainWindow


def main() -> int:
    """Создаёт приложение и запускает главное окно."""

    # Задаём Windows идентификатор приложения ДО создания QApplication.
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "KontataGood.PomodoroTimer"
        )

    # Создаём приложение Qt.
    app = QApplication(sys.argv)

    # Задаём имя приложения и организации.
    app.setApplicationName("Pomodoro Timer")
    app.setApplicationVersion(APP_VERSION)
    app.setApplicationDisplayName("Pomodoro Timer")
    app.setOrganizationName("PomodoroTimer")

    # Используем единый стиль Qt.
    app.setStyle("Fusion")

    # Создаём и отображаем главное окно.
    probe_path = os.environ.get("POMODORO_STARTUP_PROBE")
    if probe_path:
        from pathlib import Path
        from PySide6.QtCore import QSettings
        from pomodoro_timer.services.settings_service import SettingsService
        from pomodoro_timer.core.history import SessionHistory
        from pomodoro_timer.ui import main_window, mini_timer

        root = Path(probe_path).resolve().parent
        main_window.SettingsService = lambda: SettingsService(
            QSettings(str(root / "settings.ini"), QSettings.Format.IniFormat)
        )
        main_window.SessionHistory = lambda _path: SessionHistory(root / "history.db")
        mini_timer.QSettings = lambda *args: QSettings(
            str(root / "mini.ini"), QSettings.Format.IniFormat
        )

    window = MainWindow()
    window.show()

    # Optional isolated startup probe, also supported by windowed EXE builds.
    if probe_path:
        import json
        from pathlib import Path
        from PySide6.QtCore import QTimer

        def report_ready():
            Path(probe_path).write_text(json.dumps({
                "python_to_event_loop_ms": (perf_counter() - _START) * 1000,
                "multimedia_loaded": "PySide6.QtMultimedia" in sys.modules,
                "pages": list(window.page_indices),
            }), encoding="utf-8")
            window.timer.pause()
            window.tray_icon.hide()
            window.mini_timer.hide()
            app.quit()

        QTimer.singleShot(0, report_ready)

    # Запускаем цикл обработки событий.
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
