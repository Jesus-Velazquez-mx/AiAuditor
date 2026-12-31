# AiAuditor

API para analizar transcripciones de juntas, extraer compromisos y auditar su seguimiento. Usa PostgreSQL para guardar juntas, responsables, compromisos, resultados de auditoría y KPIs; usa Ollama para las tareas de lenguaje.

## Requisitos

- Python 3.13 o superior.
- [`uv`](https://docs.astral.sh/uv/) para instalar dependencias y ejecutar los scripts.
- PostgreSQL 13 o superior.
- Ollama ejecutándose y un modelo compatible con la API `/api/chat`.

## Configuración

1. Instala las dependencias:

   ```powershell
   uv sync
   ```

2. Crea un archivo `.env` en la raíz del proyecto:

   ```dotenv
   DATABASE_URL=postgresql+psycopg://usuario:password@localhost:5432/aiauditor
   LLM_BASE_URL=http://localhost:11434
   LLM_MODEL=gemma4:e4b
   LLM_CHAT_PATH=/api/chat
   ```

   `DATABASE_URL` y `LLM_BASE_URL` son obligatorias. `LLM_MODEL` y `LLM_CHAT_PATH` tienen los valores predeterminados mostrados. No subas `.env` al repositorio.

3. Crea una base de datos PostgreSQL llamada `aiauditor` (o ajusta `DATABASE_URL`) y crea las tablas:

   ```powershell
   psql -U usuario -d aiauditor -f database/init_database.sql
   ```

   Para cargar datos de ejemplo, ejecuta después:

   ```powershell
   psql -U usuario -d aiauditor -f database/mock_data.sql
   ```

   La aplicación no crea las tablas automáticamente al arrancar.

4. Inicia Ollama y asegúrate de que el modelo configurado esté disponible. Por ejemplo, para el modelo predeterminado:

   ```powershell
   ollama pull gemma4:e4b
   ```

## Ejecución

Desde la raíz del proyecto:

```powershell
uv run server
```

La API queda disponible en `http://127.0.0.1:8000`. La documentación interactiva de FastAPI está en `http://127.0.0.1:8000/docs`.

Para ejecutar las pruebas unitarias:

```powershell
uv run python -m unittest discover -s tests -v
```

## Qué hace

Al recibir una solicitud para auditar una junta, el sistema:

1. Busca la junta, sus responsables conocidos y, si corresponde, los KPIs de ventas de la semana.
2. Usa el agente de extracción con Ollama para identificar compromisos, responsables, fechas, indicadores y citas textuales de la transcripción.
3. Guarda los compromisos y evalúa reglas deterministas: cita presente en la transcripción, responsable reconocido, fecha límite válida e indicador definido.
4. Si el área de la junta es `Ventas` y hay KPIs para esa semana, usa el agente de auditoría para comparar lo dicho con las cifras de PostgreSQL.
5. Guarda los resultados y devuelve los compromisos y auditorías.

Los prompts se encuentran en `src/aiauditor/prompts/`. La respuesta de Ollama se valida con esquemas Pydantic antes de procesarse.

## Agentes y Ollama

- **Agente de extracción** (`llm/extractorAgent.py`): obtiene compromisos estructurados y citas de la transcripción. Usa `extraccion_v1.txt` por defecto.
- **Agente de auditoría de KPIs** (`llm/auditorKpiAgent.py`): compara hasta tres indicadores de ventas con los datos de PostgreSQL. Solo se ejecuta para juntas del área de Ventas cuando existe un KPI para la semana. Usa `auditoria_v1.txt` por defecto.
- **Cliente de Ollama** (`llm/ollamaClient.py`): envía solicitudes HTTP a `{LLM_BASE_URL}{LLM_CHAT_PATH}` con streaming desactivado y formato JSON basado en los esquemas Pydantic.

La llamada al agente puede tardar hasta cinco minutos por el timeout configurado en el cliente.

## Rutas disponibles

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/` | Comprobación de salud; devuelve `{"status": "ok", "servicio": "AiAuditor"}`. |
| `GET` | `/responsables` | Lista los responsables. |
| `GET` | `/compromisos` | Lista los compromisos. |
| `GET` | `/juntas` | Lista las juntas, ordenadas de más reciente a más antigua. |
| `GET` | `/juntas/{junta_id}` | Obtiene una junta por UUID. Devuelve 404 si no existe. |
| `GET` | `/auditorias` | Lista los resultados de auditoría guardados. |
| `POST` | `/auditorias/junta/{junta_id}` | Ejecuta y guarda la extracción y auditoría de la junta indicada. |

Los esquemas de respuesta están documentados en `/docs`. Un UUID mal formado produce un error de validación HTTP 422.

## Estructura del proyecto

```text
.
|-- database/
|   |-- init_database.sql       # Crea las tablas e índices
|   |-- mock_data.sql           # Datos de ejemplo para desarrollo
|   `-- wipe_database.sql       # Elimina las tablas del proyecto
|-- evals/
|   |-- evaluar_extraccion.py   # Evalúa prompts de extracción
|   |-- evaluar_auditoria.py    # Evalúa prompts de auditoría de KPIs
|   `-- ground_truth_*.json     # Casos de referencia para las evaluaciones
|-- src/aiauditor/
|   |-- connection/             # Conexión PostgreSQL y sesiones SQLAlchemy
|   |-- controllers/            # Rutas HTTP y manejo común de errores
|   |-- llm/                    # Cliente Ollama y agentes
|   |-- models/                 # Modelos SQLAlchemy
|   |-- prompts/                # Prompts versionados para los agentes
|   |-- repositories/           # Consultas y persistencia
|   |-- router/                 # Agrupa los routers de la API
|   |-- schemas/                # Esquemas Pydantic de entrada/salida de agentes/API
|   |-- services/               # Lógica de negocio y validaciones
|   |-- config.py               # Variables de configuración
|   `-- main.py                 # Aplicación FastAPI y scripts de ejecución
|-- tests/
|   `-- test_api_handler.py     # Pruebas del manejo de errores HTTP
|-- .env                       # Configuración local; no se versiona
|-- pyproject.toml              # Dependencias y comandos del proyecto
`-- uv.lock                    # Versiones fijadas de dependencias
```

## Tablas de PostgreSQL

Las tablas se definen en `database/init_database.sql`. Los identificadores `id` son UUID generados por PostgreSQL. `NULL` indica que el campo es opcional.

| Tabla | Atributos |
| --- | --- |
| `responsables` | `id` (PK), `nombre` (obligatorio), `email` (único, opcional), `area` (opcional). |
| `juntas` | `id` (PK), `fecha` (obligatoria; predeterminada a la fecha actual), `area` (obligatoria), `transcripcion` (obligatoria). |
| `compromisos` | `id` (PK), `junta_id` (FK a `juntas`, obligatorio), `responsable_id` (FK a `responsables`, opcional), `descripcion` (obligatoria), `fecha_limite` (opcional), `indicador` (opcional), `cita_textual` (obligatoria). |
| `auditorias` | `id` (PK), `junta_id` (FK a `juntas`, obligatorio), `compromiso_id` (opcional; debe pertenecer a la misma junta), `regla_evaluada` (obligatoria), `cumple` (obligatorio; predeterminado a `false`), `observacion` (opcional), `alerta_kpi` (opcional). |
| `kpis_ventas` | `id` (PK), `semana` (lunes de la semana; único y obligatorio), `venta_real` y `presupuesto` (`NUMERIC(14,2)`, obligatorios), `clientes_contactados` y `clientes_con_venta` (enteros obligatorios). |
| `eval_resultados` | `id` (PK), `junta_id` (FK a `juntas`, obligatorio), `version_prompt` (obligatorio), `esperado_json` y `obtenido_json` (JSONB obligatorios), `acierto` (obligatorio; predeterminado a `false`). |

Al eliminar una junta se eliminan sus compromisos y auditorías relacionados. Un responsable que todavía tiene compromisos no se puede eliminar por la restricción de clave foránea. Los scripts de evaluación guardan sus comparaciones en `eval_resultados`.

## Scripts disponibles

Los comandos están definidos en `[project.scripts]` en `pyproject.toml`:

| Comando | Función |
| --- | --- |
| `uv run server` | Inicia FastAPI en `127.0.0.1:8000` con recarga automática. |
| `uv run eval_extract` | Ejecuta la evaluación de extracción; solicita el prompt y usa `extraccion_v1.txt` si se deja vacío. |
| `uv run eval_audit` | Ejecuta la evaluación de auditoría de KPIs; solicita el prompt y usa `auditoria_v1.txt` si se deja vacío. |

Las evaluaciones requieren que la base de datos, Ollama, los datos de prueba y los archivos `ground_truth_*.json` estén disponibles. Cada ejecución registra sus resultados en `eval_resultados`.

## Errores comunes

| Error | Causa probable | Solución |
| --- | --- | --- |
| La aplicación no inicia y falta una variable de configuración | No existe `.env` o faltan `DATABASE_URL` o `LLM_BASE_URL`. | Crea `.env` en la raíz con ambas variables y revisa que la URL de PostgreSQL use `postgresql+psycopg://`. |
| Error de conexión o autenticación con PostgreSQL | El servidor está detenido, la base no existe o la URL/credenciales son incorrectas. | Inicia PostgreSQL, crea la base, comprueba `DATABASE_URL` y ejecuta `database/init_database.sql`. |
| HTTP 500 al consultar la base de datos | La consulta falló o el esquema no coincide con las tablas requeridas. | Revisa los logs del servidor y confirma que se ejecutó el script de inicialización correcto. |
| HTTP 502 al auditar una junta | Ollama no responde, el modelo no está disponible o la solicitud falló. | Inicia Ollama, comprueba `LLM_BASE_URL` y `LLM_CHAT_PATH`, y descarga el modelo indicado por `LLM_MODEL`. |
| HTTP 404 `Junta no encontrada` | El UUID no corresponde a una junta existente. | Lista las juntas con `GET /juntas` y utiliza uno de sus UUID. |
| HTTP 422 al consultar una ruta con UUID | El parámetro no tiene un formato UUID válido. | Usa el UUID completo devuelto por `GET /juntas`. |
| La evaluación pide un prompt repetidamente | El archivo indicado no existe en `src/aiauditor/prompts/`. | Escribe el nombre de un prompt disponible, por ejemplo `extraccion_v1.txt`, o presiona Enter para usar el predeterminado. |
| La auditoría no incluye hallazgos de KPI | La junta no es del área `Ventas` o no hay KPI para la semana correspondiente. | Comprueba el área y carga el registro semanal en `kpis_ventas`; `semana` debe ser el lunes de esa semana. |

`database/wipe_database.sql` elimina las tablas del proyecto y sus dependencias. Úsalo únicamente en una base de desarrollo cuando quieras borrar esos datos; no es necesario para una instalación normal.