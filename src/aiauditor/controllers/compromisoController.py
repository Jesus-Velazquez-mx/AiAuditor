from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.controllers.apiHandler import ApiHandler
from aiauditor.schemas.compromisoSchema import compromisoResponse
from aiauditor.services.compromisoService import listar_compromisos_service

# Definir las rutas
router = APIRouter(
    prefix="/compromisos",
    tags=["Compromisos"]  # Los tags agrupan endpoins en swagger
)

@router.get(
    "",
    response_model=list[compromisoResponse],
    summary="Listar compromisos",
    description="Devuelve todos los compromisos guardados. No recibe parámetros.",
)
def listar_compromisos(session: Session = Depends(get_db)):
    return ApiHandler.execute(listar_compromisos_service, session)