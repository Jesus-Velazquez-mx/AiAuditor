import json
import uuid
from pathlib import Path

from aiauditor.connection.connection import SessionLocal
from aiauditor.llm.auditorKpiAgent import auditar_kpis
from aiauditor.llm.ollamaClient import PROMPTS_DIR, OllamaClient
from aiauditor.repositories.evalResultadoRepository import crear_eval_resultado
from aiauditor.repositories.juntaRepository import obtener_junta_por_id
from aiauditor.repositories.kpiRepository import obtener_kpi_por_fecha
from aiauditor.services.auditoriaService import _formatear_kpis_para_prompt


# Ruta a los datos reales
GROUND_TRUTH = Path(__file__).resolve().parent / "ground_truth_auditoria.json"


def main() -> None:
    while True:
        prompt_name = input(
            "Nombre del prompt de auditoría (Enter para auditoria_v1.txt): "
        ).strip() or "auditoria_v1.txt"
        prompt_path = PROMPTS_DIR / prompt_name
        if not prompt_path.suffix:
            prompt_path = prompt_path.with_suffix(".txt")
        if prompt_path.is_file():
            break
        print(f"No existe el archivo de prompt de auditoría: {prompt_path}. Intenta de nuevo.\n")

    version_prompt = prompt_path.stem
    # .read_text lee el archivo y .loads parsea el texto y lo convierte a tipos reales.
    # ground_truth.json es un arreglo de casos, por lo tanto, se guarda como una lista de dict.
    # Un dict (diccionario) guarda objetos con clave: valor
    casos = json.loads(GROUND_TRUTH.read_text(encoding="utf-8"))

    client = OllamaClient()
    aciertos = 0
    total = 0

    print(f"Evaluando {version_prompt}\n")

    # with para cerrar la sesión al terminar
    with SessionLocal() as session:
        # Iteramos sobre la lista de casos
        for caso in casos:
            # Sacamos la junta
            # Para acceder al atributo de un objeto de un diccionario, se usa objeto["atributo"]
            junta = obtener_junta_por_id(session, uuid.UUID(caso["junta_id"]))
            if junta is None:
                print(f"[SKIP] {caso['junta_id']} no existe en BD")
                continue

            # Sacamos los KPIs de la semana de la junta
            kpi = obtener_kpi_por_fecha(session, junta.fecha)
            if kpi is None:
                print(f"[SKIP] No hay KPI para la junta {caso['junta_id']}")
                continue

            # 1. Auditar los KPIs de la junta con el LLM
            obtenido = auditar_kpis(
                client=client,
                fecha_junta=junta.fecha,
                transcripcion=junta.transcripcion,
                resumen_kpis=_formatear_kpis_para_prompt(kpi),
                prompt_path=prompt_path,
            )

            # 2. Comparar resultados esperados vs obtenidos
            # Se convierte cada hallazgo a una tupla y se ordenan con sorted para comparar
            esperados = sorted(
                (hallazgo["regla_evaluada"], hallazgo["cumple"])
                for hallazgo in caso["hallazgos"]
            )
            obtenidos = sorted(
                (hallazgo.regla_evaluada, hallazgo.cumple)
                for hallazgo in obtenido.hallazgos
            )
            acierto = obtenidos == esperados
            total += 1
            # Si es acierto lo castea a int (1) y lo suma
            aciertos += int(acierto)

            # 3. Mostrar resultado en consola
            estado = "PASS" if acierto else "FAIL"
            print(f"[{estado}] {junta.id} | {caso.get('nota', '')}")
            if not acierto:
                print(f"       esperado : {esperados}")
                print(f"       obtenido : {obtenidos}")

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
