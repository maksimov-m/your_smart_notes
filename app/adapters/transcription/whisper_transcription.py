import os

from faster_whisper import WhisperModel

from app.core.use_cases.transcription import ITranscription


class WhisperTranscription(ITranscription):
    """Реализация транскрибации с использованием faster_whisper"""

    def __init__(self, model_path: str = None):
        """
        Инициализация модели Whisper

        :param model_path: Путь к модели (по умолчанию используется tiny модель)
        """
        if model_path is None:
            # Используем путь относительно текущего файла
            current_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            model_path = os.path.join(current_dir, "models", "faster-whisper-small")

        self.model = WhisperModel(model_path, device="cpu", compute_type="int8")

    def speech_to_text(self, audio_file_path: str) -> str:
        """
        Транскрибирует аудио файл в текст

        :param audio_file_path: Путь к аудио файлу
        :return: Транскрибированный текст
        """
        segments, info = self.model.transcribe(audio_file_path, beam_size=5)

        # Собираем все сегменты в один текст
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())

        return " ".join(text_parts)
