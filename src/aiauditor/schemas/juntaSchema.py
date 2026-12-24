import uuid
from pydantic import BaseModel, ConfigDict
from datetime import date


# BaseModel define esquemas de datos y convierte de objetos a JSON
class juntaResponse(BaseModel):
    # Permite leer atributos de objetos SQLAlchemy (r.nombre) en lugar de solo dicts
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    fecha: date
    area: str
    transcripcion: str

