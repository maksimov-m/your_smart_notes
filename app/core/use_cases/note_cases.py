from typing import List

from app.core.entities.user import User
from app.core.entities.note import Note
from app.core.repositories.note_repository import NoteRepository


class NoteUseCases:
    def __init__(self, repo: NoteRepository):
        self.repo = repo

    def save_note(self, note: Note, user: User) -> int:
        return self.repo.save_user_note(note, user)

    def get_notes(self, user: User) -> List[Note]:
        return self.repo.get_user_notes(user)

    def get_note_by_id(self, note_id: int) -> Note:
        return self.repo.get_note_by_id(note_id)

    def update_note_by_id(self, note_id: int, new_text: str):
        self.repo.update_note_by_id(note_id, new_text)
