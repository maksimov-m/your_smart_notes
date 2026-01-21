"""Tests for core entities."""

from app.core.entities.note import Note
from app.core.entities.user import User, Limits


class TestNote:
    """Tests for Note entity."""

    def test_note_creation(self):
        """Test creating a note with valid data."""
        note = Note(note_id=1, text="Test note")
        assert note.note_id == 1
        assert note.text == "Test note"

    def test_note_with_empty_text(self):
        """Test creating a note with empty text."""
        note = Note(note_id=2, text="")
        assert note.note_id == 2
        assert note.text == ""

    def test_note_with_long_text(self):
        """Test creating a note with long text."""
        long_text = "A" * 1000
        note = Note(note_id=3, text=long_text)
        assert note.text == long_text


class TestUser:
    """Tests for User entity."""

    def test_user_creation(self):
        """Test creating a user with valid data."""
        user = User(
            user_id=1,
            notes=[],
            tts_limit=10,
            stt_limit=20,
            create_summarization_limit=30,
            create_survey_limit=40,
            create_recomendation_limit=50,
        )
        assert user.user_id == 1
        assert user.notes == []
        assert user.tts_limit == 10
        assert user.stt_limit == 20
        assert user.create_summarization_limit == 30
        assert user.create_survey_limit == 40
        assert user.create_recomendation_limit == 50

    def test_user_with_notes(self):
        """Test creating a user with notes."""
        notes = [Note(note_id=1, text="Note 1"), Note(note_id=2, text="Note 2")]
        user = User(
            user_id=1,
            notes=notes,
            tts_limit=10,
            stt_limit=10,
            create_summarization_limit=10,
            create_survey_limit=10,
            create_recomendation_limit=10,
        )
        assert len(user.notes) == 2
        assert user.notes[0].text == "Note 1"
        assert user.notes[1].text == "Note 2"


class TestLimits:
    """Tests for Limits enum."""

    def test_limits_enum_values(self):
        """Test that all limit enum values are correct."""
        assert Limits.TTS_LIMIT.value == "tts_limit"
        assert Limits.STT_LIMIT.value == "stt_limit"
        assert Limits.SUMMARIZATION_LIMIT.value == "create_summarization_limit"
        assert Limits.CREATE_SURVEY_LIMIT.value == "create_survey_limit"
        assert Limits.CREATE_RECOMENDATION_LIMIT.value == "create_recomendation_limit"
