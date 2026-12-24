import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
from aiauditor.schemas.juntaSchema import juntaResponse
from aiauditor.services.juntaService import listar_juntas_service, listar_junta_por_id_service

# Definir las rutas
router = APIRouter(
    prefix="/juntas",
    tags=["Juntas"]
)

@router.get("", response_model = list[juntaResponse])
def juntas(session: Session = Depends(get_db)):
    return listar_juntas_service(session)

@router.get("/{junta_id}", response_model = juntaResponse)
def lista_junta_por_id(junta_id: uuid.UUID, session: Session = Depends(get_db)):
    junta = listar_junta_por_id_service(session, junta_id)
    if junta is None:
        raise HTTPException(status_code=404, detail="Junta no encontrada")
    return junta