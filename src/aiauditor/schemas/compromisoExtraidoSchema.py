import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict, Field

# Para recibir y validar lo que extrae Ollama (sin UUIDs y permitiendo null)
class compromisoExtraido(BaseModel):
    responsable_nombre: str | None = Field(
        description="Nombre completo de quien asume la tarea (usando el hablante y la lista de responsables conocidos), o null solo si no hay forma de saber quién habla.",
    )
    descripcion: str = Field(
        description="Acción concreta en una sola frase empezando con verbo en infinitivo."
    )
    fecha_limite: date | None = Field(
        description="Fecha en formato YYYY-MM-DD, o null si no se menciona o es vaga.",
    )
    indicador: str | None = Field(
        description="Meta medible o KPI mencionado, o null si no existe.",
    )
    cita_textual: str = Field(
        description="Fragmento literal copiado palabra por palabra de la transcripción."
    )


class resultadoExtraccion(BaseModel):
    compromisos: list[compromisoExtraido] = Field(
        description="Lista de compromisos extraídos; lista vacía si no hay ninguno."
    )