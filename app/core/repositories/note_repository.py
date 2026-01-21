from typing import List
from abc import ABC, abstractmethod

from app.core.entities.note import Note
from app.core.entities.user import User


class NoteRepository(ABC):
    """Repository interface for note operations."""

    @abstractmethod
    def save_user_note(self, note: Note, user: User) -> int:
        """Save a note for a user and return the note ID."""
        pass

    @abstractmethod
    def get_user_notes(self, user: User) -> List[Note]:
        """Get all notes for a user."""
        pass

    @abstractmethod
    def get_note_by_id(self, note_id: int) -> Note:
        """Get a note by its ID."""
        pass

    @abstractmethod
    def update_note_by_id(self, note_id: int, new_text: str) -> None:
        """Update note text by ID."""
        pass
