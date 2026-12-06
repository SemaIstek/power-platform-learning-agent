# Power Platform Learning Agent

A personal, local-first learning assistant for Microsoft Power Platform. It combines Ollama, Open WebUI, structured learning plans, and specialist AI personas for Power Apps, Power Automate, and testing.

## Features

- Local LLM inference with Ollama
- Open WebUI chat interface
- Power Apps learning and solution guidance
- Power Automate flow planning and testing guidance
- Weekly progress summaries
- No required OpenAI API key
- Personal data can remain on your machine

## Architecture

```text
Open WebUI → Ollama → Specialist prompt personas
                  └→ optional local tools and SQLite later
```

## Quick Start

### 1. Install prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
- [Ollama](https://ollama.com/download)

### 2. Pull a model

```bash
ollama pull qwen2.5:7b
```

For smaller hardware, use:

```bash
ollama pull phi4-mini
```

### 3. Start Open WebUI

```bash
ollama pull qwen2.5:7b
docker run -d --name open-webui \
  --network host \
  -v open-webui:/app/backend/data \
  -e OLLAMA_BASE_URL=http://127.0.0.1:11434 \
  ghcr.io/open-webui/open-webui:main
```

Open <http://localhost:8080> in your browser.

### 4. Add agent personas

Open WebUI → Workspace → Models → Add Model, or create separate assistants with the prompts in `prompts/`.

## Recommended Initial Agents

| Agent | Purpose |
|---|---|
| Learning Planner | Break a goal into small, measurable tasks |
| Power Apps Coach | Suggest screens, data sources, formulas, and UX |
| Power Automate Coach | Design triggers, actions, conditions, and tests |
| Reviewer | Identify missing steps, risks, and unclear assumptions |
| Progress Reporter | Summarize weekly progress and recommend next tasks |

## Repository Structure

```text
.
├── prompts/                  # Agent personas
├── docs/                     # Setup and usage guides
├── examples/                 # Learning plans and flow examples
├── docker-compose.yml        # Optional local container setup
└── README.md
```

## Security

- Do not share credentials or personal tenant data in prompts.
- Redact real users, emails, and private identifiers.
- Review generated flows before using them in a production environment.
- Treat agent output as guidance, not production-ready implementation.

## License

MIT
