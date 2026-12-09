"""FastAPI endpoints for the local learning assistant."""

import os
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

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
                model=os.getenv("OLLAMA_MODEL", "llama3.2:1b"),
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

    @application.get("/", response_class=HTMLResponse)
    async def chat_ui() -> str:
        return """
<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Power Platform Learning Agent</title>
  <style>
    :root { color-scheme: dark; font-family: Arial, sans-serif; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #111827; color: #f9fafb; }
    main { max-width: 900px; height: 100vh; margin: auto; display: flex; flex-direction: column; padding: 20px; }
    h1 { margin: 0 0 16px; font-size: 22px; }
    #messages { flex: 1; overflow-y: auto; padding: 12px; background: #1f2937; border-radius: 12px; }
    .message { max-width: 82%; margin: 10px 0; padding: 12px 14px; border-radius: 12px; white-space: pre-wrap; }
    .user { margin-left: auto; background: #2563eb; }
    .assistant { margin-right: auto; background: #374151; }
    form { display: flex; gap: 8px; padding-top: 12px; }
    textarea { flex: 1; min-height: 52px; resize: vertical; border: 1px solid #4b5563; border-radius: 8px; background: #1f2937; color: white; padding: 12px; }
    button { border: 0; border-radius: 8px; padding: 0 20px; background: #2563eb; color: white; cursor: pointer; }
    button:disabled { opacity: .6; cursor: wait; }
  </style>
</head>
<body>
  <main>
    <h1>Power Platform Learning Agent</h1>
    <div id="messages" aria-live="polite"></div>
    <form id="chatForm">
      <textarea id="message" required placeholder="Power Apps veya Power Automate ile ilgili sorunuzu yazın..."></textarea>
      <button id="send" type="submit">Gönder</button>
    </form>
  </main>
  <script>
    const form = document.querySelector('#chatForm');
    const message = document.querySelector('#message');
    const messages = document.querySelector('#messages');
    const send = document.querySelector('#send');

    function addMessage(text, role) {
      const div = document.createElement('div');
      div.className = 'message ' + role;
      div.textContent = text;
      messages.appendChild(div);
      messages.scrollTop = messages.scrollHeight;
    }

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const text = message.value.trim();
      if (!text) return;
      addMessage(text, 'user');
      message.value = '';
      send.disabled = true;
      addMessage('Yanıt hazırlanıyor...', 'assistant');
      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({message: text})
        });
        messages.lastElementChild.remove();
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'İstek başarısız oldu.');
        addMessage(data.answer, 'assistant');
      } catch (error) {
        if (messages.lastElementChild?.textContent === 'Yanıt hazırlanıyor...') messages.lastElementChild.remove();
        addMessage(error.message, 'assistant');
      } finally {
        send.disabled = false;
        message.focus();
      }
    });
  </script>
</body>
</html>
"""

    return application


app = create_app()
