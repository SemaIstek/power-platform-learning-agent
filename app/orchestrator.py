"""Select a specialist, call Ollama, and persist request progress."""

from uuid import uuid4

from app.agents import AgentRegistry
from app.models import ChatRequest, ChatResponse
from app.ollama_client import OllamaClient
from app.progress_store import ProgressStore


class Orchestrator:
    def __init__(self, ollama: OllamaClient, registry: AgentRegistry, store: ProgressStore) -> None:
        self.ollama = ollama
        self.registry = registry
        self.store = store

    async def run(self, request: ChatRequest) -> ChatResponse:
        agent = self.registry.choose(request.message, request.agent)
        request_id = str(uuid4())
        self.store.update(request_id, agent.name, "running", "Request accepted; waiting for the local model.")
        try:
            answer = await self.ollama.chat(self.registry.prompt_for(agent.name), request.message)
        except Exception as exc:
            self.store.update(request_id, agent.name, "failed", "The model request failed.")
            raise exc
        completed = self.store.update(request_id, agent.name, "completed", "Response ready.")
        response = ChatResponse(request_id=request_id, agent=agent.name, answer=answer, progress=completed)
        self.store.update(request_id, agent.name, "completed", "Response ready.", response)
        return response
