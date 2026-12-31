from fastapi import FastAPI

from aiauditor.router.router import api_router

app = FastAPI(title="AiAuditor API")

app.include_router(api_router)


@app.get(
    "/",
    summary="Comprobar estado de la API",
    description="Devuelve el estado del servicio. No recibe parámetros.",
)
def health_check():
    return {"status": "ok", "servicio": "AiAuditor"}


def run_server() -> None:
    import uvicorn
    uvicorn.run("aiauditor.main:app", host="127.0.0.1", port=8000, reload=True)


def run_test_matrix_extract() -> None:
    import subprocess
    import sys
    from aiauditor.config import BASE_DIR

    # raise se asegra que el uv run salga despues de la ejecucion. Como process.exit(codigo)
    raise SystemExit(
        subprocess.call([sys.executable, str(BASE_DIR / "evals" / "evaluar_extraccion.py")])
    )

def run_test_matrix_audit() -> None:
    import subprocess
    import sys
    from aiauditor.config import BASE_DIR

    # raise se asegra que el uv run salga despues de la ejecucion. Como process.exit(codigo)
    raise SystemExit(
        subprocess.call([sys.executable, str(BASE_DIR / "evals" / "evaluar_auditoria.py")])
    )

# uv sync es como un npm install