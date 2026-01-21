import gc
import os

import numpy as np
import onnxruntime as ort
import soundfile as sf
from transformers import AutoTokenizer

from app.core.use_cases.text_to_speech import ITextToSpeech

# Maximum characters for TTS model processing
MAX_TTS_MODEL_LENGTH = 500


class VitsTTS(ITextToSpeech):
    """Реализация преобразования текста в речь с использованием pyttsx3"""

    def __init__(self, voice_index: int = 0):
        """
        Инициализация движка TTS

        :param voice_index: Индекс голоса (0 - первый доступный голос)
        """
        current_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        model_path = os.path.join(
            current_dir, "models", "tts_ru_free_hf_vits_low_multispeaker"
        )

        self.speaker_id = np.array([0], dtype=np.int64)

        sess_options = ort.SessionOptions()
        sess_options.intra_op_num_threads = 1  # Критично для слабых CPU
        sess_options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        sess_options.graph_optimization_level = (
            ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
        )
        sess_options.log_severity_level = 3

        self.ort_session = ort.InferenceSession(
            os.path.join(model_path, "model.onnx"),
            sess_options=sess_options,
            providers=["CPUExecutionProvider"],
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            "utrobinmv/tts_ru_free_hf_vits_low_multispeaker",
            use_fast=False,
            cache_dir=None,
        )

    def text_to_audio(self, text: str, output_path: str) -> None:
        """
        Преобразует текст в аудио файл

        :param text: Текст для озвучивания
        :param output_path: Путь для сохранения аудио файла
        """
        try:
            # Обрезаем текст до безопасного размера
            text = text[:MAX_TTS_MODEL_LENGTH]

            inputs = self.tokenizer(
                text,
                return_tensors="np",
                padding=True,
                # max_length=128,
                truncation=True,
            )

            ort_inputs = {
                "input_ids": inputs["input_ids"].astype(np.int64),
                "attention_mask": inputs["attention_mask"].astype(np.int64),
                "sid": self.speaker_id,
            }

            # Получаем аудио
            output = self.ort_session.run(None, ort_inputs)[0]
            # КРИТИЧЕСКОЕ ИСПРАВЛЕНИЕ: правильная индексация
            # Форма выхода: [batch_size, time] (а не [batch, channels, time])
            audio_data = output[0]  # Берем первый (и единственный) батч
            # Сохраняем как 16-битное моноаудио
            sf.write(output_path, audio_data, 16000, subtype="PCM_16")
            # Очищаем память
            del output, audio_data
            gc.collect()

        except Exception as e:
            print(f"❌ Ошибка: {str(e)}")
            print("💡 Совет: уменьшите длину текста до 150 символов")

            # Принудительная очистка памяти при ошибке
            gc.collect()
            raise
