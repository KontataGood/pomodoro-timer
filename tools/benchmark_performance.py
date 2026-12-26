"""Run from repository root: python -m tools.benchmark_performance."""
import os
import argparse
import gc
import sqlite3
from contextlib import closing
import tempfile
from pathlib import Path
from datetime import datetime, timedelta
from statistics import median
from time import perf_counter, process_time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from pomodoro_timer.core.history import SessionHistory
from pomodoro_timer.ui import main_window
from pomodoro_timer.services.settings_service import SettingsService
from PySide6.QtCore import QSettings, QEventLoop, QTimer


def measure(label, operation, repeats=5):
    wall, cpu = [], []
    for _ in range(repeats):
        start, start_cpu = perf_counter(), process_time()
        operation()
        wall.append((perf_counter() - start) * 1000)
        cpu.append((process_time() - start_cpu) * 1000)
    print(f"{label}: wall={median(wall):.3f} ms, CPU={median(cpu):.3f} ms")


def wait_ms(milliseconds):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def measure_cpu_scenarios(window, seconds, repeats):
    """Measure process CPU time per wall second with a real Qt event loop."""
    scenarios = (
        ("Idle / main visible", False, True, False),
        ("Running / main visible", True, True, False),
        ("Running / mini visible", True, False, True),
        ("Running / tray only", True, False, False),
        ("Running / both visible", True, True, True),
    )
    print(f"CPU scenarios: {seconds:g}s x {repeats}, platform={QApplication.platformName()}")
    print("CPU percentage is normalized to one logical CPU (100% = one busy core).")
    for label, running, main_visible, mini_visible in scenarios:
        window.timer.pause()
        window.timer.reset()
        window.mini_timer.hide()
        window.setVisible(main_visible)
        window.mini_timer.setVisible(mini_visible)
        if running:
            window.timer.start()
        wait_ms(1500)
        samples = []
        for _ in range(repeats):
            start, start_cpu = perf_counter(), process_time()
            wait_ms(round(seconds * 1000))
            cpu = process_time() - start_cpu
            wall = perf_counter() - start
            samples.append(100 * cpu / wall)
        print(f"{label}: CPU={median(samples):.3f}% "
              f"(min={min(samples):.3f}%, max={max(samples):.3f}%)")
    window.timer.pause()
    window.mini_timer.hide()
    window.hide()


def measure_memory(window, process, cycles):
    """Observe resident memory after warmup and repeated UI operations."""
    from PySide6.QtCore import QCoreApplication, QEvent
    from pomodoro_timer.core.timer import TimerMode

    def snapshot(label):
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        gc.collect()
        info = process.memory_info()
        print(f"{label}: RSS={info.rss / 1048576:.3f} MiB", flush=True)
        return info.rss

    def exercise():
        for page in ("history", "statistics", "settings", "timer"):
            window.navigation.switch_page(page)
            wait_ms(180)
        for mode in TimerMode:
            window.timer.set_mode(mode)
            window.timer.reset()
        window.mini_timer.show()
        wait_ms(50)
        window.mini_timer.hide()
        wait_ms(50)

    window.timer.pause()
    window.show()
    wait_ms(1000)
    snapshot("Memory / visible initial")
    for _ in range(3):
        exercise()
    wait_ms(500)
    baseline = snapshot("Memory / warmed baseline")
    samples = [baseline]
    for cycle in range(1, cycles + 1):
        exercise()
        if cycle % 5 == 0 or cycle == cycles:
            wait_ms(250)
            samples.append(snapshot(f"Memory / cycle {cycle}"))
    window.mini_timer.hide()
    window.hide()
    wait_ms(1000)
    final = snapshot("Memory / hidden after cycles")
    print(f"Memory / observed peak delta: {(max(samples)-baseline)/1048576:+.3f} MiB")
    print(f"Memory / final delta: {(final-baseline)/1048576:+.3f} MiB")
    print("RSS includes native Qt allocations and allocator caches; growth alone does not prove a leak.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=10000, choices=(10000, 100000, 1000000), help="Synthetic database size")
    parser.add_argument("--memory", action="store_true", help="Measure RSS during repeated UI operations")
    parser.add_argument("--cycles", type=int, default=30, help="Number of memory stress cycles")
    parser.add_argument("--cpu", action="store_true", help="Also measure background CPU usage")
    parser.add_argument("--seconds", type=float, default=10, help="Seconds per CPU sample")
    parser.add_argument("--repeats", type=int, default=3, help="CPU samples per scenario")
    parser.add_argument("--native", action="store_true", help="Use the normal Qt desktop platform")
    args = parser.parse_args()
    if args.seconds < 1 or args.repeats < 1 or args.seconds * args.repeats > 600:
        parser.error("Use positive repeats and seconds >= 1, with <= 600 seconds per scenario")
    if not 1 <= args.cycles <= 300:
        parser.error("Use 1 to 300 memory cycles")
    process = None
    if args.memory:
        try:
            import psutil
        except ImportError:
            parser.error("Memory measurements require psutil: python -m pip install psutil")
        process = psutil.Process()
    if args.native:
        os.environ.pop("QT_QPA_PLATFORM", None)
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        history = SessionHistory(root / "history.db")
        with closing(sqlite3.connect(history.database_path)) as connection, connection:
            now = datetime.now().astimezone()
            dates = [(now - timedelta(days=i)).isoformat(timespec="seconds") for i in range(365)]
            connection.executemany(
                "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
                (("focus" if i % 2 == 0 else "short_break", 1500 if i % 2 == 0 else 300,
                  dates[i % 365]) for i in range(args.rows)),
            )
        print(f"SQLite dataset: {args.rows} rows, dates spanning 365 days")
        measure("Legacy full history read", lambda: history.get_sessions(args.rows))
        measure("SQL summary", history.summary)
        measure("SQL history (latest 100)", history.filtered_sessions)
        measure("SQL history (focus, last 7 days)", lambda: history.filtered_sessions("focus", now.date() - timedelta(days=6)))
        measure("SQL daily focus (14 days)", lambda: history.focus_by_day(now.date() - timedelta(days=13), now.date()))
        measure("Focus count", history.count_completed_focus_sessions)
        from unittest.mock import patch
        settings = SettingsService(QSettings(str(root / "settings.ini"), QSettings.Format.IniFormat))
        with patch.object(main_window, "SettingsService", return_value=settings), \
             patch.object(main_window, "SessionHistory", return_value=history), \
             patch("pomodoro_timer.ui.mini_timer.QSettings", return_value=QSettings(str(root / "mini.ini"), QSettings.Format.IniFormat)):
            start = perf_counter()
            window = main_window.MainWindow()
            print(f"MainWindow construction: {(perf_counter()-start)*1000:.3f} ms")
            try:
                if args.memory:
                    window.show()
                    wait_ms(1000)
                    print(f"Memory / visible before secondary pages: RSS={process.memory_info().rss / 1048576:.3f} MiB")
                    print(f"Memory / startup pages: {list(window.page_indices)}")
                window.ensure_page("statistics")
                window.ensure_page("history")
                measure("Statistics refresh", window.statistics_page.refresh)
                measure("History refresh", window.history_page.refresh)
                measure("Tray status (100 calls)", lambda: [window.tray._update_tray_status() for _ in range(100)])
                if args.cpu:
                    measure_cpu_scenarios(window, args.seconds, args.repeats)
                if args.memory:
                    measure_memory(window, process, args.cycles)
            finally:
                window.timer.pause()
                window.tray_icon.hide()
                window.mini_timer.close()
                window.close()
                app.processEvents()


if __name__ == "__main__":
    main()
