from aiauditor.connection.connection import SessionLocal
from aiauditor.llm.extractorAgent import extraer_compromisos
from aiauditor.llm.ollamaClient import OllamaClient
from aiauditor.repositories.juntaRepository import obtener_juntas
from aiauditor.repositories.responsableRepository import obtener_responsables

client = OllamaClient()

with SessionLocal() as session:
    junta = obtener_juntas(session)[0]
    responsables = [r.nombre for r in obtener_responsables(session)]

res = extraer_compromisos(
    client=client,
    fecha_junta=junta.fecha,
    area=junta.area,
    transcripcion=junta.transcripcion,
    responsables=responsables,
)
print(res.model_dump_json(indent=2))