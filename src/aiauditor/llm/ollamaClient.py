from pathlib import Path
from typing import Any

import httpx

from aiauditor.config import settings

# Constantes compartidas por el cliente y los agentes
LLM_CHAT_PATH = settings.llm_chat_path
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
# Ubicación del direcotrio de prompts
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


class OllamaClient:
    # Constructor que guarda la conexión base (URL, modelo y timeout) desde .env
    def __init__(
        self,
        base_url: str = settings.llm_base_url,
        model: str = settings.llm_model,
        timeout: float = 300.0,
    ) -> None:
        if not base_url or not model:
            raise ValueError("Faltan LLM_BASE_URL o LLM_MODEL en la configuración.")

        # Endpoint del LLM
        self.endpoint = f"{base_url.rstrip('/')}{LLM_CHAT_PATH}"
        self.model = model
        self.timeout = timeout

    # Envía los mensajes a POST /api/chat forzando el esquema JSON de Pydantic
    def llamar_ollama(
        self,
        messages: list[dict[str, str]],
        response_schema: dict[str, Any],
    ) -> str:
        # Lo que se le manda al ollama
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,  # Respuesta completa en un solo JSON
            "format": response_schema,  # Fuerza el esquema de Pydantic
            "options": {"temperature": 0},  # Respuestas más literales y consistentes
        }

        # Enviar la petición HTTP (with cierra el cliente al terminar)
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(self.endpoint, json=payload)

        # Revisar errores HTTP de Ollama
        if not response.is_success:
            raise RuntimeError(f"Error HTTP de Ollama ({response.status_code}): {response.text}")

        # Extraer el contenido de texto de la respuesta
        contenido = response.json()["message"].get("content", "").strip()
        if not contenido:
            raise RuntimeError("Ollama devolvió una respuesta vacía.")

        return contenido