from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.controllers.apiHandler import ApiHandler
from aiauditor.schemas.responsableSchema import responsableResponse
from aiauditor.services.responsableService import listar_responsables_service

# Definir las rutas
router = APIRouter(
    prefix="/responsables",
    tags=["Responsables"] # Los tags agrupan endpoins en swagger
)

# Usar 'def' normal (no 'async def') porque SQLAlchemy y psycopg aquí son síncronos
@router.get(
    "",
    response_model=list[responsableResponse],
    summary="Listar responsables",
    description="Devuelve todos los responsables guardados. No recibe parámetros.",
)
# El depends llama a get_db, guarda la sesion y despues ejecuta el endpoint
def listar_responsables(session: Session = Depends(get_db)):
    return ApiHandler.execute(listar_responsables_service, session)