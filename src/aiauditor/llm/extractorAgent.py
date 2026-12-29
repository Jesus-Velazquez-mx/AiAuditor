from datetime import date
from pathlib import Path

from aiauditor.llm.ollamaClient import DIAS_SEMANA, PROMPTS_DIR, OllamaClient
from aiauditor.schemas.compromisoExtraidoSchema import resultadoExtraccion

PROMPT_EXTRACCION_DEFAULT = PROMPTS_DIR / "extraccion_v1.txt"


# Agente 1 - Extrae compromisos estructurados y cita textual desde la transcripción
def extraer_compromisos(
    client: OllamaClient,
    fecha_junta: date,
    area: str,
    transcripcion: str,
    responsables: list[str],
    prompt_path: Path = PROMPT_EXTRACCION_DEFAULT,
) -> resultadoExtraccion:
    # Leer reglas del auditor y armar los 2 mensajes (system + user)
    system_prompt = prompt_path.read_text(encoding="utf-8")
    dia_semana = DIAS_SEMANA[fecha_junta.weekday()]
    lista_resp = "\n".join(f"- {r}" for r in responsables) or "(sin catálogo registrado)"

    user_prompt = (
        f"Fecha de la junta: {dia_semana} {fecha_junta.isoformat()}\n"
        f"Área: {area}\n\n"
        f"Responsables conocidos (usa el nombre completo si coinciden):\n"
        f"{lista_resp}\n\n"
        f"Analiza la siguiente transcripción y extrae los compromisos:\n"
        f"<transcripcion>\n{transcripcion}\n</transcripcion>"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    # Llamar a Ollama y validar la respuesta JSON con Pydantic
    contenido = client.llamar_ollama(
        messages=messages,
        response_schema=resultadoExtraccion.model_json_schema(),
    )
    return resultadoExtraccion.model_validate_json(contenido)
