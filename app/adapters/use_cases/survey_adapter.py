from typing import Dict, List

from app.core.use_cases.llm import ILLM
from app.core.use_cases.prompts import SURVEY_PROMPT
from app.core.use_cases.survey_note import ISurveyNote


class SurveyAdapter(ISurveyNote):
    """Adapter для генерации опросов с использованием LLM."""

    def __init__(self, llm: ILLM):
        super().__init__()
        self.llm = llm

    def generate_survey(self, note_content: str) -> List[Dict]:
        """Генерирует опрос для заметки"""
        if not note_content:
            return []

        prompt = SURVEY_PROMPT.format(note=note_content)
        survey = self.llm.get_survey(prompt)
        return survey
