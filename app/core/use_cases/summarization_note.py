from typing import List
from abc import ABC, abstractmethod


class ISummarizationNote(ABC):
    """Interface for note summarization."""

    @abstractmethod
    def summarize_notes(self, notes: List[str]) -> str:
        """Summarize a list of notes."""
        pass
