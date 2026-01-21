from abc import ABC, abstractmethod


class ITextToSpeech(ABC):
    """Interface for Text-to-Speech services."""

    @abstractmethod
    def text_to_audio(self, text: str, output_path: str) -> None:
        """
        Convert text to audio file.

        :param text: Text to convert to speech
        :param output_path: Path to save the audio file
        """
        pass
