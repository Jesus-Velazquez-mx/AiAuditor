import uuid
from datetime import date

from sqlalchemy import Date, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from aiauditor.connection.connection import Base

# La clase hereda de Base para que se convierta en una tabla
# Le dice que la clase mapea una tabla de PostgreSQL
class Junta(Base):
    __tablename__ = "juntas"
    
    # Atributos
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    fecha: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        server_default=text("CURRENT_DATE"),
    )
    # Mapped[str] es el tipo de dato en Python. | None es que puede ser null.
    # mapped_column es el tipo de dato en SQL
    area: Mapped[str] = mapped_column(Text, nullable=False)
    transcripcion: Mapped[str] = mapped_column(Text, nullable=False)
