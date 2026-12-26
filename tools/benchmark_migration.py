"""Measure migration from the v1.1.1 schema using disposable databases."""
import argparse
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
from time import perf_counter

from pomodoro_timer.core.history import SessionHistory


def run(rows):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "legacy.db"
        now = datetime.now().astimezone()
        dates = [(now - timedelta(days=i)).isoformat(timespec="seconds")
                 for i in range(365)]
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""
                CREATE TABLE sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL, duration_seconds INTEGER NOT NULL,
                    completed_at TEXT NOT NULL
                )
            """)
            db.executemany(
                "INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
                (("focus" if i % 2 == 0 else "short_break",
                  1500 if i % 2 == 0 else 300, dates[i % 365])
                 for i in range(rows)),
            )
        old_bytes = path.stat().st_size
        with closing(sqlite3.connect(path)) as db, db:
            start = perf_counter()
            db.execute("INSERT INTO sessions(mode,duration_seconds,completed_at) VALUES (?,?,?)",
                       ("focus", 1500, dates[0]))
            db.commit()
            old_write = (perf_counter() - start) * 1000
            db.execute("DELETE FROM sessions WHERE id = ?", (rows + 1,))
        start = perf_counter()
        history = SessionHistory(path)
        migration = (perf_counter() - start) * 1000
        new_bytes = path.stat().st_size
        expected = ((rows + 1) // 2, ((rows + 1) // 2) * 1500, rows // 2)
        assert history.summary() == expected
        with closing(sqlite3.connect(path)) as db:
            assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        reopen = []
        writes = []
        for _ in range(5):
            start = perf_counter()
            history = SessionHistory(path)
            reopen.append((perf_counter() - start) * 1000)
            start = perf_counter()
            history.add_session("focus", 1500)
            writes.append((perf_counter() - start) * 1000)
        assert history.summary() == (expected[0] + 5, expected[1] + 7500, expected[2])
        print(f"Rows: {rows}")
        print(f"Migration: {migration:.3f} ms")
        print(f"Reopen median: {median(reopen):.3f} ms")
        print(f"Database before: {old_bytes / 1048576:.3f} MiB")
        print(f"Database after: {new_bytes / 1048576:.3f} MiB")
        print(f"Legacy committed insert (single sample): {old_write:.3f} ms")
        print(f"New committed insert (median of 5): {median(writes):.3f} ms")
        print("Integrity and summary checks: OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, choices=(10000, 100000, 1000000))
    args = parser.parse_args()
    for rows in ([args.rows] if args.rows else [10000, 100000, 1000000]):
        run(rows)


if __name__ == "__main__":
    main()
