import json
from typing import Dict, List, Optional

from sqlalchemy import text

from app.adapters.postgres.postgres_db import PostgresDB
from app.core.entities.note import Note
from app.core.entities.user import User
from app.core.repositories.note_repository import NoteRepository


class PostgresNoteAdapter(NoteRepository):
    """PostgreSQL implementation of NoteRepository."""

    def __init__(self, db: PostgresDB):
        self.db = db

    def save_user_note(self, note: Note, user: User) -> int:
        """Save a note for a user and return the note ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                INSERT INTO notes (user_id, content)
                VALUES (:user_id, :content)
                RETURNING id
            """
            )
            result = conn.execute(
                query, {"user_id": user.user_id, "content": note.text}
            )
            conn.commit()
            note_id = result.fetchone()[0]
            return note_id

    def get_user_notes(self, user: User) -> List[Note]:
        """Get all notes for a user."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id, content
                FROM notes
                WHERE user_id = :user_id
                ORDER BY created_at DESC
            """
            )
            result = conn.execute(query, {"user_id": user.user_id})
            rows = result.fetchall()
            return [Note(note_id=row[0], text=row[1]) for row in rows]

    def get_note_by_id(self, note_id: int) -> Note:
        """Get a note by its ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id, content
                FROM notes
                WHERE id = :note_id
            """
            )
            result = conn.execute(query, {"note_id": note_id})
            row = result.fetchone()

            if row:
                return Note(note_id=row[0], text=row[1])
            return None

    def update_note_by_id(self, note_id: int, new_text: str) -> None:
        """Update note text by ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                UPDATE notes
                SET content = :content
                WHERE id = :note_id
            """
            )
            conn.execute(query, {"note_id": note_id, "content": new_text})
            conn.commit()

    def get_all_ids_notes(self, user_id: int) -> list:
        """Get all note IDs for a user."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id
                FROM notes
                WHERE user_id = :user_id
                ORDER BY created_at DESC
            """
            )
            result = conn.execute(query, {"user_id": user_id})
            rows = result.fetchall()
            return [row[0] for row in rows]

    def get_note(self, note_id: int) -> dict:
        """Get a note by ID as dictionary."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT id, user_id, content, created_at
                FROM notes
                WHERE id = :note_id
            """
            )
            result = conn.execute(query, {"note_id": note_id})
            row = result.fetchone()

            if row:
                return {
                    "id": row[0],
                    "user_id": row[1],
                    "content": row[2],
                    "created_at": row[3],
                }
            return None

    def delete_note(self, note_id: int) -> bool:
        """Delete a note by ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                DELETE FROM notes
                WHERE id = :note_id
            """
            )
            result = conn.execute(query, {"note_id": note_id})
            conn.commit()
            return result.rowcount > 0

    def update_note(self, note_id: int, new_content: str) -> bool:
        """Update note content by ID."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                UPDATE notes
                SET content = :content
                WHERE id = :note_id
            """
            )
            result = conn.execute(query, {"note_id": note_id, "content": new_content})
            conn.commit()
            return result.rowcount > 0

    def save_survey_state(
        self, user_id: int, questions: List[Dict], current_question: int = 0
    ) -> bool:
        """Save survey state for a user."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                INSERT INTO survey_state (user_id, questions, current_question)
                VALUES (:user_id, :questions, :current_question)
                ON CONFLICT (user_id) 
                DO UPDATE SET 
                    questions = :questions,
                    current_question = :current_question,
                    created_at = CURRENT_TIMESTAMP
            """
            )
            result = conn.execute(
                query,
                {
                    "user_id": user_id,
                    "questions": json.dumps(questions),
                    "current_question": current_question,
                },
            )
            conn.commit()
            return result.rowcount > 0

    def get_survey_state(self, user_id: int) -> Optional[Dict]:
        """Get survey state for a user."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                SELECT user_id, questions, current_question, created_at
                FROM survey_state
                WHERE user_id = :user_id
            """
            )
            result = conn.execute(query, {"user_id": user_id})
            row = result.fetchone()

            if row:
                return {
                    "user_id": row[0],
                    "questions": (
                        json.loads(row[1]) if isinstance(row[1], str) else row[1]
                    ),
                    "current_question": row[2],
                    "created_at": row[3],
                }
            return None

    def update_survey_state(self, user_id: int, current_question: int) -> bool:
        """Update current question index in survey state."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                UPDATE survey_state
                SET current_question = :current_question
                WHERE user_id = :user_id
            """
            )
            result = conn.execute(
                query, {"user_id": user_id, "current_question": current_question}
            )
            conn.commit()
            return result.rowcount > 0

    def clear_survey_state(self, user_id: int) -> bool:
        """Clear survey state for a user."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                DELETE FROM survey_state
                WHERE user_id = :user_id
            """
            )
            result = conn.execute(query, {"user_id": user_id})
            conn.commit()
            return result.rowcount > 0

    def increment_survey_question(self, user_id: int) -> bool:
        """Increment current question index in survey state."""
        with self.db.engine.connect() as conn:
            query = text(
                """
                UPDATE survey_state
                SET current_question = current_question + 1
                WHERE user_id = :user_id
            """
            )
            result = conn.execute(query, {"user_id": user_id})
            conn.commit()
            return result.rowcount > 0
