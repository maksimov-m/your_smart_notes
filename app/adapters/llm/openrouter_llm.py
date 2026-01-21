import os
from typing import List

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.core.use_cases.llm import ILLM


class SurveyOption(BaseModel):
    """Вариант ответа"""

    text: str = Field(description="Текст варианта ответа")


class SurveyQuestion(BaseModel):
    """Вопрос опроса"""

    question: str = Field(description="Текст вопроса")
    options: List[SurveyOption] = Field(description="Три варианта ответа")
    correct_option_index: int = Field(
        description="Индекс правильного ответа (0, 1 или 2)"
    )
    explanation: str = Field(description="Пояснение правильного ответа")


class Survey(BaseModel):
    """Опрос из 5 вопросов"""

    questions: List[SurveyQuestion] = Field(description="Список из 5 вопросов")


class OpenRouterLLM(ILLM):
    def __init__(self):
        super().__init__()
        api_key = os.getenv("OPENROUTER_API_KEY")
        model_name = os.getenv("OPENROUTER_MODEL_NAME")

        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables")

        self.llm = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base="https://openrouter.ai/api/v1",
        )

    def get_summarization(self, text: str) -> str:
        """Получить суммаризацию текста"""
        response = self.llm.invoke(text)
        return response.content

    def get_recommendation(self, text: str) -> str:
        """Получить практическую рекомендацию"""
        response = self.llm.invoke(text)
        return response.content

    def get_survey(self, text: str) -> List[dict]:
        """Получить структурированный опрос"""
        structured_llm = self.llm.with_structured_output(Survey)
        response = structured_llm.invoke(text)

        # Конвертируем Pydantic модель в список словарей с валидацией
        survey_data = []
        for question in response.questions:
            # Получаем опции и нормализуем их количество
            options = [opt.text for opt in question.options]

            # Если опций больше 3 - обрезаем до 3
            if len(options) > 3:
                options = options[:3]

            # Валидируем correct_option_index
            correct_idx = question.correct_option_index

            # Если индекс вне диапазона - приводим к валидному значению
            if correct_idx < 0:
                correct_idx = 0
            elif correct_idx >= len(options):
                correct_idx = len(options) - 1

            survey_data.append(
                {
                    "question": question.question,
                    "options": options,
                    "correct_option_index": correct_idx,
                    "explanation": question.explanation,
                }
            )

        # Ограничиваем количество вопросов до 5
        if len(survey_data) > 5:
            survey_data = survey_data[:5]

        return survey_data
