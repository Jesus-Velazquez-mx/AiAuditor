import uuid
from pydantic import BaseModel, ConfigDict


# BaseModel define esquemas de datos y convierte de objetos a JSON
class ResponsableResponse(BaseModel):
    # Permite leer atributos de objetos SQLAlchemy (r.nombre) en lugar de solo dicts
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
    email: str | None = None
    area: str | None = None