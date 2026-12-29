import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Integer, Numeric, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from aiauditor.connection.connection import Base

# La clase hereda de Base para que se convierta en una tabla
# Le dice que la clase mapea una tabla de PostgreSQL
class Kpi(Base):
    __tablename__ = "kpis_ventas"

    # Atributos
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    # Se guarda siempre el lunes de la semana correspondiente
    semana: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        unique=True,
    )
    # Mapped[str] es el tipo de dato en Python. | None es que puede ser null.
    # mapped_column es el tipo de dato en SQL
    venta_real: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )
    presupuesto: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )
    clientes_contactados: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    clientes_con_venta: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
