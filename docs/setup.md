# Setup

## Windows

1. Install Ollama and Docker Desktop.
2. Start Ollama.
3. Pull a model:

   ```bash
   ollama pull qwen2.5:7b
   ```

4. Start Open WebUI:

   ```bash
   docker compose up -d
   ```

5. Open <http://localhost:8080>.

## Linux

1. Install Ollama and Docker Engine.
2. Start Ollama.
3. Pull a model:
4. Run `docker compose up -d`.

## Verify Ollama

```bash
curl http://localhost:11434/api/tags
```

## Verify Open WebUI

Open <http://localhost:8080> and confirm that the Ollama model is available in the model selector.
