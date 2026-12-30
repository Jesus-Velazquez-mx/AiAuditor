import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from aiauditor.models.evalResultadoModel import EvalResultado


def crear_eval_resultado(
    session: Session,
    junta_id: uuid.UUID,
    version_prompt: str,
    esperado_json: dict[str, Any],
    obtenido_json: dict[str, Any],
    acierto: bool,
) -> EvalResultado:
    resultado = EvalResultado(
        junta_id=junta_id,
        version_prompt=version_prompt,
        esperado_json=esperado_json,
        obtenido_json=obtenido_json,
        acierto=acierto,
    )
    session.add(resultado)
    session.flush()
    return resultado


def obtener_eval_resultados(
    session: Session,
    version_prompt: str | None = None,
) -> list[EvalResultado]:
    consulta = select(EvalResultado)
    if version_prompt is not None:
        consulta = consulta.where(EvalResultado.version_prompt == version_prompt)
    return list(session.scalars(consulta).all())
