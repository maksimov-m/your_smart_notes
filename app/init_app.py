"""Инициализация обработчиков бота."""

from typing import Any

from apscheduler.schedulers.background import BackgroundScheduler
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    PollAnswerHandler,
    filters,
)

from app.config import user_repo
from app.telegram_bot_handlers.ai_handlers import (
    get_practical_recommendation,
    get_survey_for_note,
    summarization_notes,
)
from app.telegram_bot_handlers.callbacks import handle_callback
from app.telegram_bot_handlers.commands import cancel, start
from app.telegram_bot_handlers.note_handlers import (
    get_notes,
    handle_edit_note,
    receive_note,
    save_note_command,
)
from app.telegram_bot_handlers.survey_utils import handle_poll_answer


def reset_limits():
    print("run cron - resetting all user limits to 5")
    # Используем адаптер из config
    success = user_repo.reset_all_limits()
    if success:
        print("✅ All user limits have been reset to 5")
    else:
        print("❌ Error occurred while resetting limits")


def init_handlers(app: Any):
    # Обработчик команды /start
    app.add_handler(CommandHandler("start", start))

    # ConversationHandler для сохранения заметок
    save_note_handler = ConversationHandler(
        entry_points=[CommandHandler("save_note", save_note_command)],
        states={
            1: [  # WAITING_FOR_NOTE constant
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_note),
                MessageHandler(filters.VOICE, receive_note),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.COMMAND, cancel),
        ],
    )

    app.add_handler(save_note_handler)

    # Обработчик команды /get_notes
    app.add_handler(CommandHandler("get_notes", get_notes))

    # Обработчик команды /summarization_notes
    app.add_handler(CommandHandler("summarization_notes", summarization_notes))

    # Обработчик команды /get_practic_recomendation
    app.add_handler(
        CommandHandler("practic_recomendation", get_practical_recommendation)
    )

    # Обработчик команды /get_survey_for_note
    app.add_handler(CommandHandler("survey", get_survey_for_note))

    # Обработчик ответов на опросы
    app.add_handler(PollAnswerHandler(handle_poll_answer))

    # Обработчик для редактирования заметок (должен быть перед CallbackQueryHandler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit_note))

    # Обработчик inline кнопок
    app.add_handler(CallbackQueryHandler(handle_callback))


def init_cron():
    scheduler = BackgroundScheduler()
    scheduler.add_job(reset_limits, "cron", hour=12, minute=39)  # Запуск в 00:00

    scheduler.start()
