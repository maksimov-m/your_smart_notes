from app.core.use_cases.llm import ILLM
from app.core.use_cases.prompts import PRACTICAL_RECOMMENDATION_PROMPT
from app.core.use_cases.recommendation_note import IRecommendationNote


class PracticalRecommendationAdapter(IRecommendationNote):
    """Adapter для генерации практических рекомендаций с использованием LLM."""

    def __init__(self, llm: ILLM):
        super().__init__()
        self.llm = llm

    def get_recommendation_for_note(self, note_content: str) -> str:
        """Получить практическую рекомендацию для заметки"""
        if not note_content:
            return "Заметка пуста."

        prompt = PRACTICAL_RECOMMENDATION_PROMPT.format(note=note_content)
        recommendation = self.llm.get_recommendation(prompt)
        return recommendation
