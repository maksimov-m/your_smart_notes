# Your Smart Notes 🤖

Telegram-бот для умного управления заметками с поддержкой AI-функций. 

👨‍💻 Автор: **[@maks_it_ai](https://t.me/maks_it_ai)**

## 📋 Функции

- **📝 Сохранение заметок** — принимает текстовые и голосовые сообщения
- **🔍 Просмотр заметок** — список всех сохраненных заметок с пагинацией
- **📚 Суммаризация** — автоматическое создание краткого резюме всех заметок
- **💡 Практические рекомендации** — генерация практических советов на основе заметок
- **📊 Опросы** — создание тестовых вопросов для проверки знаний по заметкам
- **🎤 Распознавание речи** — автоматическая транскрибация голосовых сообщений
- **🔊 Синтез речи** — преобразование текста в голосовое сообщение

## 🛠 Технологии

- Python 3.11+
- PostgreSQL — база данных
- Redis — брокер сообщений для Celery
- Celery — асинхронная обработка задач
- OpenRouter API — интеграция с LLM
- Whisper — распознавание речи
- VITS — синтез речи

## 🚀 Запуск

### Через Python

1. **Установите зависимости:**
   ```bash
   pip install -r app/requirements.txt
   ```

2. **Настройте переменные окружения:**
   Создайте файл `.env` в корне проекта:
   ```env
   TELEGRAM_API_TOKEN=your_telegram_bot_token
   OPENROUTER_API_KEY=your_openrouter_api_key
   OPENROUTER_MODEL_NAME=your_model_name
   DATABASE_URL=postgresql://postgres:postgres123@localhost:5433/postgres
   REDIS_URL=redis://localhost:6379/0
   ```

3. **Скачайте необходимые модели:**
   
   Создайте папку `app/models` и скачайте в неё следующие модели:
   
   - **Whisper Small** (для распознавания речи):
     - Папка: `app/models/faster-whisper-small`
     - Ссылка: https://huggingface.co/guillaumekln/faster-whisper-small
   
   - **VITS TTS Russian** (для синтеза речи):
     - Папка: `app/models/tts_ru_free_hf_vits_low_multispeaker`
     - Ссылка: https://huggingface.co/utrobinmv/tts_ru_free_hf_vits_low_multispeaker
     - Примечание: в папке должен быть файл `model.onnx`

4. **Запустите PostgreSQL и Redis:**
   ```bash
   docker-compose up -d postgres redis
   ```

5. **Запустите Celery worker (в отдельном терминале):**
   ```bash
   cd app/bot_celery
   celery -A tasks worker --loglevel=info --concurrency=3
   ```

6. **Запустите бота:**
   ```bash
   python main.py
   ```

### Через Docker

1. **Создайте файл `.env`** с переменными окружения (см. выше)

2. **Скачайте необходимые модели** (см. шаг 3 выше)

3. **Запустите все сервисы:**
   ```bash
   docker-compose up -d
   ```

   Это запустит:
   - PostgreSQL (порт 5433)
   - Redis (порт 6379)
   - Telegram бот
   - Celery worker
   - Adminer для управления БД (порт 8888)

4. **Проверьте логи:**
   ```bash
   docker-compose logs -f bot
   ```

## 🧪 Тестирование

### Запуск тестов

```bash
python -m pytest tests/ -v
```

### Запуск с покрытием кода

```bash
python -m pytest tests/ --cov=app --cov-report=html
```

### Структура тестов

- `tests/test_entities.py` — тесты для сущностей (Note, User, Limits)
- `tests/test_note_cases.py` — тесты для NoteUseCases
- `tests/test_user_cases.py` — тесты для UserUseCases
- `tests/test_adapters.py` — тесты для адаптеров (Summarization, Recommendation, Survey)

## 📁 Структура проекта

```
smart_note/
├── app/
│   ├── adapters/          # Адаптеры для внешних сервисов
│   ├── bot_celery/        # Celery задачи
│   ├── core/              # Бизнес-логика (entities, repositories, use cases)
│   ├── telegram_bot_handlers/  # Обработчики Telegram бота
│   └── config.py          # Конфигурация приложения
├── tests/                 # Тесты
├── docker-compose.yml     # Docker Compose конфигурация
├── Dockerfile            # Docker образ
├── main.py               # Точка входа
└── README.md
```

## 📝 Команды бота

- `/start` — приветствие и описание возможностей
- `/save_note` — сохранить новую заметку
- `/get_notes` — получить список всех заметок
- `/summarization_notes` — суммаризация всех заметок
- `/practic_recomendation` — получить практические рекомендации
- `/survey` — создать опрос по заметке
- `/cancel` — отменить текущую операцию

Ссылка видео-демонстрацию бота [здесь](https://rutube.ru/video/581446eae99076705965af45119f58c7/?r=wd)

## 🔧 Требования

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker и Docker Compose (для запуска через Docker)
