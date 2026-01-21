import os
import time
from typing import List

import requests

from app.config import recommendation, summarization, survey


def send_telegram_message(chat_id: int, text: str):
    """Отправляет сообщение в Telegram с обработкой длинных сообщений и ошибок"""
    bot_token = os.getenv("TELEGRAM_API_TOKEN")
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    # Telegram ограничивает сообщения до 4096 символов
    MAX_MESSAGE_LENGTH = 4096

    # Если сообщение слишком длинное, разбиваем на части
    if len(text) > MAX_MESSAGE_LENGTH:
        # Разбиваем по абзацам (двойной перенос строки)
        parts = text.split("\n\n")
        current_part = ""

        for part in parts:
            # Если добавление следующей части превысит лимит, отправляем текущую
            if len(current_part) + len(part) + 2 > MAX_MESSAGE_LENGTH:
                if current_part:
                    _send_single_message(url, chat_id, current_part)
                    current_part = part
                else:
                    # Если одна часть слишком длинная, разбиваем по строкам
                    lines = part.split("\n")
                    temp = ""
                    for line in lines:
                        if len(temp) + len(line) + 1 > MAX_MESSAGE_LENGTH:
                            if temp:
                                _send_single_message(url, chat_id, temp)
                            temp = line
                        else:
                            temp += "\n" + line if temp else line
                    if temp:
                        current_part = temp
            else:
                current_part += "\n\n" + part if current_part else part

        # Отправляем последнюю часть
        if current_part:
            _send_single_message(url, chat_id, current_part)
    else:
        _send_single_message(url, chat_id, text)


def _send_single_message(url: str, chat_id: int, text: str):
    """Отправляет одно сообщение с обработкой ошибок"""
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}

    response = requests.post(url, json=payload)

    if response.status_code != 200:
        # Выводим детальную информацию об ошибке
        try:
            error_info = response.json() if response.content else {}
        except Exception:
            error_info = {
                "error": response.text[:200] if response.text else "Unknown error"
            }

        print(f"Ошибка отправки сообщения: {response.status_code}")
        print(f"Детали ошибки: {error_info}")
        print(f"Длина текста: {len(text)}")
        print(f"Первые 200 символов текста: {text[:200]}")

        # Пробуем отправить без parse_mode, если проблема в Markdown
        if response.status_code == 400:
            payload_no_markdown = {"chat_id": chat_id, "text": text}
            retry_response = requests.post(url, json=payload_no_markdown)
            if retry_response.status_code == 200:
                print("Сообщение отправлено без Markdown форматирования")
                return

        # Повторные попытки
        for i in range(3):
            time.sleep(3)
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                break
            if i == 2:
                # Последняя попытка - без Markdown
                payload_no_markdown = {"chat_id": chat_id, "text": text}
                requests.post(url, json=payload_no_markdown)


def send_telegram_audio(chat_id: int, audio_file):
    bot_token = os.getenv("TELEGRAM_API_TOKEN")
    url = f"https://api.telegram.org/bot{bot_token}/sendVoice"
    files = {"voice": audio_file}
    payload = {"chat_id": chat_id, "caption": "🔊 Озвучка заметки"}
    response = requests.post(url, data=payload, files=files)
    print(response.status_code)


def summarize_notes(notes: List[str]):
    return summarization.summarize_notes(notes)


def reccomendation_note(note: str):
    return recommendation.get_recommendation_for_note(note)


def survey_for_note(note: str):
    return survey.generate_survey(note)
