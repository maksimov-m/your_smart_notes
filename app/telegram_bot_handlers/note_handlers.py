"""Обработчики для работы с заметками."""

import os

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from app.bot_celery.tasks import transcribe_audio_task
from app.config import (
    note_use_cases,
    user_use_cases,
    user_repo,
    note_repo,
    NOTE_PREVIEW_LENGTH,
    MAX_STT_AUDIO_DURATION,
)
from app.core.entities.note import Note
from app.telegram_bot_handlers.utils import create_notes_keyboard


async def save_note_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало процесса сохранения заметки"""
    await update.message.reply_text(
        "📝 Отлично! Я готов сохранить вашу заметку.\n\n"
        "Отправьте мне:\n"
        "• Текстовое сообщение\n"
        "• Или голосовое сообщение 🎤\n\n"
        "Для отмены используйте /cancel"
    )
    return 1  # WAITING_FOR_NOTE constant


async def receive_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Получение и сохранение заметки (текст или голос)"""
    user = update.effective_user
    telegram_id = user.id

    # Получаем полный объект пользователя из БД
    user_obj = user_use_cases.get_user_by_telegram_id(telegram_id)

    if not user_obj:
        await update.message.reply_text(
            "❌ Ошибка: пользователь не найден в системе.\n"
            "Пожалуйста, сначала используйте команду /start"
        )
        return ConversationHandler.END

    # Проверяем тип сообщения
    if update.message.text:
        # Текстовая заметка
        content = update.message.text

        note = Note(note_id=0, text=content)  # ID будет присвоен в БД

        try:
            note_id = note_use_cases.save_note(note, user_obj)
            await update.message.reply_text(
                f"✅ Заметка успешно сохранена!\n\n"
                f"📌 ID заметки: {note_id}\n"
                f"📄 Содержание: {content[:NOTE_PREVIEW_LENGTH]}{'...' if len(content) > NOTE_PREVIEW_LENGTH else ''}"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при сохранении: {str(e)}")
            return ConversationHandler.END

    elif update.message.voice:
        # Голосовое сообщение - обрабатываем асинхронно
        try:
            # Проверяем длительность аудио
            audio_duration = update.message.voice.duration
            if audio_duration > MAX_STT_AUDIO_DURATION:
                await update.message.reply_text(
                    f"❌ Аудио сообщение слишком длинное.\n"
                    f"Максимальная длительность: {MAX_STT_AUDIO_DURATION} секунд.\n"
                    f"Ваше сообщение: {audio_duration} секунд."
                )
                return ConversationHandler.END

            voice_file = await update.message.voice.get_file()
            # Используем общую директорию для совместимости с Celery worker
            temp_audio_dir = "/app/temp_audio"
            os.makedirs(temp_audio_dir, exist_ok=True)
            voice_path = os.path.join(
                temp_audio_dir,
                f"temp_voice_{telegram_id}_{update.message.message_id}.ogg",
            )
            await voice_file.download_to_drive(voice_path)

            # Запускаем транскрибацию в фоне
            chat_id = str(update.effective_chat.id)
            transcribe_audio_task.delay(chat_id, voice_path, user_obj.user_id)

            await update.message.reply_text(
                "🎤 Голосовое сообщение получено! Начинаю обработку...\n"
                "Это может занять несколько секунд."
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при обработке голоса: {str(e)}")
            return ConversationHandler.END
    else:
        await update.message.reply_text("❌ Неподдерживаемый тип сообщения.")
        return ConversationHandler.END

    return ConversationHandler.END


async def get_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить список заметок пользователя"""
    user = update.effective_user
    telegram_id = user.id

    # Получаем пользователя
    user_id = user_repo.get_user_id_by_telegram_id(telegram_id)
    if not user_id:
        await update.message.reply_text("❌ Пользователь не найден.")
        return

    # Получаем все ID заметок
    notes = note_repo.get_all_ids_notes(user_id)

    if not notes:
        await update.message.reply_text("📝 У вас пока нет заметок.")
        return

    # Создаем клавиатуру с пагинацией
    keyboard = create_notes_keyboard(notes, page=0, user_id=user_id)

    await update.message.reply_text(
        f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для просмотра:",
        reply_markup=keyboard,
    )


async def handle_edit_note(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка нового текста для редактирования заметки"""
    # Проверяем, находится ли пользователь в режиме редактирования
    note_id = context.user_data.get("editing_note_id")

    if not note_id:
        # Пользователь не редактирует заметку, пропускаем обработку
        return

    user = update.effective_user
    telegram_id = user.id

    # Получаем внутренний ID пользователя из БД
    user_id = user_repo.get_user_id_by_telegram_id(telegram_id)

    if not user_id:
        await update.message.reply_text(
            "❌ Ошибка: пользователь не найден в системе.\n"
            "Пожалуйста, сначала используйте команду /start"
        )
        context.user_data.pop("editing_note_id", None)
        return

    # Проверяем, что заметка существует и принадлежит пользователю
    note = note_repo.get_note(note_id)

    if not note:
        await update.message.reply_text("❌ Заметка не найдена.")
        context.user_data.pop("editing_note_id", None)
        return

    if note["user_id"] != user_id:
        await update.message.reply_text("❌ Вы не можете редактировать чужую заметку.")
        context.user_data.pop("editing_note_id", None)
        return

    # Получаем новый текст заметки
    new_content = update.message.text

    try:
        success = note_repo.update_note(note_id, new_content)

        if success:
            await update.message.reply_text(
                f"✅ Заметка #{note_id} успешно обновлена!\n\n"
                f"📄 Новое содержание:\n{new_content}"
            )
        else:
            await update.message.reply_text(
                f"❌ Ошибка при обновлении заметки #{note_id}."
            )
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка при обновлении заметки: {str(e)}")

    # Очищаем контекст
    context.user_data.pop("editing_note_id", None)
