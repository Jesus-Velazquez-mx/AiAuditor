from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.schemas.compromisoSchema import compromisoResponse
from aiauditor.services.compromisoService import listar_compromisos_service

# Definir las rutas
router = APIRouter(
    prefix="/compromisos",
    tags=["Compromisos"]  # Los tags agrupan endpoins en swagger
)

@router.get("", response_model=list[compromisoResponse])
def listar_compromisos(session: Session = Depends(get_db)):
    return listar_compromisos_service(session)