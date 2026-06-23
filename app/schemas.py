from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional

class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000, description="Текст для анализа")

    @field_validator('text')
    @classmethod
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Текст не может быть пустым или содержать только пробелы')
        return v.strip()

class AnalyzeResponse(BaseModel):
    result: str
    score: float

class HistoryItem(BaseModel):
    id: int
    input_text: str
    result_text: str
    model_name: str
    created_at: datetime

    class Config:
        from_attributes = True