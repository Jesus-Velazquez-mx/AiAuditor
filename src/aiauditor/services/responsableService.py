from sqlalchemy.orm import Session

from aiauditor.models.responsableModel import Responsable
from aiauditor.repositories.responsableRepository import obtener_responsables


# Capa de servicio: contiene la lógica de negocio y delega el acceso a datos al repositorio
def listar_responsables_service(session: Session) -> list[Responsable]:
    return obtener_responsables(session)
