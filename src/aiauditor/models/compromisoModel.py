import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from aiauditor.connection.connection import Base


# La clase hereda de Base para que se convierta en una tabla
# Le dice que la clase mapea una tabla de PostgreSQL
class Compromiso(Base):
    __tablename__ = "compromisos"

    # Atributos
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    junta_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("juntas.id", ondelete="CASCADE"),
        nullable=False,
    )
    responsable_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("responsables.id", ondelete="RESTRICT"),
        nullable=True,
    )
    # Mapped[str] es el tipo de dato en Python. | None es que puede ser null.
    # mapped_column es el tipo de dato en SQL
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    fecha_limite: Mapped[date | None] = mapped_column(Date, nullable=True)
    indicador: Mapped[str | None] = mapped_column(Text, nullable=True)
    cita_textual: Mapped[str] = mapped_column(Text, nullable=False)