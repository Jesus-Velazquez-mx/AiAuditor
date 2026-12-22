import uuid # UUID de PostgreSQL

from sqlalchemy import Text, Uuid, text # Tipos de datos de sqlalchemy
from sqlalchemy.orm import Mapped, mapped_column # Para mapear las tablas en el ORM

from aiauditor.connection.connection import Base


# La clase Responsable hereda de Base para que se convierta en una tabla
# Le dice que la clase mepa una tabla de PostgreSQL
class Responsable(Base):
    # Nombre de la tabla
    __tablename__ = "responsables"

    # Atributos
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    # Mapped[str] es el tipo de dato en Python. | None es que puede ser null.
    # mapped_column es el tipo de dato en SQL 
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    area: Mapped[str | None] = mapped_column(Text)