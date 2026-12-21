import uuid

from sqlalchemy import Text, Uuid, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DATABASE_URL = "postgresql+psycopg://postgres:Jesu2016@localhost:5432/aiauditor"
engine = create_engine(DATABASE_URL, echo=True)


class Base(DeclarativeBase):
    pass


class Responsable(Base):
    __tablename__ = "responsables"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    area: Mapped[str | None] = mapped_column(Text)


def main() -> None:
    with Session(engine) as session:
        consulta = select(Responsable).limit(5)
        responsables = session.scalars(consulta).all()

        for r in responsables:
            print(f"{r.nombre} | {r.email} | {r.area}")


if __name__ == "__main__":
    main()