"""FastAPI endpoints for the local learning assistant."""

import os
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from app.agents import AgentRegistry
from app.models import (
    ChatRequest,
    ChatResponse,
    OpenAIChatRequest,
    OpenAIChatResponse,
    OpenAIChoice,
    OpenAIMessage,
    Progress,
)
from app.ollama_client import OllamaClient, OllamaError
from app.orchestrator import Orchestrator
from app.progress_store import ProgressStore


def create_app(orchestrator: Orchestrator | None = None) -> FastAPI:
    if orchestrator is None:
        store = ProgressStore(os.getenv("DATABASE_PATH", "data/progress.sqlite3"))
        orchestrator = Orchestrator(
            ollama=OllamaClient(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            ),
            registry=AgentRegistry(),
            store=store,
        )
    application = FastAPI(title="Power Platform Learning Agent API", version="0.1.0")
    application.state.orchestrator = orchestrator

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/api/agents")
    async def agents() -> list[dict[str, str]]:
        return [agent.__dict__ for agent in orchestrator.registry.list_agents()]

    @application.post("/api/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest) -> ChatResponse:
        try:
            return await orchestrator.run(request)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except OllamaError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @application.get("/api/progress/{request_id}", response_model=Progress)
    async def progress(request_id: str) -> Progress:
        result = orchestrator.store.get(request_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Progress record not found.")
        return result

    @application.get("/v1/models")
    async def models() -> dict[str, object]:
        return {"object": "list", "data": [{"id": "power-platform-agent", "object": "model", "owned_by": "local"}]}

    @application.post("/v1/chat/completions", response_model=OpenAIChatResponse)
    async def openai_chat(request: OpenAIChatRequest) -> OpenAIChatResponse:
        if request.stream:
            raise HTTPException(status_code=400, detail="Streaming responses are not supported.")
        user_messages = [message.content for message in request.messages if message.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=422, detail="At least one user message is required.")
        # The model selector is a stable Open WebUI label; the orchestrator picks the specialist.
        try:
            result = await orchestrator.run(ChatRequest(message=user_messages[-1]))
        except OllamaError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return OpenAIChatResponse(
            id=f"chatcmpl-{uuid4().hex}",
            created=int(time.time()),
            model=request.model,
            choices=[OpenAIChoice(index=0, message=OpenAIMessage(role="assistant", content=result.answer))],
        )

    return application


app = create_app()
