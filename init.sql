CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_limits (
    telegram_id BIGINT NOT NULL,
    date_limit DATE NOT NULL,
    tts_limit INTEGER DEFAULT 5,
    stt_limit INTEGER DEFAULT 5,
    create_summarization_limit INTEGER DEFAULT 5,
    create_survey_limit INTEGER DEFAULT 5,
    create_recomendation_limit INTEGER DEFAULT 5,
    PRIMARY KEY (telegram_id, date_limit),
    FOREIGN KEY (telegram_id) REFERENCES users(telegram_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS survey_state (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    questions JSONB NOT NULL,
    current_question INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notes_user_id ON notes(user_id);
CREATE INDEX idx_users_telegram_id ON users(telegram_id);
CREATE INDEX IF NOT EXISTS idx_survey_state_user_id ON survey_state(user_id);