"""Tests for UserUseCases."""

from app.core.use_cases.user_cases import UserUseCases
from app.core.entities.user import User, Limits


class TestUserUseCases:
    """Tests for UserUseCases."""

    def test_get_user_by_telegram_id(self, mock_user_repository):
        """Test getting user by telegram ID."""
        expected_user = User(
            user_id=1,
            notes=[],
            tts_limit=10,
            stt_limit=10,
            create_summarization_limit=10,
            create_survey_limit=10,
            create_recomendation_limit=10,
        )
        mock_user_repository.get_user_by_telegram_id.return_value = expected_user
        use_cases = UserUseCases(mock_user_repository)

        result = use_cases.get_user_by_telegram_id(12345)

        assert result == expected_user
        mock_user_repository.get_user_by_telegram_id.assert_called_once_with(12345)

    def test_get_user_by_id(self, mock_user_repository):
        """Test getting user by internal ID."""
        expected_user = User(
            user_id=42,
            notes=[],
            tts_limit=10,
            stt_limit=10,
            create_summarization_limit=10,
            create_survey_limit=10,
            create_recomendation_limit=10,
        )
        mock_user_repository.get_user_by_id.return_value = expected_user
        use_cases = UserUseCases(mock_user_repository)

        result = use_cases.get_user_by_id(42)

        assert result == expected_user
        assert result.user_id == 42
        mock_user_repository.get_user_by_id.assert_called_once_with(42)

    def test_get_user_limits(self, mock_user_repository, sample_user):
        """Test getting user limits for different limit types."""
        use_cases = UserUseCases(mock_user_repository)

        # Test TTS limit
        mock_user_repository.get_user_limits.return_value = 10
        result = use_cases.get_user_limits(sample_user, Limits.TTS_LIMIT)
        assert result == 10
        mock_user_repository.get_user_limits.assert_called_with(
            sample_user, Limits.TTS_LIMIT
        )

        # Test STT limit
        mock_user_repository.get_user_limits.return_value = 20
        result = use_cases.get_user_limits(sample_user, Limits.STT_LIMIT)
        assert result == 20
        mock_user_repository.get_user_limits.assert_called_with(
            sample_user, Limits.STT_LIMIT
        )

        # Test summarization limit
        mock_user_repository.get_user_limits.return_value = 5
        result = use_cases.get_user_limits(sample_user, Limits.SUMMARIZATION_LIMIT)
        assert result == 5
        mock_user_repository.get_user_limits.assert_called_with(
            sample_user, Limits.SUMMARIZATION_LIMIT
        )

    def test_get_user_limits_zero(self, mock_user_repository, sample_user):
        """Test getting user limits when limit is zero."""
        mock_user_repository.get_user_limits.return_value = 0
        use_cases = UserUseCases(mock_user_repository)

        result = use_cases.get_user_limits(sample_user, Limits.TTS_LIMIT)

        assert result == 0
