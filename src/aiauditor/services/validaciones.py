from datetime import date


# Normaliza espacios múltiples/saltos de línea y pasa a minúsculas para comparar texto
def _normalizar_texto(texto: str) -> str:
    return " ".join(texto.split()).casefold()


# verifica si cita_textual aparece literal dentro de junta.transcripcion
def cita_existe_en_transcripcion(cita_textual: str, transcripcion: str) -> bool:
    cita_norm = _normalizar_texto(cita_textual)
    if not cita_norm:
        return False
    return cita_norm in _normalizar_texto(transcripcion)


# detecta si falta el indicador (None o texto vacío) para generar alerta_kpi
def falta_indicador(indicador: str | None) -> bool:
    return indicador is None or not indicador.strip()


# detecta si fecha_limite es None o anterior a junta.fecha
def fecha_limite_invalida(fecha_limite: date | None, fecha_junta: date) -> bool:
    return fecha_limite is None or fecha_limite < fecha_junta
