"""Утилиты для работы с хендлерами."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.config import note_repo, NOTE_BUTTON_PREVIEW_LENGTH, NOTES_PER_PAGE


def create_notes_keyboard(notes, page, user_id, callback_prefix="note"):
    """Создает inline клавиатуру с заметками и пагинацией"""
    keyboard = []

    # Вычисляем индексы для текущей страницы
    start_idx = page * NOTES_PER_PAGE
    end_idx = start_idx + NOTES_PER_PAGE
    page_notes = notes[start_idx:end_idx]

    # Добавляем кнопки с заметками
    for note in page_notes:
        note_data = note_repo.get_note(note)
        if note_data:
            # Берем первые NOTE_BUTTON_PREVIEW_LENGTH символов содержимого для кнопки
            preview = note_data["content"][:NOTE_BUTTON_PREVIEW_LENGTH]
            if len(note_data["content"]) > NOTE_BUTTON_PREVIEW_LENGTH:
                preview += "..."
            keyboard.append(
                [
                    InlineKeyboardButton(
                        preview, callback_data=f"{callback_prefix}_{note}"
                    )
                ]
            )

    # Добавляем кнопки пагинации
    nav_buttons = []
    page_prefix = f"{callback_prefix}_page" if callback_prefix != "note" else "page"
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton("◀️ Назад", callback_data=f"{page_prefix}_{page - 1}")
        )
    if end_idx < len(notes):
        nav_buttons.append(
            InlineKeyboardButton("Вперед ▶️", callback_data=f"{page_prefix}_{page + 1}")
        )

    if nav_buttons:
        keyboard.append(nav_buttons)

    return InlineKeyboardMarkup(keyboard)
