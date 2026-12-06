"""Load specialist personas from the repository's prompts directory."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Agent:
    name: str
    prompt_file: str
    description: str


class AgentRegistry:
    def __init__(self, prompts_dir: Path | None = None) -> None:
        self.prompts_dir = prompts_dir or Path(__file__).resolve().parents[1] / "prompts"
        self._agents = {
            agent.name: agent
            for agent in (
                Agent("learning-planner", "learning-planner.md", "Creates practical learning plans."),
                Agent("power-apps-coach", "power-apps-coach.md", "Guides Power Apps design and formulas."),
                Agent("power-automate-coach", "power-automate-coach.md", "Guides Power Automate flows and tests."),
                Agent("reviewer", "reviewer.md", "Reviews plans for gaps, risks, and tests."),
            )
        }

    def list_agents(self) -> list[Agent]:
        return list(self._agents.values())

    def get(self, name: str) -> Agent:
        try:
            agent = self._agents[name]
        except KeyError as exc:
            raise ValueError(f"Unknown agent '{name}'. Available agents: {', '.join(self._agents)}") from exc
        if not (self.prompts_dir / agent.prompt_file).is_file():
            raise FileNotFoundError(f"Prompt file not found: {self.prompts_dir / agent.prompt_file}")
        return agent

    def prompt_for(self, name: str) -> str:
        agent = self.get(name)
        return (self.prompts_dir / agent.prompt_file).read_text(encoding="utf-8")

    def choose(self, message: str, requested_agent: str | None = None) -> Agent:
        if requested_agent:
            return self.get(requested_agent)
        text = message.casefold()
        if any(word in text for word in ("flow", "power automate", "trigger", "connector")):
            return self.get("power-automate-coach")
        if any(word in text for word in ("power apps", "canvas app", "formula", "screen", "gallery")):
            return self.get("power-apps-coach")
        if any(word in text for word in ("review", "reviewer", "check this", "risks")):
            return self.get("reviewer")
        return self.get("learning-planner")
