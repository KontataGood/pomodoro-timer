"""Run from repository root: python -m tools.benchmark_performance."""
import os
import sqlite3
from contextlib import closing
import tempfile
from pathlib import Path
from statistics import median
from time import perf_counter, process_time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.ui import main_window
from pomodoro_timer.services.settings_service import SettingsService
from PySide6.QtCore import QSettings


def measure(label, operation, repeats=5):
    wall, cpu = [], []
    for _ in range(repeats):
        start, start_cpu = perf_counter(), process_time()
        operation()
        wall.append((perf_counter() - start) * 1000)
        cpu.append((process_time() - start_cpu) * 1000)
    print(f"{label}: wall={median(wall):.3f} ms, CPU={median(cpu):.3f} ms")


def main():
    app = QApplication.instance() or QApplication([])
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        history = SessionHistory(root / "history.db")
        with closing(sqlite3.connect(history.database_path)) as connection, connection:
            connection.executemany(
                "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
                [("focus" if i % 2 == 0 else "short_break", 1500 if i % 2 == 0 else 300,
                  "2026-01-01T12:00:00+00:00") for i in range(10000)],
            )
        measure("History read (10000 rows)", lambda: history.get_sessions(1000000))
        measure("Focus count", history.count_completed_focus_sessions)
        from unittest.mock import patch
        settings = SettingsService(QSettings(str(root / "settings.ini"), QSettings.Format.IniFormat))
        with patch.object(main_window, "SettingsService", return_value=settings), \
             patch.object(main_window, "SessionHistory", return_value=history):
            start = perf_counter()
            window = main_window.MainWindow()
            print(f"MainWindow construction: {(perf_counter()-start)*1000:.3f} ms")
            try:
                measure("Statistics refresh", window.statistics_page.refresh)
                measure("History refresh", window.history_page.refresh)
                measure("Tray status (100 calls)", lambda: [window.tray._update_tray_status() for _ in range(100)])
            finally:
                window.tray_icon.hide()
                window.mini_timer.close()
                window.close()
                app.processEvents()


if __name__ == "__main__":
    main()
