import uuid
from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.controllers.apiHandler import ApiHandler
from aiauditor.schemas.juntaSchema import juntaResponse
from aiauditor.services.juntaService import listar_juntas_service, listar_junta_por_id_service

# Definir las rutas
router = APIRouter(
    prefix="/juntas",
    tags=["Juntas"]
)

@router.get(
    "",
    response_model=list[juntaResponse],
    summary="Listar juntas",
    description="Devuelve todas las juntas ordenadas por fecha. No recibe parámetros.",
)
def juntas(session: Session = Depends(get_db)):
    return ApiHandler.execute(listar_juntas_service, session)

@router.get(
    "/{junta_id}",
    response_model=juntaResponse,
    summary="Obtener junta por ID",
    description="Devuelve los datos de una junta. Requiere el UUID de la junta.",
)
def lista_junta_por_id(
    junta_id: uuid.UUID = Path(..., description="UUID de la junta que se desea consultar."),
    session: Session = Depends(get_db),
):
    junta = ApiHandler.execute(listar_junta_por_id_service, session, junta_id)
    if junta is None:
        ApiHandler.not_found("Junta no encontrada")
    return junta