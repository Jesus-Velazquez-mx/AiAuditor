from datetime import date
from pathlib import Path

import httpx

from aiauditor.config import settings
from aiauditor.schemas.compromisoExtraidoSchema import resultadoExtraccion

# Constantes para construir el prompt y la ruta de Ollama
LLM_CHAT_PATH = "/api/chat"
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
PROMPT_DEFAULT = Path(__file__).resolve().parent.parent / "prompts" / "extraccion_v1.txt"


class OllamaClient:
    # Constructor: toma la URL y el modelo desde .env (config.py)
    def __init__(
        self,
        base_url: str = settings.ollama_base_url,
        model: str = settings.ollama_model,
        timeout: float = 120.0,
    ) -> None:
        if not base_url or not model:
            raise ValueError("Faltan OLLAMA_BASE_URL o OLLAMA_MODEL en la configuración.")

        self.endpoint = f"{base_url.rstrip('/')}{LLM_CHAT_PATH}"
        self.model = model
        self.timeout = timeout

    # Arma los mensajes system (reglas) y user (datos de la junta)
    def _construir_mensajes(
        self,
        fecha_junta: date,
        area: str,
        transcripcion: str,
        responsables: list[str],
        prompt_path: Path,
    ) -> list[dict[str, str]]:
        # Leer instrucciones desde extraccion_v1.txt
        system_prompt = prompt_path.read_text(encoding="utf-8")

        # Obtener día de la semana (para resolver fechas como "este viernes")
        dia_semana = DIAS_SEMANA[fecha_junta.weekday()]

        # Formatear lista de responsables como viñetas
        lista_resp = "\n".join(f"- {r}" for r in responsables) or "(sin catálogo registrado)"

        # Armar el prompt con los datos de la reunión
        user_prompt = (
            f"Fecha de la junta: {dia_semana} {fecha_junta.isoformat()}\n"
            f"Área: {area}\n\n"
            f"Responsables conocidos (usa el nombre completo si coinciden):\n"
            f"{lista_resp}\n\n"
            f"Analiza la siguiente transcripción y extrae los compromisos:\n"
            f"<transcripcion>\n{transcripcion}\n</transcripcion>"
        )

        # Arreglo de mensajes que espera Ollama (system + user)
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    # Flujo completo: armar mensajes -> llamar a Ollama -> validar JSON con Pydantic
    def extraer_compromisos(
        self,
        fecha_junta: date,
        area: str,
        transcripcion: str,
        responsables: list[str],
        prompt_path: Path = PROMPT_DEFAULT,
    ) -> resultadoExtraccion:
        # Preparar el historial de mensajes
        messages = self._construir_mensajes(
            fecha_junta=fecha_junta,
            area=area,
            transcripcion=transcripcion,
            responsables=responsables,
            prompt_path=prompt_path,
        )

        # Preparar el JSON que se enviará a POST /api/chat
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,  # Respuesta completa en un solo JSON
            "format": resultadoExtraccion.model_json_schema(),  # Fuerza el esquema de Pydantic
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

        # Validar tipos y convertir "YYYY-MM-DD" a objeto date
        return resultadoExtraccion.model_validate_json(contenido)