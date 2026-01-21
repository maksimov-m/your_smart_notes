"""Tests for NoteUseCases."""

from app.core.use_cases.note_cases import NoteUseCases
from app.core.entities.note import Note


class TestNoteUseCases:
    """Tests for NoteUseCases."""

    def test_save_note(self, mock_note_repository, sample_note, sample_user):
        """Test saving a note."""
        mock_note_repository.save_user_note.return_value = 123
        use_cases = NoteUseCases(mock_note_repository)

        result = use_cases.save_note(sample_note, sample_user)

        assert result == 123
        mock_note_repository.save_user_note.assert_called_once_with(
            sample_note, sample_user
        )

    def test_get_notes(self, mock_note_repository, sample_user):
        """Test getting all notes for a user."""
        expected_notes = [
            Note(note_id=1, text="Note 1"),
            Note(note_id=2, text="Note 2"),
        ]
        mock_note_repository.get_user_notes.return_value = expected_notes
        use_cases = NoteUseCases(mock_note_repository)

        result = use_cases.get_notes(sample_user)

        assert result == expected_notes
        assert len(result) == 2
        mock_note_repository.get_user_notes.assert_called_once_with(sample_user)

    def test_get_note_by_id(self, mock_note_repository):
        """Test getting a note by ID."""
        expected_note = Note(note_id=42, text="Specific note")
        mock_note_repository.get_note_by_id.return_value = expected_note
        use_cases = NoteUseCases(mock_note_repository)

        result = use_cases.get_note_by_id(42)

        assert result == expected_note
        assert result.note_id == 42
        mock_note_repository.get_note_by_id.assert_called_once_with(42)

    def test_update_note_by_id(self, mock_note_repository):
        """Test updating a note by ID."""
        use_cases = NoteUseCases(mock_note_repository)

        use_cases.update_note_by_id(42)

        mock_note_repository.update_note_by_id.assert_called_once_with(42)

    def test_get_notes_empty_list(self, mock_note_repository, sample_user):
        """Test getting notes when user has no notes."""
        mock_note_repository.get_user_notes.return_value = []
        use_cases = NoteUseCases(mock_note_repository)

        result = use_cases.get_notes(sample_user)

        assert result == []
        assert len(result) == 0
