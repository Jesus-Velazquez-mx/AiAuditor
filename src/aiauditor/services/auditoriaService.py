import uuid

from sqlalchemy.orm import Session

from aiauditor.llm.auditorKpiAgent import auditar_kpis
from aiauditor.llm.extractorAgent import extraer_compromisos
from aiauditor.llm.ollamaClient import OllamaClient
from aiauditor.models.auditoriaModel import Auditoria
from aiauditor.models.compromisoModel import Compromiso
from aiauditor.models.kpiModel import Kpi
from aiauditor.repositories.auditoriaRepository import (
    crear_auditoria,
    obtener_auditorias,
)
from aiauditor.repositories.compromisoRepository import crear_compromiso
from aiauditor.repositories.juntaRepository import obtener_junta_por_id
from aiauditor.repositories.kpiRepository import obtener_kpi_por_fecha
from aiauditor.repositories.responsableRepository import obtener_responsables
from aiauditor.services.validaciones import (
    cita_existe_en_transcripcion,
    falta_indicador,
    fecha_limite_invalida,
)


# Precalcula diferencias y porcentajes en Python para no depender de la aritmética del LLM
def _formatear_kpis_para_prompt(kpi: Kpi) -> str:
    diferencia = kpi.venta_real - kpi.presupuesto
    cumplimiento_pct = (
        round(float(kpi.venta_real / kpi.presupuesto * 100), 1)
        if kpi.presupuesto > 0
        else 0.0
    )
    tasa_conversion_pct = (
        round(kpi.clientes_con_venta / kpi.clientes_contactados * 100, 1)
        if kpi.clientes_contactados > 0
        else 0.0
    )
    return (
        f"semana: {kpi.semana.isoformat()}\n"
        f"venta_real: {kpi.venta_real}\n"
        f"presupuesto: {kpi.presupuesto}\n"
        f"diferencia_vs_presupuesto: {diferencia}\n"
        f"cumplimiento_presupuesto_pct: {cumplimiento_pct}%\n"
        f"clientes_contactados: {kpi.clientes_contactados}\n"
        f"clientes_con_venta: {kpi.clientes_con_venta}\n"
        f"tasa_conversion_pct: {tasa_conversion_pct}%"
    )


# Lista todas las auditorías registradas
def listar_auditorias_service(session: Session) -> list[Auditoria]:
    return obtener_auditorias(session)


# Orquesta el flujo completo: leer junta -> extraer con Ollama -> guardar compromisos -> evaluar reglas -> guardar auditorías
# ESTO ES EL CORE DEL PROYECTO
def auditar_junta_service(
    session: Session,
    junta_id: uuid.UUID,
) -> dict[str, object] | None:
    # Buscar la junta en BD
    junta = obtener_junta_por_id(session, junta_id)
    if junta is None:
        return None

    # Cargar catálogo de responsables y armar mapa nombre (normalizado) -> id
    responsables = obtener_responsables(session)
    nombres_responsables = [r.nombre for r in responsables]
    mapa_responsables = {r.nombre.strip().casefold(): r.id for r in responsables}

    # Agente 1: Extraer compromisos de la transcripción con Ollama
    client = OllamaClient() # Instancia del cliente que mandará los mensajes al llm
    extraccion = extraer_compromisos(
        client=client,
        fecha_junta=junta.fecha,
        area=junta.area,
        transcripcion=junta.transcripcion,
        responsables=nombres_responsables,
    )

    compromisos_guardados: list[Compromiso] = []
    auditorias_guardadas: list[Auditoria] = []

    # Si no se extrajo ningún compromiso, registrar una auditoría a nivel junta
    if not extraccion.compromisos:
        auditorias_guardadas.append(
            crear_auditoria(
                session=session,
                junta_id=junta.id,
                compromiso_id=None,
                regla_evaluada="compromisos_detectados",
                cumple=False,
                observacion="No se detectaron compromisos explícitos en la transcripción.",
                alerta_kpi=None,
            )
        )

    # Guardar cada compromiso y evaluar las reglas deterministas (Agente 2)
    for item in extraccion.compromisos:
        # Resolver responsable_nombre -> responsable_id (None si no existe o no coincide)
        nombre_norm = item.responsable_nombre.strip().casefold() if item.responsable_nombre else None
        responsable_id = mapa_responsables.get(nombre_norm) if nombre_norm else None

        compromiso = crear_compromiso(
            session=session,
            junta_id=junta.id,
            responsable_id=responsable_id,
            descripcion=item.descripcion,
            fecha_limite=item.fecha_limite,
            indicador=item.indicador,
            cita_textual=item.cita_textual,
        )
        compromisos_guardados.append(compromiso)

        # Regla 1: Cita textual literal en la transcripción
        cita_ok = cita_existe_en_transcripcion(item.cita_textual, junta.transcripcion)
        auditorias_guardadas.append(
            crear_auditoria(
                session=session,
                junta_id=junta.id,
                compromiso_id=compromiso.id,
                regla_evaluada="cita_textual_en_transcripcion",
                cumple=cita_ok,
                observacion=None if cita_ok else "La cita textual no coincide literalmente con la transcripción.",
                alerta_kpi=None,
            )
        )

        # Regla 2: Responsable asignado y presente en el catálogo
        resp_ok = responsable_id is not None
        if resp_ok:
            obs_resp = None
        elif item.responsable_nombre:
            obs_resp = f"El responsable '{item.responsable_nombre}' no coincide con el catálogo registrado."
        else:
            obs_resp = "El compromiso no tiene un responsable asignado."
        auditorias_guardadas.append(
            crear_auditoria(
                session=session,
                junta_id=junta.id,
                compromiso_id=compromiso.id,
                regla_evaluada="responsable_asignado",
                cumple=resp_ok,
                observacion=obs_resp,
                alerta_kpi=None,
            )
        )

        # Regla 3: Fecha límite presente y no anterior a la fecha de la junta
        fecha_mala = fecha_limite_invalida(item.fecha_limite, junta.fecha)
        if not fecha_mala:
            obs_fecha = None
        elif item.fecha_limite is None:
            obs_fecha = "El compromiso no especifica una fecha límite."
        else:
            obs_fecha = f"La fecha límite ({item.fecha_limite}) es anterior a la fecha de la junta ({junta.fecha})."
        auditorias_guardadas.append(
            crear_auditoria(
                session=session,
                junta_id=junta.id,
                compromiso_id=compromiso.id,
                regla_evaluada="fecha_limite_valida",
                cumple=not fecha_mala,
                observacion=obs_fecha,
                alerta_kpi=None,
            )
        )

        # Regla 4: Indicador/KPI medible definido
        sin_kpi = falta_indicador(item.indicador)
        auditorias_guardadas.append(
            crear_auditoria(
                session=session,
                junta_id=junta.id,
                compromiso_id=compromiso.id,
                regla_evaluada="indicador_definido",
                cumple=not sin_kpi,
                observacion=None if not sin_kpi else "El compromiso no define un indicador o KPI medible.",
                alerta_kpi=None if not sin_kpi else "Sin KPI definido para el compromiso",
            )
        )

    # Agente 2 (híbrido SQL + LLM): Auditar coherencia de KPIs en juntas de Ventas
    if junta.area.strip().casefold() == "ventas":
        kpi = obtener_kpi_por_fecha(session, junta.fecha)
        if kpi is not None:
            resumen_kpis = _formatear_kpis_para_prompt(kpi)
            evaluacion_kpi = auditar_kpis(
                client=client,
                fecha_junta=junta.fecha,
                transcripcion=junta.transcripcion,
                resumen_kpis=resumen_kpis,
            )
            for hallazgo in evaluacion_kpi.hallazgos:
                auditorias_guardadas.append(
                    crear_auditoria(
                        session=session,
                        junta_id=junta.id,
                        compromiso_id=None,
                        regla_evaluada=hallazgo.regla_evaluada,
                        cumple=hallazgo.cumple,
                        observacion=hallazgo.observacion,
                        alerta_kpi=hallazgo.alerta_kpi,
                    )
                )

    # Confirmar todos los INSERTs en una sola transacción
    session.commit()
    return {
        "junta_id": junta.id,
        "compromisos": compromisos_guardados,
        "auditorias": auditorias_guardadas,
    }
