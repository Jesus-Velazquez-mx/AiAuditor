import uuid

from pydantic import BaseModel, ConfigDict

from aiauditor.schemas.compromisoSchema import compromisoResponse


class auditoriaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    junta_id: uuid.UUID
    compromiso_id: uuid.UUID | None = None
    regla_evaluada: str
    cumple: bool
    observacion: str | None = None
    alerta_kpi: str | None = None


class resultadoAuditoriaResponse(BaseModel):
    junta_id: uuid.UUID
    compromisos: list[compromisoResponse]
    auditorias: list[auditoriaResponse]
