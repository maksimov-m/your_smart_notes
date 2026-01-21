"""Базовые команды бота."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from app.config import user_repo


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start - приветствие и описание возможностей бота"""
    # Получаем данные пользователя
    user = update.effective_user
    telegram_id = user.id
    username = user.username

    # Сохраняем пользователя в базу данных
    is_new_user = user_repo.save_user(telegram_id=telegram_id, username=username)

    # Формируем приветственное сообщение
    greeting = "Добро пожаловать" if is_new_user else "С возвращением"

    welcome_message = f"""
👋 {greeting}, {user.first_name}!

Я — твой умный помощник по заметкам. Вот что я умею:

📝 *Запоминать заметки (понимаю текст и голос)
/save_note*

🔍 *Выдавать сохраненные заметки
/get_notes*

📚 *Суммаризировать заметки (пока по всем заметкам)
/summarization_notes*

💡 *Давать практические советы по применению заметок
/practic_recomendation*

💡 *Создавать опрос по заметке
/survey*
    """
    await update.message.reply_text(welcome_message, parse_mode="Markdown")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена операции"""
    await update.message.reply_text("Операция отменена.")
    return ConversationHandler.END
