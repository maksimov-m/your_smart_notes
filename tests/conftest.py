"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import Mock

from app.core.entities.note import Note
from app.core.entities.user import User
from app.core.repositories.note_repository import NoteRepository
from app.core.repositories.user_repository import UserRepository


@pytest.fixture
def sample_note():
    """Create a sample note for testing."""
    return Note(note_id=1, text="Test note text")


@pytest.fixture
def sample_user():
    """Create a sample user for testing."""
    return User(
        user_id=1,
        notes=[],
        tts_limit=10,
        stt_limit=10,
        create_summarization_limit=10,
        create_survey_limit=10,
        create_recomendation_limit=10,
    )


@pytest.fixture
def mock_note_repository():
    """Create a mock note repository."""
    return Mock(spec=NoteRepository)


@pytest.fixture
def mock_user_repository():
    """Create a mock user repository."""
    return Mock(spec=UserRepository)
