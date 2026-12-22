# Librerias para configuración (pydantic-settings)
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base_DIR es la ruta absoluta de la carpeta raíz del proyecto
# _file_ es la ruta del archivo actual. resolve() es la ruta absoluta completa
# parent.parent.parent sube 3 niveles hasta llegar a "AiAuditor"
# Sirve para buscar archivos, en este caso, el .env
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# BaseSettings carga el .env y valida los tipos
# La clase Settings es del proyecto; Hereda de BaseSettings
class Settings(BaseSettings):
    # Define cómo se cargan las variables de entorno: Ruta, codificación y variables extra ignoradas
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Variables que se buscan en el .env (No importan las mayúsculas). Todas son obligatorias
    database_url: str

    # El = es el valor por defecto
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:e4b"


# Instanciamos un objeto settings
settings = Settings()