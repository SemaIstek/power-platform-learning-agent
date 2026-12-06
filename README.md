# Power Platform Learning Agent

A personal, local-first learning assistant for Microsoft Power Platform. It combines Ollama, Open WebUI, specialist prompt personas, and a small FastAPI service for orchestration and progress tracking.

## Features

- Local LLM inference with Ollama
- Open WebUI chat interface
- Power Apps learning and solution guidance
- Power Automate flow planning and testing guidance
- Specialist selection based on the request, with optional explicit agent selection
- SQLite persistence for request progress
- OpenAI-compatible chat endpoint for connecting Open WebUI to the orchestrator
- No required OpenAI API key; personal data can remain on your machine

## Architecture

```text
Open WebUI → FastAPI orchestrator → specialist prompt → Ollama
                         └→ SQLite progress store
```

## Quick Start

### 1. Install prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
- [Ollama](https://ollama.com/download)

### 2. Pull a model

```bash
ollama pull qwen2.5:7b
```

For smaller hardware, use `phi4-mini` and set `OLLAMA_MODEL=phi4-mini` in `docker-compose.yml`.

### 3. Start the API and Open WebUI

```bash
docker compose up --build -d
```

Open <http://localhost:8080>. Open WebUI is configured to connect to the local Ollama service and the `power-platform-agent` API model. Detailed connection notes are in [`examples/open-webui-connection.md`](examples/open-webui-connection.md).

### 4. Use the API

```bash
curl -X POST http://localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Create a beginner Power Apps learning plan"}'
```

Set `"agent"` to `learning-planner`, `power-apps-coach`, `power-automate-coach`, or `reviewer` to choose a specialist explicitly. The response includes a `request_id`; retrieve its latest state at `GET /api/progress/{request_id}`. Interactive API docs are available at <http://localhost:8000/docs>.

### Run locally without Docker

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Set `OLLAMA_BASE_URL` if Ollama is not available at `http://localhost:11434`. SQLite data defaults to `data/progress.sqlite3`.

## Recommended Initial Agents

| Agent | Purpose |
|---|---|
| Learning Planner | Break a goal into small, measurable tasks |
| Power Apps Coach | Suggest screens, data sources, formulas, and UX |
| Power Automate Coach | Design triggers, actions, conditions, and tests |
| Reviewer | Identify missing steps, risks, and unclear assumptions |

## Repository Structure

```text
.
├── app/                       # API, Ollama client, agents, orchestration, and progress store
├── prompts/                   # Agent personas
├── tests/                     # Basic API and orchestration tests
├── docs/                      # Setup and usage guides
├── examples/                  # Learning plans and integration examples
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Tests

```bash
pip install -r requirements.txt
pytest
```

## Security

- This first API version is intended for local development and does not provide authentication or TLS. Do not expose port 8000 to untrusted networks.
- The Open WebUI API key in Compose is a placeholder; the API does not validate it.
- Do not share credentials or personal tenant data in prompts.
- Redact real users, emails, and private identifiers.
- Review generated flows before using them in a production environment.
- Treat agent output as guidance, not production-ready implementation.

## License

MIT
