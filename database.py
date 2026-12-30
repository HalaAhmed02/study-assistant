import sqlite3
from contextlib import closing


class NoteDatabase:
    """Stores notes in a small SQLite file."""

    def __init__(self, path="notes.db"):
        self.path = path
        self._create_table()

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_table(self):
        with closing(self._connect()) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    body TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def add_note(self, title, body):
        """Save one note and return its id, or None when title or body is empty."""
        title = (title or "").strip()
        body = (body or "").strip()
        if not title or not body:
            return None
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                "INSERT INTO notes (title, body) VALUES (?, ?)",
                (title, body),
            )
            return cursor.lastrowid

    def get_notes(self):
        """Return every note, newest first."""
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT id, title, body, created_at FROM notes ORDER BY id DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    def list_notes(self):
        """Return every note as a list of (id, title) pairs."""
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT id, title FROM notes ORDER BY id DESC"
            ).fetchall()
        return [(row["id"], row["title"]) for row in rows]

    def count_notes(self):
        with closing(self._connect()) as connection:
            row = connection.execute("SELECT COUNT(*) AS total FROM notes").fetchone()
        return row["total"]

    def delete_note(self, note_id):
        """Delete one note and return True when a row was removed."""
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cursor.rowcount > 0
