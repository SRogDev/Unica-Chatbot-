# Chatbot UNICA

Proyecto base para un chatbot RAG sobre la web de la UNICA.

## Estructura

- backend/ — API FastAPI, configuración y modelos ORM
- scrapers/ — scripts de scraping y limpieza
- database/ — utilidades y scripts de base de datos
- embeddings/ — indexación y embeddings
- ui/ — interfaz Streamlit
- tests/ — pruebas con pytest

## Primer arranque

1. Crear y activar un entorno virtual.
2. Instalar las dependencias del archivo requirements.txt.
3. Copiar .env.example a .env y ajustar la conexión a PostgreSQL local.
4. Crear la base de datos chatbot_unica.
5. Ejecutar la API con uvicorn main:app --reload

## Fases previstas

- Fase 1: API base y PostgreSQL
- Fase 2: scraping y limpieza de datos
- Fase 3: chunks, embeddings y ChromaDB
- Fase 4: UI en Streamlit
- Fase 5: pruebas y endurecimiento

## Descripción del Proyecto

**Chatbot UNICA** es un asistente virtual impulsado por RAG (Retrieval Augmented Generation) que responde preguntas sobre la Universidad UNICA basándose en su contenido web. El sistema integra scraping web, búsqueda semántica, y un modelo LLM local.

### Stack Tecnológico

- **Backend**: FastAPI + SQLAlchemy
- **Base de Datos**: PostgreSQL (local)
- **Scraping**: BeautifulSoup + Requests
- **Vectorización**: ChromaDB + nomic-embed-text (Ollama)
- **LLM**: LLaMA 3 via Ollama
- **Framework RAG**: LangChain
- **Frontend**: Streamlit
- **Testing**: pytest

## Requisitos

- Python 3.9+
- PostgreSQL 12+
- Ollama (con LLaMA 3 y nomic-embed-text instalados)
- pip o poetry para gestión de dependencias

## Instalación Step by Step

### 1. Clonar el repositorio

```bash
git clone <repo-url>
cd unicaBot
```

### 2. Crear virtualenv

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con tu configuración local
```

### 5. Crear base de datos PostgreSQL

```bash
createdb chatbot_unica
python backend/create_tables.py
```

### 6. Descargar modelos Ollama (si noexisten)

```bash
ollama pull llama3
ollama pull nomic-embed-text
```

## Flujo de Uso

Se recomienda ejecutar en 3 terminales paralelas:

**Terminal 1 - Ollama (LLM)**:

```bash
ollama serve
```

**Terminal 2 - Backend FastAPI**:

```bash
uvicorn main:app --reload
```

Acceso: <http://localhost:8000> | Docs: <http://localhost:8000/docs>

**Terminal 3 - Frontend Streamlit**:

```bash
streamlit run ui/app.py
```

Acceso: <http://localhost:8501>

## Estructura de Carpetas Explicada

```
unicaBot/
├── backend/
│   ├── main.py                      # Aplicación FastAPI
│   ├── config.py                    # Configuración y variables de entorno
│   ├── database.py                  # Conexión SQLAlchemy
│   ├── create_tables.py             # Script para crear tablas
│   ├── models/
│   │   ├── orm.py                   # Modelos de BD (FuenteWeb, DocumentoIndexado, LogConsulta)
│   │   └── schemas.py               # Schemas Pydantic para API
│   ├── routes/
│   │   ├── health.py                # Endpoint /health
│   │   └── chatbot.py               # Endpoints /api/chat, /api/chat/{id}, /api/feedback
│   └── rag/
│       └── rag_pipeline.py          # Pipeline RAG con ChromaDB + LLM
├── scrapers/
│   ├── web_scraper.py               # Script para scrapear unica.cu
│   └── data_cleaner.py              # Script para limpiar datos scrapeados
├── database/
├── embeddings/
│   ├── indexer.py                   # Chunking y preparación para ChromaDB
│   └── embed_generator.py           # Generación de embeddings con Ollama
├── ui/
│   └── app.py                       # Interfaz Streamlit
├── tests/
│   ├── conftest.py                  # Fixtures pytest
│   ├── test_database.py             # Tests de modelos ORM
│   ├── test_endpoints.py            # Tests de endpoints FastAPI
│   └── test_rag_pipeline.py         # Tests del RAG pipeline
├── requirements.txt                 # Dependencias
├── .env.example                     # Template de variables de entorno
└── README.md                        # Este archivo
```

## Variables de Entorno (.env)

```
APP_NAME=Chatbot UNICA
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/chatbot_unica
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3
EMBEDDING_MODEL=nomic-embed-text
CHROMA_PERSIST_DIR=./chroma_db
SCRAPE_DOMAIN=https://unica.cu
FASTAPI_URL=http://localhost:8000
```

## Endpoints FastAPI

### POST /api/chat

Realiza una consulta al chatbot usando RAG.

```json
{
 "pregunta": "¿Cuáles son los programas de UNICA?"
}
```

Response:

```json
{
 "respuesta": "Los programas son...",
 "fuentes": ["https://unica.cu/programas"],
 "id_consulta": 1
}
```

### GET /api/chat/{id_consulta}

Obtiene detalles de una consulta anterior.

### POST /api/chat/feedback

Registra feedback sobre una respuesta.

```json
{
 "id_consulta": 1,
 "feedback": "positivo"
}
```

### GET /health

Verifica estado de la API, PostgreSQL y Ollama.

## Ejecutar Tests

```bash
pytest tests/ -v
```

## Troubleshooting

### "No se puede conectar a PostgreSQL"

- Verificar que PostgreSQL está corriendo: `psql -U postgres`
- Verificar DATABASE_URL en .env
- Crear la BD: `createdb chatbot_unica`

### "Error conectando con Ollama"

- Iniciar Ollama: `ollama serve`
- Verificar: `curl http://localhost:11434/api/tags`
- Descargar modelos: `ollama pull llama3 nomic-embed-text`

### "Streamlit no encuentra FastAPI"

- Verificar que FastAPI está corriendo en <http://localhost:8000>
- Usar el endpoint /health para diagnosticar

### "ChromaDB vacío"

- Ejecutar primero: `python backend/create_tables.py`
- Luego: `python scrapers/web_scraper.py` (Fase 2)
- Luego: `python embeddings/embed_generator.py` (Fase 3)

## Fases de Desarrollo

- ✅ **Fase 1**: Setup FastAPI y PostgreSQL
- ⏳ **Fase 2**: Scraping de unica.cu
- ⏳ **Fase 3**: Indexación y embeddings
- ✅ **Fase 4**: Endpoints FastAPI
- ✅ **Fase 5**: RAG Pipeline
- ✅ **Fase 6**: Frontend Streamlit
- ✅ **Fase 7**: Testing
- ✅ **Fase 8**: Documentación

## Licencia

MIT
