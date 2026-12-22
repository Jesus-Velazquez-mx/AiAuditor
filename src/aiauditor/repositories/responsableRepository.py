from sqlalchemy import select
from aiauditor.models.responsableModel import Responsable
from sqlalchemy.orm import Session

def obtener_responsables(session: Session) -> list[Responsable]:
    consulta = select(Responsable).order_by(Responsable.nombre)
    return list(session.scalars(consulta).all())