import uuid

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.controllers.apiHandler import ApiHandler
from aiauditor.schemas.auditoriaSchema import (
    auditoriaResponse,
    resultadoAuditoriaResponse,
)
from aiauditor.services.auditoriaService import (
    auditar_junta_service,
    listar_auditorias_service,
)

# Definir las rutas
router = APIRouter(
    prefix="/auditorias",
    tags=["Auditorias"],
)


@router.get(
    "",
    response_model=list[auditoriaResponse],
    summary="Listar auditorías",
    description="Devuelve todas las auditorías guardadas. No recibe parámetros.",
)
def listar_auditorias(session: Session = Depends(get_db)):
    return ApiHandler.execute(listar_auditorias_service, session)


@router.post(
    "/junta/{junta_id}",
    response_model=resultadoAuditoriaResponse,
    summary="Auditar junta",
    description="Extrae compromisos y evalúa la junta indicada. Requiere el UUID de la junta.",
)
def auditar_junta(
    junta_id: uuid.UUID = Path(..., description="UUID de la junta que se desea auditar."),
    session: Session = Depends(get_db),
):
    resultado = ApiHandler.execute(
        auditar_junta_service,
        session,
        junta_id,
        external_service="Ollama",
    )

    if resultado is None:
        ApiHandler.not_found("Junta no encontrada")
    return resultado
