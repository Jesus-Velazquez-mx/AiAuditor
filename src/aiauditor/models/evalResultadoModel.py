import uuid
from typing import Any

from sqlalchemy import Boolean, ForeignKey, Text, Uuid, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from aiauditor.connection.connection import Base


class EvalResultado(Base):
    __tablename__ = "eval_resultados"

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
    version_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    esperado_json: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    obtenido_json: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    acierto: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("false"),
    )
