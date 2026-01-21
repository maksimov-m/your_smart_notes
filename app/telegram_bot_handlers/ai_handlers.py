"""Обработчики для AI функций (суммаризация, рекомендации, опросы)."""

from telegram import Update
from telegram.ext import ContextTypes

from app.config import note_use_cases, user_repo, note_repo
from app.bot_celery.tasks import llm_task
from app.telegram_bot_handlers.utils import create_notes_keyboard


async def summarization_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Суммаризация всех заметок пользователя"""
    user = update.effective_user
    telegram_id = user.id

    # Получаем пользователя
    user_obj = user_repo.get_user_by_telegram_id(telegram_id)
    if not user_obj:
        await update.message.reply_text("❌ Пользователь не найден.")
        return

    # Получаем все заметки пользователя
    notes = note_use_cases.get_notes(user_obj)

    if not notes:
        await update.message.reply_text("📝 У вас пока нет заметок для суммаризации.")
        return

    await update.message.reply_text("🔄 Генерирую суммаризацию всех заметок...")

    try:
        # Конвертируем Note объекты в строки
        notes_texts = [note.text for note in notes]
        # Используем summarization для суммаризации всех заметок
        chat_id = update.effective_chat.id
        llm_task.delay(
            chat_id=chat_id, name_task="summarize", params={"notes": notes_texts}
        )
    except Exception as e:
        await update.message.reply_text(
            f"❌ Ошибка при генерации суммаризации: {str(e)}"
        )


async def get_practical_recommendation(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    """Получить практические рекомендации - выбор заметки"""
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
    keyboard = create_notes_keyboard(
        notes, page=0, user_id=user_id, callback_prefix="recommend"
    )

    await update.message.reply_text(
        f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для получения практических рекомендаций:",
        reply_markup=keyboard,
    )


async def get_survey_for_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Создать опрос по заметке - выбор заметки"""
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
    keyboard = create_notes_keyboard(
        notes, page=0, user_id=user_id, callback_prefix="survey"
    )

    await update.message.reply_text(
        f"📚 Ваши заметки (всего: {len(notes)}):\n\nВыберите заметку для создания опроса:",
        reply_markup=keyboard,
    )
