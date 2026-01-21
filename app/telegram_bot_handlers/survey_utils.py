from telegram import Bot, Update
from telegram.ext import ContextTypes

from app.config import note_repo, user_repo


async def send_next_question_with_bot(bot: Bot, user_id: int, chat_id: int) -> None:
    """Отправляет следующий вопрос опроса (версия для Celery)"""
    survey_state = note_repo.get_survey_state(user_id)

    if not survey_state:
        return

    survey_questions = survey_state["questions"]
    current_question = survey_state["current_question"]

    if current_question < len(survey_questions):
        question_data = survey_questions[current_question]
        total_questions = len(survey_questions)

        await bot.send_poll(
            chat_id=chat_id,
            question=f"Вопрос {current_question + 1}/{total_questions}: {question_data['question']}",
            options=[option[:100] for option in question_data["options"]],
            type="quiz",
            correct_option_id=question_data["correct_option_index"],
            explanation=question_data["explanation"],
            is_anonymous=False,
        )
    else:
        # Все вопросы закончились
        await bot.send_message(
            chat_id=chat_id, text="✅ Опрос завершен! Отличная работа! 🎉"
        )
        note_repo.clear_survey_state(user_id)


async def send_next_question(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> None:
    """Отправляет следующий вопрос опроса"""
    user_id = user_repo.get_user_id_by_telegram_id(chat_id)
    if not user_id:
        return

    survey_state = note_repo.get_survey_state(user_id)
    if not survey_state:
        return

    survey_questions = survey_state["questions"]
    current_question = survey_state["current_question"]

    if current_question < len(survey_questions):
        question_data = survey_questions[current_question]
        total_questions = len(survey_questions)

        await context.bot.send_poll(
            chat_id=chat_id,
            question=f"Вопрос {current_question + 1}/{total_questions}: {question_data['question']}",
            options=[option[:100] for option in question_data["options"]],
            type="quiz",
            correct_option_id=question_data["correct_option_index"],
            explanation=question_data["explanation"],
            is_anonymous=False,
        )
    else:
        # Все вопросы закончились
        await context.bot.send_message(
            chat_id=chat_id, text="✅ Опрос завершен! Отличная работа! 🎉"
        )
        note_repo.clear_survey_state(user_id)


async def handle_poll_answer(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Обработка ответа на вопрос опроса"""
    user_id = user_repo.get_user_id_by_telegram_id(update.effective_user.id)
    if not user_id:
        return

    survey_state = note_repo.get_survey_state(user_id)
    if not survey_state:
        return

    # Увеличиваем счетчик текущего вопроса
    note_repo.increment_survey_question(user_id)

    # Отправляем следующий вопрос
    await send_next_question(context, update.effective_user.id)
