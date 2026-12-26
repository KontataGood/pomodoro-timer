from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path


class SessionHistory:
    """Хранит историю завершённых сессий Pomodoro в базе SQLite."""

    def __init__(self, database_path: str | Path) -> None:
        """Подготавливает путь к базе и создаёт таблицу при необходимости."""

        # Преобразуем переданный путь в объект Path.
        self.database_path = Path(database_path)

        # Создаём родительские каталоги, если они ещё не существуют.
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

        # Убеждаемся, что таблица для хранения сессий существует.
        self._initialize_database()

    @contextmanager
    def _connect(self):
        """Открывает соединение с базой данных SQLite."""

        connection = sqlite3.connect(self.database_path)

        # Позволяет обращаться к столбцам результата по их именам.
        connection.row_factory = sqlite3.Row

        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize_database(self) -> None:
        """Создаёт таблицу sessions, если её ещё нет."""

        # Контекстный менеджер управляет транзакцией соединения.
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    completed_at TEXT NOT NULL
                )
                """
            )

            connection.execute(
                "CREATE INDEX IF NOT EXISTS sessions_mode_id ON sessions(mode, id)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS sessions_mode_time ON sessions(mode, julianday(completed_at))"
            )

    def summary(self) -> tuple[int, int, int]:
        """Return focus count, focus seconds and non-focus count."""
        with self._connect() as connection:
            row = connection.execute("""
                SELECT COUNT(*), COUNT(CASE WHEN mode = 'focus' THEN 1 END),
                       COALESCE(SUM(CASE WHEN mode = 'focus' THEN duration_seconds ELSE 0 END), 0)
                FROM sessions
            """).fetchone()
        return row[1], row[2], row[0] - row[1]

    def filtered_sessions(self, mode=None, start_day=None, limit=100):
        """Return matching count and bounded rows, ordered by insertion ID."""
        conditions, params = [], []
        if mode is not None:
            conditions.append("mode = ?")
            params.append(mode)
        if start_day is not None:
            # Convert local midnight to an absolute instant, including DST.
            conditions.append("julianday(completed_at) >= julianday(?)")
            params.append(datetime.combine(start_day, datetime.min.time()).astimezone().isoformat())
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        with self._connect() as connection:
            connection.execute("BEGIN")
            count = connection.execute("SELECT COUNT(*) FROM sessions" + where, params).fetchone()[0]
            rows = connection.execute(
                "SELECT id, mode, duration_seconds, completed_at FROM sessions" + where
                + " ORDER BY id DESC LIMIT ?", (*params, limit)
            ).fetchall()
        return count, [dict(row) for row in rows]

    def focus_by_day(self, first_day, last_day):
        """Aggregate focus by local calendar day using explicit midnight boundaries."""
        days = [first_day + timedelta(days=i)
                for i in range((last_day - first_day).days + 1)]
        result = {}
        with self._connect() as connection:
            connection.execute("BEGIN")
            for day in days:
                start = datetime.combine(day, datetime.min.time()).astimezone().isoformat()
                end = datetime.combine(day + timedelta(days=1), datetime.min.time()).astimezone().isoformat()
                row = connection.execute("""
                    SELECT COALESCE(SUM(duration_seconds), 0), COUNT(*)
                    FROM sessions WHERE mode = 'focus'
                    AND julianday(completed_at) >= julianday(?)
                    AND julianday(completed_at) < julianday(?)
                """, (start, end)).fetchone()
                result[day] = (row[0], row[1])
        return result

    def add_session(self, mode: str, duration_seconds: int) -> None:
        """Сохраняет завершённую сессию в истории."""

        # Записываем локальное время с указанием часового пояса.
        completed_at = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        # Добавляем запись с помощью параметризованного SQL-запроса.
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO sessions (mode, duration_seconds, completed_at)
                VALUES (?, ?, ?)
                """,
                (mode, duration_seconds, completed_at),
            )

    def get_sessions(self, limit: int = 100) -> list[dict]:
        """Возвращает последние сессии в порядке от новых к старым."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, mode, duration_seconds, completed_at
                FROM sessions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        # Преобразуем строки SQLite в обычные словари Python.
        return [dict(row) for row in rows]

    def count_completed_focus_sessions(self) -> int:
        """Возвращает количество записанных фокус-сессий."""

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*)
                FROM sessions
                WHERE mode = ?
                """,
                ("focus",),
            ).fetchone()

        # COUNT(*) возвращает число записей, соответствующих условию.
        return row[0]

    def clear_history(self) -> None:
        """Удаляет все записи из истории сессий."""
        with self._connect() as connection:
            connection.execute("DELETE FROM sessions")

    def delete_sessions_older_than(self, days: int) -> int:
        """Удаляет сессии старше указанного количества дней."""
        if days < 1:
            raise ValueError("Количество дней должно быть не меньше 1.")

        cutoff = (
                datetime.now().astimezone().replace(microsecond=0)
                - timedelta(days=days)
        ).isoformat(timespec="seconds")

        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM sessions WHERE completed_at < ?",
                (cutoff,),
            )

        return cursor.rowcount
