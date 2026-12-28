import uuid
from sqlalchemy import select
from aiauditor.models.auditoriaModel import Auditoria
from sqlalchemy.orm import Session

def obtener_auditorias(session: Session) -> list[Auditoria]:
    consulta = select(Auditoria).order_by(Auditoria.regla_evaluada)
    return list(session.scalars(consulta).all())

def crear_auditoria(
    session: Session,
    junta_id: uuid.UUID,
    compromiso_id: uuid.UUID | None,
    regla_evaluada: str,
    cumple: bool,
    observacion: str | None,
    alerta_kpi: str | None,
) -> Auditoria:
    auditoria = Auditoria(
        junta_id=junta_id,
        compromiso_id=compromiso_id,
        regla_evaluada=regla_evaluada,
        cumple=cumple,
        observacion=observacion,
        alerta_kpi=alerta_kpi,
    )
    session.add(auditoria)
    session.flush()  # Ejecuta el INSERT y llena auditoria.id sin cerrar la transacción
    return auditoria