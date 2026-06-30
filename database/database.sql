-- Estructura de Base de Datos PostgreSQL para Chatbot UNICA
-- Basada en los modelos ORM de backend/models/orm.py

-- Tabla FUENTES_WEB: Almacena URLs scrapedas de la web de UNICA
CREATE TABLE IF NOT EXISTS "FUENTES_WEB" (
    id_fuente SERIAL PRIMARY KEY,
    url VARCHAR(500) NOT NULL UNIQUE,
    fecha_scraping TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(50) NOT NULL DEFAULT 'pendiente',
    checksum VARCHAR(64),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índices para FUENTES_WEB
CREATE INDEX idx_fuentes_url ON "FUENTES_WEB"(url);
CREATE INDEX idx_fuentes_checksum ON "FUENTES_WEB"(checksum);
CREATE INDEX idx_fuentes_estado ON "FUENTES_WEB"(estado);

-- Tabla DOCUMENTOS_INDEXADOS: Almacena documentos limpiados y listos para embeddings
CREATE TABLE IF NOT EXISTS "DOCUMENTOS_INDEXADOS" (
    id_documento SERIAL PRIMARY KEY,
    id_fuente INTEGER NOT NULL REFERENCES "FUENTES_WEB"(id_fuente) ON DELETE CASCADE,
    titulo VARCHAR(300),
    contenido_texto TEXT NOT NULL,
    chunk_id VARCHAR(120),
    fecha_indexacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    embedding_id VARCHAR(120),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índices para DOCUMENTOS_INDEXADOS
CREATE INDEX idx_documentos_fuente ON "DOCUMENTOS_INDEXADOS"(id_fuente);
CREATE INDEX idx_documentos_chunk_id ON "DOCUMENTOS_INDEXADOS"(chunk_id);
CREATE INDEX idx_documentos_embedding_id ON "DOCUMENTOS_INDEXADOS"(embedding_id);

-- Tabla LOG_CONSULTAS: Almacena historial de preguntas, respuestas y feedback
CREATE TABLE IF NOT EXISTS "LOG_CONSULTAS" (
    id_consulta SERIAL PRIMARY KEY,
    pregunta_usuario TEXT NOT NULL,
    respuesta_bot TEXT NOT NULL,
    fuentes_usadas TEXT,
    fecha_hora TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    feedback VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índices para LOG_CONSULTAS
CREATE INDEX idx_consultas_fecha ON "LOG_CONSULTAS"(fecha_hora);
CREATE INDEX idx_consultas_feedback ON "LOG_CONSULTAS"(feedback);

-- Comentarios sobre tablas
COMMENT ON TABLE "FUENTES_WEB" IS 'Fuentes web scrapedas de unica.cu con metadatos de scraping';
COMMENT ON TABLE "DOCUMENTOS_INDEXADOS" IS 'Documentos limpios y chunkeados, listos para embeddings y ChromaDB';
COMMENT ON TABLE "LOG_CONSULTAS" IS 'Historial de consultas del chatbot con respuestas y feedback de usuarios';
