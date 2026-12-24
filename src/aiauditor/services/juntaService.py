import uuid
from sqlalchemy.orm import Session

from aiauditor.models.juntaModel import Junta
from aiauditor.repositories.juntaRepository import obtener_juntas, obtener_junta_por_id

# Capa de servicio: contiene la lógica de negocio y delega el acceso a datos al repositorio
def listar_juntas_service(session: Session) -> list[Junta]:
    return obtener_juntas(session)

def listar_junta_por_id_service(session: Session, junta_id: uuid.UUID) -> Junta | None:
    return obtener_junta_por_id(session, junta_id)