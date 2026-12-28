import uuid
from datetime import date
from sqlalchemy import select
from aiauditor.models.compromisoModel import Compromiso
from sqlalchemy.orm import Session

def obtener_compromisos(session: Session) -> list[Compromiso]:
    consulta = select(Compromiso).order_by(Compromiso.fecha_limite)
    return list(session.scalars(consulta).all())

def crear_compromiso(
    session: Session,
    junta_id: uuid.UUID,
    responsable_id: uuid.UUID | None,
    descripcion: str,
    fecha_limite: date | None,
    indicador: str | None,
    cita_textual: str,
) -> Compromiso:
    compromiso = Compromiso(
        junta_id=junta_id,
        responsable_id=responsable_id,
        descripcion=descripcion,
        fecha_limite=fecha_limite,
        indicador=indicador,
        cita_textual=cita_textual,
    )
    session.add(compromiso)
    session.flush()  # Ejecuta el INSERT y llena compromiso.id sin cerrar la transacción
    return compromiso