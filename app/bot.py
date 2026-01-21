"""Главный файл телеграм бота - точка входа и регистрация обработчиков"""

import os

from telegram.ext import ApplicationBuilder

from app.init_app import init_handlers, init_cron


def main() -> None:
    """Запуск бота"""
    app = ApplicationBuilder().token(os.getenv("TELEGRAM_API_TOKEN")).build()

    init_handlers(app=app)
    init_cron()

    app.run_polling()


if __name__ == "__main__":
    main()
