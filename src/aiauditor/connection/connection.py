from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from aiauditor.config import settings
from collections.abc import Generator

# engine es el objeto que crea la pool de conexiones. Necesita el URL del host
DB_URL = settings.database_url
engine = create_engine(DB_URL, echo=False) # echo=False evita logs de sql

# Cuando se hace una petición, SessionLocal pide una conexión al pool definido por engine,
# agrupa todo en una transacción(commit, rollback) y al final devuelve la conexión al pool.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,  # Permite leer atributos del objeto después de hacer commit()
)

def get_db() -> Generator[Session, None, None]:
    # Crea la sesión
    with SessionLocal() as session:
        # Entrega la sesión y se queda en pausa
        yield session
        # Sale del with y cierra la sesión

# Crea la base declarativa que usan los modelos del ORM.
Base = declarative_base()