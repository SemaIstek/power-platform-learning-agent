from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.agents import AgentRegistry
from app.main import create_app
from app.models import ChatRequest
from app.orchestrator import Orchestrator
from app.progress_store import ProgressStore


class FakeOllama:
    async def chat(self, system_prompt: str, message: str) -> str:
        assert system_prompt
        return f"Helpful response to: {message}"


@pytest.fixture
def store(tmp_path: Path) -> ProgressStore:
    return ProgressStore(tmp_path / "progress.sqlite3")


@pytest.mark.asyncio
async def test_orchestrator_selects_specialist_and_persists_response(store: ProgressStore) -> None:
    orchestrator = Orchestrator(FakeOllama(), AgentRegistry(), store)

    result = await orchestrator.run(ChatRequest(message="How do I build a Power Automate flow?"))

    assert result.agent == "power-automate-coach"
    assert result.progress.status == "completed"
    assert store.get(result.request_id).message == "Response ready."
    assert store.get_response(result.request_id).answer == result.answer


@pytest.mark.asyncio
async def test_requested_agent_is_respected(store: ProgressStore) -> None:
    orchestrator = Orchestrator(FakeOllama(), AgentRegistry(), store)

    result = await orchestrator.run(ChatRequest(message="Help with formulas", agent="reviewer"))

    assert result.agent == "reviewer"


def test_unknown_progress_returns_404(store: ProgressStore) -> None:
    client = TestClient(create_app(Orchestrator(FakeOllama(), AgentRegistry(), store)))

    response = client.get("/api/progress/not-a-real-request")

    assert response.status_code == 404


def test_openai_compatible_endpoint_routes_to_agent(store: ProgressStore) -> None:
    client = TestClient(create_app(Orchestrator(FakeOllama(), AgentRegistry(), store)))

    response = client.post(
        "/v1/chat/completions",
        json={"model": "power-platform-agent", "messages": [{"role": "user", "content": "Design a canvas app"}]},
    )

    assert response.status_code == 200
    assert response.json()["choices"][0]["message"]["role"] == "assistant"
    assert "Design a canvas app" in response.json()["choices"][0]["message"]["content"]


def test_registry_lists_prompts() -> None:
    registry = AgentRegistry()

    assert {agent.name for agent in registry.list_agents()} == {
        "learning-planner", "power-apps-coach", "power-automate-coach", "reviewer"
    }
    assert "Power Apps" in registry.prompt_for("power-apps-coach")
