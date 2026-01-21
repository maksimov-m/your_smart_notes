from dataclasses import dataclass
from typing import List
from enum import Enum

from app.core.entities.note import Note


class Limits(Enum):
    TTS_LIMIT = "tts_limit"
    STT_LIMIT = "stt_limit"
    SUMMARIZATION_LIMIT = "create_summarization_limit"
    CREATE_SURVEY_LIMIT = "create_survey_limit"
    CREATE_RECOMENDATION_LIMIT = "create_recomendation_limit"


@dataclass
class User:
    user_id: int
    notes: List[Note]
    tts_limit: int
    stt_limit: int
    create_summarization_limit: int
    create_survey_limit: int
    create_recomendation_limit: int
