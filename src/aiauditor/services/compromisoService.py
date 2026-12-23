from sqlalchemy.orm import Session

from aiauditor.models.compromisoModel import Compromiso
from aiauditor.repositories.compromisoRepository import obtener_compromisos


# Capa de servicio: contiene la lógica de negocio y delega el acceso a datos al repositorio
def listar_compromisos_service(session: Session) -> list[Compromiso]:
    return obtener_compromisos(session)
