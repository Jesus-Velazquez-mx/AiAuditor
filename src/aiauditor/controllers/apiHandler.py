import logging
from collections.abc import Callable
from typing import NoReturn, ParamSpec, TypeVar

import httpx
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

# P conserva los tipos de los parámetros de la función que se ejecuta.
P = ParamSpec("P")
# T representa y conserva el tipo del resultado de esa función.
T = TypeVar("T")
# Registra errores con el nombre de este módulo y conserva su traza.
logger = logging.getLogger(__name__)


class ApiHandler:
    # Ejecuta una función y traduce errores conocidos a respuestas HTTP.
    # operation: función; args y kwargs: argumentos que recibirá.
    # external_service: nombre del servicio externo; sus errores se traducen a HTTP 502.
    # Callable[P, T]: función que recibe los parámetros P y devuelve un valor de tipo T.
    @staticmethod
    def execute(
        operation: Callable[P, T],
        *args: P.args,
        external_service: str | None = None,
        **kwargs: P.kwargs,
    ) -> T:
        try:
            return operation(*args, **kwargs)
        except HTTPException:
            raise  # Conserva el código y el mensaje HTTP originales.
        except SQLAlchemyError as exc:
            logger.exception("Error al acceder a la base de datos")
            # Devuelve un error genérico y conserva la excepción original como causa.
            raise HTTPException(
                status_code=500,
                detail="Error interno al procesar la solicitud.",
            ) from exc
        except (httpx.HTTPError, RuntimeError) as exc:
            if external_service is None:
                raise  # Sin servicio externo indicado, propaga el error sin modificarlo.
            logger.exception("Error al consultar %s", external_service)
            # Convierte el fallo del servicio externo y conserva su causa original.
            raise HTTPException(
                status_code=502,
                detail=f"Error al consultar {external_service}: {exc}",
            ) from exc

    # Lanza HTTP 404; detail indica el mensaje de error.
    @staticmethod
    def not_found(detail: str) -> NoReturn:
        raise HTTPException(status_code=404, detail=detail)
