import uuid

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aiauditor.connection.connection import get_db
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


@router.get("", response_model=list[auditoriaResponse])
def listar_auditorias(session: Session = Depends(get_db)):
    return listar_auditorias_service(session)


@router.post("/junta/{junta_id}", response_model=resultadoAuditoriaResponse)
def auditar_junta(junta_id: uuid.UUID, session: Session = Depends(get_db)):
    try:
        resultado = auditar_junta_service(session, junta_id)
    except (RuntimeError, httpx.HTTPError) as exc:
        raise HTTPException(status_code=502, detail=f"Error al consultar Ollama: {exc}") from exc

    if resultado is None:
        raise HTTPException(status_code=404, detail="Junta no encontrada")
    return resultado
