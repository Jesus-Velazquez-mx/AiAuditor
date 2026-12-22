from fastapi import FastAPI

from aiauditor.controllers.responsableController import router as responsables_router

app = FastAPI(title="AiAuditor API")

app.include_router(responsables_router)


@app.get("/")
def health_check():
    return {"status": "ok", "servicio": "AiAuditor"}