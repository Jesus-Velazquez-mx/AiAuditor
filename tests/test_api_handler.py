import unittest

import httpx
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from aiauditor.controllers.apiHandler import ApiHandler


class ApiHandlerTests(unittest.TestCase):
    def test_execute_returns_operation_result(self) -> None:
        self.assertEqual(ApiHandler.execute(lambda value: value, "ok"), "ok")

    def test_execute_preserves_http_exception(self) -> None:
        def fail() -> None:
            raise HTTPException(status_code=403, detail="No autorizado")

        with self.assertRaises(HTTPException) as caught:
            ApiHandler.execute(fail)

        self.assertEqual(caught.exception.status_code, 403)

    def test_execute_maps_database_error_to_internal_server_error(self) -> None:
        def fail() -> None:
            raise SQLAlchemyError("sensitive database detail")

        with self.assertRaises(HTTPException) as caught:
            ApiHandler.execute(fail)

        self.assertEqual(caught.exception.status_code, 500)
        self.assertEqual(caught.exception.detail, "Error interno al procesar la solicitud.")
        self.assertNotIn("sensitive database detail", caught.exception.detail)

    def test_execute_maps_external_http_error_to_bad_gateway(self) -> None:
        def fail() -> None:
            raise httpx.ConnectError("connection failed")

        with self.assertRaises(HTTPException) as caught:
            ApiHandler.execute(fail, external_service="Ollama")

        self.assertEqual(caught.exception.status_code, 502)
        self.assertIn("Error al consultar Ollama", caught.exception.detail)

    def test_execute_maps_external_runtime_error_to_bad_gateway(self) -> None:
        def fail() -> None:
            raise RuntimeError("invalid response")

        with self.assertRaises(HTTPException) as caught:
            ApiHandler.execute(fail, external_service="Ollama")

        self.assertEqual(caught.exception.status_code, 502)

    def test_execute_reraises_runtime_error_without_external_service(self) -> None:
        def fail() -> None:
            raise RuntimeError("unexpected internal failure")

        with self.assertRaisesRegex(RuntimeError, "unexpected internal failure"):
            ApiHandler.execute(fail)

    def test_not_found_returns_standard_http_error(self) -> None:
        with self.assertRaises(HTTPException) as caught:
            ApiHandler.not_found("Junta no encontrada")

        self.assertEqual(caught.exception.status_code, 404)
        self.assertEqual(caught.exception.detail, "Junta no encontrada")


if __name__ == "__main__":
    unittest.main()
