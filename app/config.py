"""Application configuration constants."""

from dotenv import load_dotenv

from app.adapters.postgres.postgres_db import PostgresDB
from app.adapters.postgres.postgres_note_adapter import PostgresNoteAdapter
from app.adapters.postgres.postgres_user_adapter import PostgresUserAdapter
from app.adapters.transcription.whisper_transcription import WhisperTranscription
from app.adapters.tts.vits_tts import VitsTTS
from app.adapters.use_cases.summarization_note_adapter import SummarizationNoteAdapter
from app.adapters.use_cases.practical_recommendation_adapter import (
    PracticalRecommendationAdapter,
)
from app.adapters.use_cases.survey_adapter import SurveyAdapter
from app.adapters.llm.openrouter_llm import OpenRouterLLM

# Use cases and repositories
from app.core.use_cases.note_cases import NoteUseCases
from app.core.use_cases.user_cases import UserUseCases

# Load environment variables
load_dotenv()

# Database instance
db = PostgresDB()

# Repository layer
note_repo = PostgresNoteAdapter(db)
user_repo = PostgresUserAdapter(db)

# Services
transcription = WhisperTranscription()
tts = VitsTTS()
llm = OpenRouterLLM()

# LLM use case adapters
summarization = SummarizationNoteAdapter(llm)
recommendation = PracticalRecommendationAdapter(llm)
survey = SurveyAdapter(llm)

# Use cases
note_use_cases = NoteUseCases(note_repo)
user_use_cases = UserUseCases(user_repo)

# Application constants
WAITING_FOR_NOTE = 1
NOTES_PER_PAGE = 5

# Text length limits
MAX_TTS_TEXT_LENGTH = 600  # Maximum characters for text-to-speech
MAX_LLM_TEXT_LENGTH = (
    2000  # Maximum characters for LLM operations (recommendations, surveys)
)
MAX_TTS_MODEL_LENGTH = 500  # Maximum characters for TTS model processing
NOTE_PREVIEW_LENGTH = 100  # Characters for note preview in messages
NOTE_BUTTON_PREVIEW_LENGTH = 50  # Characters for note preview in buttons

# Audio limits
MAX_STT_AUDIO_DURATION = 60  # Maximum audio duration in seconds for speech-to-text
