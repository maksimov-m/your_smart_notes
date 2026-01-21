"""Обработчики callback запросов для inline кнопок."""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from app.config import user_repo, note_repo, MAX_LLM_TEXT_LENGTH, MAX_TTS_TEXT_LENGTH
from app.bot_celery.tasks import text_to_audio, llm_task
from app.core.entities.user import Limits
from app.telegram_bot_handlers.utils import create_notes_keyboard


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка callback запросов для inline кнопок"""
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id
    user = update.effective_user
    telegram_id = user.id

    try:
        user_id = user_repo.get_user_id_by_telegram_id(telegram_id)
    except Exception as e:
        await query.edit_message_text(f"❌ Ошибка базы данных: {str(e)}")
        return

    if not user_id:
        await query.edit_message_text(
            "❌ Ошибка: пользователь не найден в системе.\nПожалуйста, сначала используйте команду /start"
        )
        return

    data = query.data

    # Обработка пагинации для просмотра заметок
    if data.startswith("page_"):
        page = int(data.split("_")[1])
        notes = note_repo.get_all_ids_notes(user_id)
        keyboard = create_notes_keyboard(notes, page, user_id)

        await query.edit_message_text(
            f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для просмотра:",
            reply_markup=keyboard,
        )

    # Обработка пагинации для практических рекомендаций
    elif data.startswith("recommend_page_"):
        page = int(data.split("_")[2])
        notes = note_repo.get_all_ids_notes(user_id)
        keyboard = create_notes_keyboard(
            notes, page, user_id, callback_prefix="recommend"
        )

        await query.edit_message_text(
            f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для получения практических рекомендаций:",
            reply_markup=keyboard,
        )

    # Обработка пагинации для опроса
    elif data.startswith("survey_page_"):
        page = int(data.split("_")[2])
        notes = note_repo.get_all_ids_notes(user_id)
        keyboard = create_notes_keyboard(notes, page, user_id, callback_prefix="survey")

        await query.edit_message_text(
            f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для создания опроса:",
            reply_markup=keyboard,
        )

    # Обработка выбора заметки для просмотра
    elif data.startswith("note_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        if note:
            # Форматируем дату
            created = note["created_at"].strftime("%d.%m.%Y %H:%M")

            # Создаем кнопки для озвучивания, редактирования и удаления
            keyboard = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "🔊 Озвучить", callback_data=f"speak_{note_id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            "✏️ Редактировать", callback_data=f"edit_{note_id}"
                        ),
                        InlineKeyboardButton(
                            "🗑 Удалить", callback_data=f"delete_{note_id}"
                        ),
                    ],
                ]
            )

            await query.edit_message_text(
                f"📄 *Заметка #{note['id']}*\n\n"
                f"{note['content']}\n\n"
                f"📅 Создана: {created}",
                parse_mode="Markdown",
                reply_markup=keyboard,
            )
        else:
            await query.edit_message_text("❌ Заметка не найдена.")

    # Обработка выбора заметки для практических рекомендаций
    elif data.startswith("recommend_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        result, info = user_repo.update_limit(
            telegram_id, Limits.CREATE_RECOMENDATION_LIMIT
        )

        if result:
            if note:
                if len(note["content"]) > MAX_LLM_TEXT_LENGTH:
                    await query.message.reply_text("❌ Объем текста слишком большой.")
                    return
                await query.edit_message_text(
                    "🔄 Генерирую практические рекомендации..."
                )

                try:
                    llm_task.delay(
                        chat_id=query.message.chat_id,
                        name_task="reccomendation",
                        params={"note": note["content"]},
                    )
                except Exception as e:
                    await query.edit_message_text(
                        f"❌ Ошибка при генерации рекомендаций: {str(e)}"
                    )
            else:
                await query.edit_message_text("❌ Заметка не найдена.")
        else:
            if info == "end limit":
                await query.message.reply_text(
                    "❌ У вас кончились лимиты. Завтра они обновятся."
                )
            else:
                await query.message.reply_text("❌ Ошибка подключения.")

    # Обработка выбора заметки для опроса
    elif data.startswith("survey_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        if note:
            if len(note["content"]) > MAX_LLM_TEXT_LENGTH:
                await query.message.reply_text("❌ Объем текста слишком большой.")
                return

            await query.edit_message_text("🔄 Генерирую опрос...")
            result, info = user_repo.update_limit(
                telegram_id, Limits.CREATE_SURVEY_LIMIT
            )

            if result:
                try:
                    llm_task.delay(
                        chat_id=query.message.chat_id,
                        name_task="survey",
                        params={"note": note["content"], "user_id": user_id},
                    )
                except Exception as e:
                    await query.edit_message_text(
                        f"❌ Ошибка при генерации опроса: {str(e)}"
                    )
            else:
                if info == "end limit":
                    await query.message.reply_text(
                        "❌ У вас кончились лимиты. Завтра они обновятся."
                    )
                else:
                    await query.message.reply_text("❌ Ошибка подключения.")

        else:
            await query.edit_message_text("❌ Заметка не найдена.")

    # Обработка удаления заметки
    elif data.startswith("delete_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        if note:
            # Проверяем, что заметка принадлежит пользователю
            if note["user_id"] == user_id:
                success = note_repo.delete_note(note_id)

                if success:
                    await query.edit_message_text("✅ Заметка успешно удалена.")
                else:
                    await query.edit_message_text(
                        f"❌ Ошибка при удалении заметки #{note_id}."
                    )
            else:
                await query.answer(
                    "❌ Вы не можете удалить чужую заметку.", show_alert=True
                )
        else:
            await query.edit_message_text("❌ Заметка не найдена.")

    # Обработка начала редактирования заметки
    elif data.startswith("edit_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        if note:
            # Проверяем, что заметка принадлежит пользователю
            if note["user_id"] == user_id:
                # Сохраняем ID заметки в контекст для последующего редактирования
                context.user_data["editing_note_id"] = note_id

                await query.edit_message_text(
                    f"✏️ *Редактирование заметки*\n\n"
                    f"📄 Текущее содержание:\n{note['content']}\n\n"
                    f"📝 Отправьте новый текст заметки:",
                    parse_mode="Markdown",
                )
            else:
                await query.answer(
                    "❌ Вы не можете редактировать чужую заметку.", show_alert=True
                )
        else:
            await query.edit_message_text("❌ Заметка не найдена.")

    # Обработка озвучивания заметки
    elif data.startswith("speak_"):
        note_id = int(data.split("_")[1])
        note = note_repo.get_note(note_id)

        if note:
            if len(note["content"]) > MAX_TTS_TEXT_LENGTH:
                await query.message.reply_text("❌ Текст слишком длинный.")
                return

            try:
                result, info = user_repo.update_limit(telegram_id, Limits.TTS_LIMIT)
            except Exception as e:
                await query.edit_message_text(
                    f"❌ Ошибка при проверке лимитов: {str(e)}"
                )
                return

            if result:
                await query.answer("🔊 Озвучиваю заметку...")

                # Создаем временный аудио файл
                temp_audio_path = f"temp_tts_{user_id}_{note_id}.wav"

                try:
                    text_to_audio.delay(
                        text=note["content"],
                        output_file_path=temp_audio_path,
                        chat_id=chat_id,
                    )
                    await query.message.reply_text(
                        "✅ Озвучка заметки отправлено в очередь"
                    )
                except Exception as e:
                    await query.message.reply_text(
                        f"❌ Ошибка при озвучивании заметки: {str(e)}"
                    )
            else:
                if info == "end limit":
                    await query.message.reply_text(
                        "❌ У вас кончились лимиты. Завтра они обновятся."
                    )
                else:
                    await query.message.reply_text("❌ Ошибка подключения.")
        else:
            await query.answer("❌ Заметка не найдена.", show_alert=True)
