from datetime import date
from pathlib import Path

from aiauditor.llm.ollamaClient import DIAS_SEMANA, PROMPTS_DIR, OllamaClient
from aiauditor.schemas.auditoriaKpiSchema import resultadoAuditoriaKpi

PROMPT_AUDITORIA_DEFAULT = PROMPTS_DIR / "auditoria_v1.txt"


# Agente 2 (parte LLM) - Compara lo dicho en la junta contra los KPIs reales de SQL
def auditar_kpis(
    client: OllamaClient,
    fecha_junta: date,
    transcripcion: str,
    resumen_kpis: str,
    prompt_path: Path = PROMPT_AUDITORIA_DEFAULT,
) -> resultadoAuditoriaKpi:
    # Leer reglas del auditor y armar los 2 mensajes (system + user)
    system_prompt = prompt_path.read_text(encoding="utf-8")
    dia_semana = DIAS_SEMANA[fecha_junta.weekday()]

    user_prompt = (
        f"Fecha de la junta: {dia_semana} {fecha_junta.isoformat()}\n"
        f"<kpis_sql>\n{resumen_kpis}\n</kpis_sql>\n"
        f"<transcripcion>\n{transcripcion}\n</transcripcion>"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    # Llamar a Ollama y validar la respuesta JSON con Pydantic
    contenido = client.llamar_ollama(
        messages=messages,
        response_schema=resultadoAuditoriaKpi.model_json_schema(),
    )
    return resultadoAuditoriaKpi.model_validate_json(contenido)
