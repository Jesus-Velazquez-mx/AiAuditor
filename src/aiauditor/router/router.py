from fastapi import APIRouter

from aiauditor.controllers.auditoriaController import router as auditorias_router
from aiauditor.controllers.compromisoController import router as compromisos_router
from aiauditor.controllers.juntaController import router as juntas_router
from aiauditor.controllers.responsableController import router as responsables_router

# Router central que agrupa todas las rutas de la API
api_router = APIRouter()

api_router.include_router(responsables_router)
api_router.include_router(compromisos_router)
api_router.include_router(juntas_router)
api_router.include_router(auditorias_router)
