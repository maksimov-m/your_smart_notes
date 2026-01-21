import asyncio
import os
import traceback

from celery import Celery
from faster_whisper import WhisperModel

from app.config import (
    note_repo,
    tts,
    note_use_cases,
    user_use_cases,
)
from app.bot_celery.utils import (
    send_telegram_audio,
    send_telegram_message,
    summarize_notes,
    reccomendation_note,
    survey_for_note,
)
from app.telegram_bot_handlers.survey_utils import send_next_question_with_bot
from telegram import Bot

from app.core.entities.note import Note

app = Celery(
    "tasks",
    broker="redis://redis:6379/0",  # Redis as broker
    backend="redis://redis:6379/1",  # Redis as result backend (optional)
)

current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(current_dir, "models", "faster-whisper-small")


@app.task
def transcribe_audio_task(chat_id: str, file_path: str, user_id: int):
    print("Celery here!")
    print(os.path.exists(file_path))

    try:
        model = WhisperModel(model_path, device="cpu")
        print("transcribe...")
        segments, _ = model.transcribe(file_path, beam_size=5)
        print("transcribe end...")

        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())

        text = " ".join(text_parts)

        print("save_note...")
        # Create Note and User objects
        note = Note(note_id=0, text=text)  # note_id will be set by DB
        user = user_use_cases.get_user_by_id(user_id)

        if not user:
            send_telegram_message(
                chat_id=chat_id, text="❌ Ошибка: пользователь не найден"
            )
            return

        note_use_cases.save_note(note, user)
        print("END save_note...")
        text = "📔 *Заметка успешно сохранена:*\n" + text
        send_telegram_message(chat_id=chat_id, text=text)
    finally:
        # Удаляем временный аудио файл после обработки
        if file_path and os.path.exists(file_path):
            try:
                # Пробуем удалить файл
                os.remove(file_path)
                # Проверяем, что файл действительно удален
                if os.path.exists(file_path):
                    print(
                        f"⚠️ WARNING: File {file_path} still exists after deletion attempt"
                    )
                    # Пробуем альтернативный способ
                    try:
                        os.unlink(file_path)
                        print(f"✅ Audio file {file_path} deleted using unlink")
                    except Exception as e2:
                        print(f"❌ Error deleting file with unlink {file_path}: {e2}")
                else:
                    print(f"✅ Audio file {file_path} successfully deleted")
            except PermissionError as e:
                print(f"❌ Permission error deleting audio file {file_path}: {e}")
            except OSError as e:
                print(f"❌ OS error deleting audio file {file_path}: {e}")
            except Exception as e:
                print(f"❌ Unexpected error deleting audio file {file_path}: {e}")
                traceback.print_exc()
        elif file_path:
            print(f"⚠️ File {file_path} does not exist, skipping deletion")


@app.task
def text_to_audio(text: str, output_file_path: str, chat_id: str):
    print("start tts...")
    try:
        # Преобразуем текст в аудио
        tts.text_to_audio(text, output_file_path)
        print("ended tts")
        print("sending voice...")
        # Отправляем аудио файл пользователю
        with open(output_file_path, "rb") as audio_file:
            send_telegram_audio(chat_id, audio_file)
        print("sended voice")
    finally:
        # Удаляем временный аудио файл после обработки
        if output_file_path and os.path.exists(output_file_path):
            try:
                # Пробуем удалить файл
                os.remove(output_file_path)
                # Проверяем, что файл действительно удален
                if os.path.exists(output_file_path):
                    print(
                        f"⚠️ WARNING: File {output_file_path} still exists after deletion attempt"
                    )
                    # Пробуем альтернативный способ
                    try:
                        os.unlink(output_file_path)
                        print(f"✅ Audio file {output_file_path} deleted using unlink")
                    except Exception as e2:
                        print(
                            f"❌ Error deleting file with unlink {output_file_path}: {e2}"
                        )
                else:
                    print(f"✅ Audio file {output_file_path} successfully deleted")
            except PermissionError as e:
                print(
                    f"❌ Permission error deleting audio file {output_file_path}: {e}"
                )
            except OSError as e:
                print(f"❌ OS error deleting audio file {output_file_path}: {e}")
            except Exception as e:
                print(
                    f"❌ Unexpected error deleting audio file {output_file_path}: {e}"
                )
                traceback.print_exc()
        elif output_file_path:
            print(f"⚠️ File {output_file_path} does not exist, skipping deletion")


@app.task
def llm_task(chat_id, name_task, params):
    """Обработка LLM задач через Celery (суммаризация, рекомендации, опросы)"""
    print(f"llm_task: {chat_id=}, {name_task=}, {params=}")
    if name_task == "summarize":
        summary = summarize_notes(**params)
        result = f"📚 *Резюме ваших заметок:*\n\n{summary}"
        print(result)
        send_telegram_message(chat_id=chat_id, text=result)

    elif name_task == "reccomendation":
        recommendation_text = reccomendation_note(**params)
        result = (
            f"💡 *Практические рекомендации для заметки: *\n\n{recommendation_text}"
        )
        print(result)
        send_telegram_message(chat_id, result)

    elif name_task == "survey":
        survey_questions = survey_for_note(note=params["note"])
        user_id = params["user_id"]

        if not survey_questions:
            send_telegram_message(chat_id, "❌ Не удалось сгенерировать опрос.")
            return

        # Сохраняем опрос в БД
        note_repo.save_survey_state(user_id, survey_questions, 0)

        total = len(survey_questions)
        send_telegram_message(
            chat_id,
            f"📝 Опрос готов! Создано вопросов: {total}\n\nНачинаем проверку знаний. Отвечайте на вопросы по порядку.",
        )

        # Создаем bot и отправляем первый вопрос
        bot_token = os.getenv("TELEGRAM_API_TOKEN")
        bot = Bot(token=bot_token)
        asyncio.run(send_next_question_with_bot(bot, user_id, chat_id))
