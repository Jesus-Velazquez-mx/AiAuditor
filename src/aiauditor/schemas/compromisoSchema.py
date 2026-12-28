import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict


# BaseModel define esquemas de datos y convierte de objetos a JSON
class compromisoResponse(BaseModel):
    # Permite leer atributos de objetos SQLAlchemy (r.nombre) en lugar de solo dicts
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    junta_id: uuid.UUID
    responsable_id: uuid.UUID | None = None
    descripcion: str
    fecha_limite: date | None = None
    indicador: str | None = None
    cita_textual: str
