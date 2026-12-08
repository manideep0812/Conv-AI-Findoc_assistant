
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


class ModelError(RuntimeError):
    pass


class OllamaClient:

    def __init__(self):
        self.base_url = os.getenv(
            "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
        ).rstrip("/")

        self.model = os.getenv(
            "OLLAMA_MODEL", "qwen2.5:3b"
        )

        self.timeout = 120

    def chat(self, messages, response_format=None, temperature=0.1):

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 4096
            }
        }

        if response_format is not None:
            payload["format"] = response_format

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

        except requests.exceptions.Timeout as exc:
            raise ModelError("Ollama request timed out.") from exc

        except requests.exceptions.ConnectionError as exc:
            raise ModelError("Unable to connect to Ollama.") from exc

        except requests.exceptions.RequestException as exc:
            raise ModelError(f"Ollama request failed: {exc}") from exc

        try:
            result = response.json()
            content = result["message"]["content"]

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Empty or invalid model response")

            return content

        except (ValueError, KeyError, TypeError) as exc:
            raise ModelError("Invalid response from Ollama.") from exc
