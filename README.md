# Power Platform Learning Agent

A personal, local-first learning assistant for Microsoft Power Platform. It combines Ollama, an optional Open WebUI, a lightweight native chat page, specialist prompt personas, and a FastAPI service for orchestration and progress tracking.

## Features

- Local LLM inference with Ollama
- Lightweight native chat interface at `http://localhost:8000`
- Optional Open WebUI chat interface
- Power Apps learning and solution guidance
- Power Automate flow planning and testing guidance
- Specialist selection based on the request, with optional explicit agent selection
- SQLite persistence for request progress
- OpenAI-compatible chat endpoint for connecting Open WebUI to the orchestrator
- No required OpenAI API key; personal data can remain on your machine

## Architecture

```text
Browser → Native FastAPI chat UI (/)
                      ↓
                 FastAPI orchestrator
                      ↓
              Specialist prompt persona
                      ↓
         Ollama on the Windows host
                      ↓
             llama3.2:1b response
                      ↓
                  SQLite progress

Optional: Open WebUI (port 8080) → FastAPI OpenAI endpoint (/v1)
```

## Quick Start

### 1. Install prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine
- [Ollama](https://ollama.com/download)

### 2. Pull a model

```bash
ollama pull llama3.2:1b
```

The included Compose file uses `llama3.2:1b` for lower memory use. You can use another installed model by changing `OLLAMA_MODEL` in `docker-compose.yml` and pulling it with `ollama pull <model-name>`.

### 3. Start the project

The native chat UI and FastAPI service are sufficient for normal use:

```bash
docker compose up --build -d learning-api
```

Open <http://localhost:8000>. The Swagger documentation is available at <http://localhost:8000/docs>.

Open WebUI is optional. It requires more memory and can be started separately:

```bash
docker compose up --build -d open-webui
```

It is then available at <http://localhost:8080>. Detailed connection notes are in [`examples/open-webui-connection.md`](examples/open-webui-connection.md).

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

## Stop and restart

Stop the project containers without deleting volumes:

```bash
docker compose stop
```

Start them again:

```bash
docker compose start
```

Remove project containers and the Compose network, while keeping named volumes:

```bash
docker compose down
```

Recreate and start the API and native chat UI later:

```bash
docker compose up --build -d learning-api
```
