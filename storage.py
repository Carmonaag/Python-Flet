"""Camada de persistência local em SQLite para o aplicativo noteX."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Note:
    id: int
    title: str
    content: str
    tag: str
    created_at: str
    updated_at: str


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class NoteStore:
    """Gerencia operações CRUD e busca de notas em banco SQLite parametrizado."""

    def __init__(self, db_path: str | Path = "notex.db") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL DEFAULT '',
                    tag TEXT NOT NULL DEFAULT 'Geral',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def _validate_fields(title: str, tag: str) -> tuple[str, str]:
        clean_title = (title or "").strip()
        if not clean_title:
            raise ValueError("O título da nota não pode ser vazio.")
        clean_tag = (tag or "Geral").strip() or "Geral"
        return clean_title, clean_tag

    @staticmethod
    def _row_to_note(row: sqlite3.Row) -> Note:
        return Note(
            id=int(row["id"]),
            title=str(row["title"]),
            content=str(row["content"]),
            tag=str(row["tag"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    def create_note(self, title: str, content: str = "", tag: str = "Geral") -> Note:
        """Cria e persiste uma nova nota."""
        clean_title, clean_tag = self._validate_fields(title, tag)
        now = _utc_now()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO notes (title, content, tag, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (clean_title, content or "", clean_tag, now, now),
            )
            note_id = int(cursor.lastrowid)
        created = self.get_note(note_id)
        assert created is not None
        return created

    def get_note(self, note_id: int) -> Optional[Note]:
        """Retorna uma nota pelo ID ou None se não existir."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, title, content, tag, created_at, updated_at FROM notes WHERE id = ?",
                (note_id,),
            ).fetchone()
        return self._row_to_note(row) if row else None

    def list_notes(self) -> list[Note]:
        """Lista todas as notas ordenadas pela atualização mais recente."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, title, content, tag, created_at, updated_at "
                "FROM notes ORDER BY updated_at DESC, id DESC"
            ).fetchall()
        return [self._row_to_note(r) for r in rows]

    def update_note(
        self,
        note_id: int,
        title: str,
        content: str = "",
        tag: str = "Geral",
    ) -> Optional[Note]:
        """Atualiza título, conteúdo e tag de uma nota existente."""
        clean_title, clean_tag = self._validate_fields(title, tag)
        now = _utc_now()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE notes
                SET title = ?, content = ?, tag = ?, updated_at = ?
                WHERE id = ?
                """,
                (clean_title, content or "", clean_tag, now, note_id),
            )
            if cursor.rowcount == 0:
                return None
        return self.get_note(note_id)

    def delete_note(self, note_id: int) -> bool:
        """Remove uma nota pelo ID e retorna True se existia."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cursor.rowcount > 0

    def search_notes(self, query: str = "", tag: Optional[str] = None) -> list[Note]:
        """Busca notas por texto (título/conteúdo) e/ou filtro exato de tag."""
        clauses: list[str] = []
        params: list[object] = []

        clean_query = (query or "").strip()
        if clean_query:
            like = f"%{clean_query}%"
            clauses.append("(title LIKE ? OR content LIKE ?)")
            params.extend([like, like])

        clean_tag = (tag or "").strip()
        if clean_tag and clean_tag != "Todas":
            clauses.append("tag = ?")
            params.append(clean_tag)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = (
            "SELECT id, title, content, tag, created_at, updated_at "
            f"FROM notes {where_sql} ORDER BY updated_at DESC, id DESC"
        )
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_note(r) for r in rows]

    def list_tags(self) -> list[str]:
        """Lista as tags distintas ordenadas alfabeticamente."""
        with self._connect() as conn:
            rows = conn.execute("SELECT DISTINCT tag FROM notes ORDER BY tag ASC").fetchall()
        return [str(r["tag"]) for r in rows]
