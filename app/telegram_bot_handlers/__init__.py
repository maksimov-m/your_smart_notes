"""Пакет с обработчиками для телеграм бота"""

from app.telegram_bot_handlers.commands import start, cancel
from app.telegram_bot_handlers.note_handlers import (
    save_note_command,
    receive_note,
    get_notes,
    handle_edit_note,
)
from app.telegram_bot_handlers.ai_handlers import (
    summarization_notes,
    get_practical_recommendation,
    get_survey_for_note,
)
from app.telegram_bot_handlers.callbacks import handle_callback
from app.telegram_bot_handlers.utils import create_notes_keyboard
from app.telegram_bot_handlers.survey_utils import (
    handle_poll_answer,
    send_next_question,
)
from app.config import (
    db,
    transcription,
    tts,
    llm,
    summarization,
    recommendation,
    survey,
    WAITING_FOR_NOTE,
    NOTES_PER_PAGE,
)

__all__ = [
    # Commands
    "start",
    "cancel",
    # Notes
    "save_note_command",
    "receive_note",
    "get_notes",
    "handle_edit_note",
    "create_notes_keyboard",
    # AI Features
    "summarization_notes",
    "get_practical_recommendation",
    "get_survey_for_note",
    # Callbacks
    "handle_callback",
    # Survey
    "send_next_question",
    "handle_poll_answer",
    # Shared
    "db",
    "transcription",
    "tts",
    "llm",
    "summarization",
    "recommendation",
    "survey",
    "WAITING_FOR_NOTE",
    "NOTES_PER_PAGE",
]
