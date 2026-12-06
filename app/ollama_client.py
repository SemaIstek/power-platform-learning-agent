"""Minimal asynchronous client for Ollama's native chat API."""

import httpx


class OllamaError(RuntimeError):
    """Raised when Ollama cannot complete a chat request."""


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b", timeout: float = 120.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def chat(self, system_prompt: str, message: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "stream": False,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": message},
                        ],
                    },
                )
                response.raise_for_status()
                content = response.json().get("message", {}).get("content")
                if not isinstance(content, str) or not content.strip():
                    raise OllamaError("Ollama returned an empty or invalid response.")
                return content
        except OllamaError:
            raise
        except (httpx.HTTPError, ValueError) as exc:
            raise OllamaError(f"Could not get a response from Ollama at {self.base_url}.") from exc
