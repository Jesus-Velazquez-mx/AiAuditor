from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from aiauditor.models.kpiModel import Kpi


# Calcula el lunes de la semana a la que pertenece `fecha` (weekday: lunes=0 ... domingo=6)
def inicio_de_semana(fecha: date) -> date:
    return fecha - timedelta(days=fecha.weekday())


def obtener_kpis(session: Session) -> list[Kpi]:
    consulta = select(Kpi).order_by(Kpi.semana.desc())
    return list(session.scalars(consulta).all())


def obtener_kpi_por_fecha(session: Session, fecha: date) -> Kpi | None:
    lunes = inicio_de_semana(fecha)
    consulta = select(Kpi).where(Kpi.semana == lunes)
    return session.scalars(consulta).one_or_none()
