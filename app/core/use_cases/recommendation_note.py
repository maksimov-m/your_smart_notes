from abc import ABC, abstractmethod


class IRecommendationNote(ABC):
    """Interface for practical recommendation generation."""

    @abstractmethod
    def get_recommendation_for_note(self, note_content: str) -> str:
        """Generate practical recommendation for a note."""
        pass
