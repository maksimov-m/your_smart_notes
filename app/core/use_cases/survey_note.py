from abc import ABC, abstractmethod
from typing import Dict, List


class ISurveyNote(ABC):
    """Interface for survey generation from notes."""

    @abstractmethod
    def generate_survey(self, note_content: str) -> List[Dict]:
        """Generate a survey from note content."""
        pass
