from sqlalchemy import select
from aiauditor.models.compromisoModel import Compromiso
from sqlalchemy.orm import Session

def obtener_compromisos(session: Session) -> list[Compromiso]:
    consulta = select(Compromiso).order_by(Compromiso.fecha_limite)
    return list(session.scalars(consulta).all())