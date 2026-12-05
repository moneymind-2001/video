from pydantic import BaseModel, Field
from typing import Literal

class VideoRequest(BaseModel):
    topic: str = Field(min_length=4, max_length=300)
    language: Literal["fr", "ht", "pt-BR", "en", "es"] = "fr"
    duration_seconds: int = Field(default=60, ge=60, le=90)

class VideoResponse(BaseModel):
    status: str
    script: dict
    video_path: str
    audio_path: str
