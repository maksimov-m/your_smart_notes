from abc import ABC, abstractmethod


class ITranscription(ABC):
    """Interface for audio transcription services."""

    @abstractmethod
    def speech_to_text(self, audio_file_path: str) -> str:
        """
        Transcribe audio file to text.

        :param audio_file_path: Path to audio file
        :return: Transcribed text
        """
        pass
