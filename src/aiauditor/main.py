from fastapi import FastAPI

from aiauditor.router.router import api_router

app = FastAPI(title="AiAuditor API")

app.include_router(api_router)


@app.get("/")
def health_check():
    return {"status": "ok", "servicio": "AiAuditor"}