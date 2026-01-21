from typing import List

from app.core.use_cases.llm import ILLM
from app.core.use_cases.prompts import SUMMARIZATION_PROMPT
from app.core.use_cases.summarization_note import ISummarizationNote


class SummarizationNoteAdapter(ISummarizationNote):
    """Adapter для суммаризации заметок с использованием LLM."""

    def __init__(self, llm: ILLM):
        super().__init__()
        self.llm = llm

    def summarize_notes(self, notes: List[str]) -> str:
        """Суммаризирует список заметок"""
        if not notes:
            return "У вас пока нет заметок для суммаризации."

        notes_content = [f"- {note}" for note in notes]
        notes_text = "\n".join(notes_content)
        prompt = SUMMARIZATION_PROMPT.format(notes=notes_text)

        summary = self.llm.get_summarization(prompt)
        return summary
