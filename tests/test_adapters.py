"""Tests for adapter classes."""

from unittest.mock import Mock

from app.adapters.use_cases.summarization_note_adapter import SummarizationNoteAdapter
from app.adapters.use_cases.practical_recommendation_adapter import (
    PracticalRecommendationAdapter,
)
from app.adapters.use_cases.survey_adapter import SurveyAdapter
from app.core.use_cases.llm import ILLM


class TestSummarizationNoteAdapter:
    """Tests for SummarizationNoteAdapter."""

    def test_summarize_notes_with_valid_notes(self):
        """Test summarizing notes with valid input."""
        mock_llm = Mock(spec=ILLM)
        mock_llm.get_summarization.return_value = "Summary of notes"
        adapter = SummarizationNoteAdapter(mock_llm)

        notes = ["Note 1", "Note 2", "Note 3"]
        result = adapter.summarize_notes(notes)

        assert result == "Summary of notes"
        mock_llm.get_summarization.assert_called_once()
        # Check that prompt contains notes
        call_args = mock_llm.get_summarization.call_args[0][0]
        assert "- Note 1" in call_args
        assert "- Note 2" in call_args
        assert "- Note 3" in call_args

    def test_summarize_notes_empty_list(self):
        """Test summarizing notes with empty list."""
        mock_llm = Mock(spec=ILLM)
        adapter = SummarizationNoteAdapter(mock_llm)

        result = adapter.summarize_notes([])

        assert result == "У вас пока нет заметок для суммаризации."
        mock_llm.get_summarization.assert_not_called()

    def test_summarize_notes_single_note(self):
        """Test summarizing a single note."""
        mock_llm = Mock(spec=ILLM)
        mock_llm.get_summarization.return_value = "Single note summary"
        adapter = SummarizationNoteAdapter(mock_llm)

        notes = ["Single note"]
        result = adapter.summarize_notes(notes)

        assert result == "Single note summary"
        mock_llm.get_summarization.assert_called_once()


class TestPracticalRecommendationAdapter:
    """Tests for PracticalRecommendationAdapter."""

    def test_get_recommendation_for_note_valid(self):
        """Test getting recommendation for valid note."""
        mock_llm = Mock(spec=ILLM)
        mock_llm.get_recommendation.return_value = "Do this and that"
        adapter = PracticalRecommendationAdapter(mock_llm)

        note_content = "Some note content"
        result = adapter.get_recommendation_for_note(note_content)

        assert result == "Do this and that"
        mock_llm.get_recommendation.assert_called_once()
        # Check that prompt contains note content
        call_args = mock_llm.get_recommendation.call_args[0][0]
        assert note_content in call_args

    def test_get_recommendation_for_note_empty(self):
        """Test getting recommendation for empty note."""
        mock_llm = Mock(spec=ILLM)
        adapter = PracticalRecommendationAdapter(mock_llm)

        result = adapter.get_recommendation_for_note("")

        assert result == "Заметка пуста."
        mock_llm.get_recommendation.assert_not_called()

    def test_get_recommendation_for_note_none(self):
        """Test getting recommendation for None note."""
        mock_llm = Mock(spec=ILLM)
        adapter = PracticalRecommendationAdapter(mock_llm)

        result = adapter.get_recommendation_for_note(None)

        assert result == "Заметка пуста."
        mock_llm.get_recommendation.assert_not_called()


class TestSurveyAdapter:
    """Tests for SurveyAdapter."""

    def test_generate_survey_valid_note(self):
        """Test generating survey for valid note."""
        mock_llm = Mock(spec=ILLM)
        expected_survey = [
            {
                "question": "Test question?",
                "options": ["Option 1", "Option 2", "Option 3"],
                "correct_option_index": 0,
                "explanation": "Because it's correct",
            }
        ]
        mock_llm.get_survey.return_value = expected_survey
        adapter = SurveyAdapter(mock_llm)

        note_content = "Some note content"
        result = adapter.generate_survey(note_content)

        assert result == expected_survey
        assert len(result) == 1
        mock_llm.get_survey.assert_called_once()
        # Check that prompt contains note content
        call_args = mock_llm.get_survey.call_args[0][0]
        assert note_content in call_args

    def test_generate_survey_empty_note(self):
        """Test generating survey for empty note."""
        mock_llm = Mock(spec=ILLM)
        adapter = SurveyAdapter(mock_llm)

        result = adapter.generate_survey("")

        assert result == []
        mock_llm.get_survey.assert_not_called()

    def test_generate_survey_none_note(self):
        """Test generating survey for None note."""
        mock_llm = Mock(spec=ILLM)
        adapter = SurveyAdapter(mock_llm)

        result = adapter.generate_survey(None)

        assert result == []
        mock_llm.get_survey.assert_not_called()
