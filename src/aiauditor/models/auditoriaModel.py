import uuid

from sqlalchemy import Boolean, ForeignKey, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from aiauditor.connection.connection import Base



# La clase hereda de Base para que se convierta en una tabla
# Le dice que la clase mapea una tabla de PostgreSQL
class Auditoria(Base):
    __tablename__ = "auditorias"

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
    compromiso_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("compromisos.id", ondelete="CASCADE"),
        nullable=True,
    )
    # Mapped[str] es el tipo de dato en Python. | None es que puede ser null.
    # mapped_column es el tipo de dato en SQL
    regla_evaluada: Mapped[str] = mapped_column(Text, nullable=False)
    cumple: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("false"),
    )
    observacion: Mapped[str | None] = mapped_column(Text, nullable=True)
    alerta_kpi: Mapped[str | None] = mapped_column(Text, nullable=True)