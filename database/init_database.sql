-- Requiere PostgreSQL 13+ para gen_random_uuid()
-- (en versiones anteriores, ejecutar: CREATE EXTENSION IF NOT EXISTS pgcrypto;)

CREATE TABLE responsables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre TEXT NOT NULL,
    email TEXT UNIQUE,
    area TEXT
);

CREATE TABLE juntas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    area TEXT NOT NULL,
    transcripcion TEXT NOT NULL
);

CREATE TABLE compromisos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    junta_id UUID NOT NULL,
    responsable_id UUID,
    descripcion TEXT NOT NULL,
    fecha_limite DATE,
    indicador TEXT,
    cita_textual TEXT NOT NULL,
    CONSTRAINT uq_compromisos_id_junta UNIQUE (id, junta_id),
    CONSTRAINT fk_compromisos_junta
        FOREIGN KEY (junta_id) REFERENCES juntas(id) ON DELETE CASCADE,
    CONSTRAINT fk_compromisos_responsable
        FOREIGN KEY (responsable_id) REFERENCES responsables(id) ON DELETE RESTRICT
);

CREATE TABLE auditorias (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    junta_id UUID NOT NULL,
    compromiso_id UUID,
    regla_evaluada TEXT NOT NULL,
    cumple BOOLEAN NOT NULL DEFAULT false,
    observacion TEXT,
    alerta_kpi TEXT,
    CONSTRAINT fk_auditorias_junta
        FOREIGN KEY (junta_id) REFERENCES juntas(id) ON DELETE CASCADE,
    CONSTRAINT fk_auditorias_compromiso_junta
        FOREIGN KEY (compromiso_id, junta_id)
        REFERENCES compromisos(id, junta_id) ON DELETE CASCADE
);

CREATE TABLE kpis_ventas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    semana DATE NOT NULL UNIQUE,
    venta_real NUMERIC(14,2) NOT NULL,
    presupuesto NUMERIC(14,2) NOT NULL,
    clientes_contactados INT NOT NULL,
    clientes_con_venta INT NOT NULL
);


CREATE TABLE eval_resultados (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    junta_id UUID NOT NULL,
    version_prompt TEXT NOT NULL,
    esperado_json JSONB NOT NULL,
    obtenido_json JSONB NOT NULL,
    acierto BOOLEAN NOT NULL DEFAULT false,
    CONSTRAINT fk_eval_resultados_junta
        FOREIGN KEY (junta_id) REFERENCES juntas(id) ON DELETE CASCADE
);

-- Índices para llaves foráneas (PostgreSQL no los crea automáticamente)
CREATE INDEX idx_compromisos_junta_id ON compromisos(junta_id);
CREATE INDEX idx_compromisos_responsable_id ON compromisos(responsable_id);
CREATE INDEX idx_auditorias_junta_id ON auditorias(junta_id);
CREATE INDEX idx_auditorias_compromiso_id ON auditorias(compromiso_id);
CREATE INDEX idx_eval_resultados_junta_id ON eval_resultados(junta_id);