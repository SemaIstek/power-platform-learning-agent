"""API and domain models."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=20_000)
    agent: str | None = None


class Progress(BaseModel):
    request_id: str
    agent: str
    status: Literal["running", "completed", "failed"]
    message: str
    updated_at: datetime


class ChatResponse(BaseModel):
    request_id: str
    agent: str
    answer: str
    progress: Progress


class OpenAIMessage(BaseModel):
    role: str
    content: str


class OpenAIChatRequest(BaseModel):
    model: str = "power-platform-agent"
    messages: list[OpenAIMessage] = Field(min_length=1)
    temperature: float | None = None
    stream: bool = False


class OpenAIChoice(BaseModel):
    index: int
    message: OpenAIMessage
    finish_reason: str = "stop"


class OpenAIChatResponse(BaseModel):
    id: str
    object: Literal["chat.completion"] = "chat.completion"
    created: int
    model: str
    choices: list[OpenAIChoice]
