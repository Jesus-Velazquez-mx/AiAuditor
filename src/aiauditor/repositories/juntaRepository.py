import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from aiauditor.models.juntaModel import Junta


def obtener_juntas(session: Session) -> list[Junta]:
    consulta = select(Junta).order_by(Junta.fecha.desc())
    return list(session.scalars(consulta).all())


def obtener_junta_por_id(session: Session, junta_id: uuid.UUID) -> Junta | None:
    return session.get(Junta, junta_id)
