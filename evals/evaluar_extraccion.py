import json
import uuid
from pathlib import Path

from aiauditor.connection.connection import SessionLocal
from aiauditor.llm.extractorAgent import extraer_compromisos
from aiauditor.llm.ollamaClient import PROMPTS_DIR, OllamaClient
from aiauditor.repositories.evalResultadoRepository import crear_eval_resultado
from aiauditor.repositories.juntaRepository import obtener_junta_por_id
from aiauditor.repositories.responsableRepository import obtener_responsables
from aiauditor.services.validaciones import (
    cita_existe_en_transcripcion,
    falta_indicador,
)

# Ruta a los datos reales
GROUND_TRUTH = Path(__file__).resolve().parent / "ground_truth_extraccion.json"


# Convierte un compromiso a una tupla comparable
# Una tupla es un tipo de dato de Python. Es como una lista pero se escribe en entre parentesis. 
# Permite ordenar (sorted) y comparar (==)
# Ejemplo: ("carlos méndez", "2026-12-18", True)
def _normalizar(nombre: str | None, fecha: str | None, tiene_kpi: bool) -> tuple[str, str, bool]:
    return ((nombre or "").strip().casefold(), fecha or "", tiene_kpi)


def main() -> None:
    while True:
        PROMPT_NAME = input("Nombre del prompt de extracción (Enter para extraccion_v1.txt): ").strip() or "extraccion_v1.txt"
        prompt_path = PROMPTS_DIR / PROMPT_NAME
        if not prompt_path.suffix:
            prompt_path = prompt_path.with_suffix(".txt")
        if prompt_path.is_file():
            break
        print(f"No existe el archivo de prompt de extracción: {prompt_path}. Intenta de nuevo.\n")

    version_prompt = prompt_path.stem
    # .read_text lee el archivo y .loads parsea el texto y lo convierte a tipos reales.
    # ground_truth.json es un arreglo de casos, por lo tanto, se guarda como una lista de dict.
    # Un dict (diccionario) guarda objetos con clave: valor
    casos = json.loads(GROUND_TRUTH.read_text(encoding="utf-8"))

    client = OllamaClient()
    aciertos = 0
    total = 0

    print(f"Evaluando {version_prompt}\n")

    # with para cerrar la sesión al terminal
    with SessionLocal() as session:
        # Obtener la lista de nombres de responsables
        responsables = [r.nombre for r in obtener_responsables(session)]

        # Iteramos sobre la lista de casos
        for caso in casos:
            # Sacamos la junta
            # Para acceder al atributo de un objeto de un diccionario, se usa objeto["atributo"]
            junta = obtener_junta_por_id(session, uuid.UUID(caso["junta_id"]))
            if junta is None:
                print(f"[SKIP] {caso['junta_id']} no existe en BD")
                continue

            # 1. Guardar los compromisos extraidos por el LLM
            obtenido = extraer_compromisos(
                client=client,
                fecha_junta=junta.fecha,
                area=junta.area,
                transcripcion=junta.transcripcion,
                responsables=responsables,
                prompt_path=prompt_path,
            )

            # 2. Comparar resultados esperados vs obtenidos
            # Se convierte todo a tuplas y se ordenan con el sorted para comparar uno por uno
            # sorted regresa una lista con dict (objetos) nueva ordenada
            esperados = sorted(
                _normalizar(c["responsable_nombre"], c["fecha_limite"], c["tiene_indicador"])
                for c in caso["compromisos"]
            )
            obtenidos = sorted(
                _normalizar(
                    c.responsable_nombre,
                    c.fecha_limite.isoformat() if c.fecha_limite else None,
                    not falta_indicador(c.indicador),
                )
                for c in obtenido.compromisos
            )
            # all devuelve TRUE si todos los elementos son True
            # Verifica que lo que se dice en el compromiso se haya dicho en la junta 
            citas_ok = all(
                cita_existe_en_transcripcion(c.cita_textual, junta.transcripcion)
                for c in obtenido.compromisos
            )

            # acierto es True si el compromiso es igual y si la cita textual es correcta
            acierto = (obtenidos == esperados) and citas_ok
            total += 1
            # Si es acierto lo castea a int (1) y lo suma
            aciertos += int(acierto)

            # 3. Mostrar resultado en consola
            estado = "PASS" if acierto else "FAIL"
            print(f"[{estado}] {junta.id} | {caso.get('nota', '')}")
            if not acierto:
                print(f"       esperado : {esperados}")
                print(f"       obtenido : {obtenidos} | citas_ok={citas_ok}")

            # 4. Guardar en eval_resultados
            crear_eval_resultado(
                session=session,
                junta_id=junta.id,
                version_prompt=version_prompt,
                esperado_json=caso,
                # Convierte el resultado obtenido en un dict para guardarlo como json
                obtenido_json=obtenido.model_dump(mode="json"),
                acierto=acierto,
            )

        session.commit()

    pct = (aciertos / total * 100) if total else 0.0
    print(f"\nAsertividad {version_prompt}: {aciertos}/{total} ({pct:.1f}%)")


if __name__ == "__main__":
    main()
