from abc import ABC, abstractmethod
from typing import Dict, List


class ILLM(ABC):
    """Interface for Large Language Model services."""

    @abstractmethod
    def get_summarization(self, prompt: str) -> str:
        """Generate summarization from prompt."""
        pass

    @abstractmethod
    def get_recommendation(self, prompt: str) -> str:
        """Generate practical recommendation from prompt."""
        pass

    @abstractmethod
    def get_survey(self, prompt: str) -> List[Dict]:
        """Generate survey questions from prompt."""
        pass
