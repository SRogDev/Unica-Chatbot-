# Análisis y pasos restantes para completar Chatbot UNICA

Este documento resume qué falta, cómo probar todo y los comandos necesarios para conectar Ollama y ejecutar el sistema desde un entorno virtual.

## Qué falta implementar / verificar

- Fase 2: Scraper
  - Implementar `scrapers/web_scraper.py` para recorrer `unica.cu`, extraer texto y guardar en `FUENTES_WEB`.
  - Implementar `scrapers/data_cleaner.py` para normalizar, dividir y almacenar en `DOCUMENTOS_INDEXADOS`.
  - Verificar manejo de JavaScript (páginas dinámicas) — en caso necesario usar Playwright o soluciones no-code.

- Fase 3: Indexación y embeddings
  - Implementar `embeddings/indexer.py` para chunking (512 chars, overlap 50) y asignar `chunk_id` a `DOCUMENTOS_INDEXADOS`.
  - Implementar `embeddings/embed_generator.py` para generar embeddings con Ollama (`nomic-embed-text`) y poblar ChromaDB.

- Validaciones y endurecimiento
  - Pruebas end-to-end: arrancar Ollama + backend + ejecutar scraper + generar embeddings + verificar respuestas.
  - Manejo de errores: retries, timeouts, circuit breakers para llamadas a Ollama y ChromaDB.

## Cómo probar todo (flujo recomendado)

1. Crear y activar el entorno virtual

```bash
python -m venv venv
source venv/bin/activate
```

1. Instalar dependencias (en la misma sesión)

```bash
pip install -r requirements.txt
```

1. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env según tu entorno (usuario/contraseña de Postgres, paths, etc.)
```

1. Crear la base de datos y tablas

**Opción A: Con SQL directo (recomendado)**

```bash
# Crear la BD
createdb chatbot_unica

# Ejecutar el script SQL
psql chatbot_unica < database/database.sql
```

**Opción B: Con SQLAlchemy (alternativa)**

```bash
createdb chatbot_unica
python backend/create_tables.py
```

1. Inicializar ChromaDB

```bash
python embeddings/init_chromadb.py
```

1. Ejecutar Ollama (en su terminal)

```bash
# Desde tu entorno local con Ollama instalado
ollama serve
# O para correr un contenedor/servicio en background según tu setup
```

1. Verificar que Ollama responde

```bash
curl http://localhost:11434/api/tags
# o
curl http://localhost:11434/api/embeddings -d '{"model":"nomic-embed-text","prompt":"hola"}'
```

1. Arrancar backend FastAPI

```bash
uvicorn main:app --reload
```

1. Correr scraper (una vez implementado y probado)

```bash
python scrapers/web_scraper.py
python scrapers/data_cleaner.py
```

1. Indexar y generar embeddings

```bash
python embeddings/indexer.py
python embeddings/embed_generator.py
```

1. Ejecutar la UI

```bash
streamlit run ui/app.py
```

1. Ejecutar tests

```bash
pytest tests/ -v
```

## Comandos útiles dentro del entorno virtual

- Activar venv:

```bash
source venv/bin/activate
```

- Instalar dependencias (comando único que debes ejecutar en otra sesión cuando quieras instalar todo):

```bash
pip install -r requirements.txt
```

- Iniciar Ollama (ejemplo):

```bash
ollama serve
```

- Iniciar FastAPI:

```bash
uvicorn main:app --reload
```

- Iniciar Streamlit UI:

```bash
streamlit run ui/app.py
```

## Conectar Ollama con el proyecto

- Asegúrate de que Ollama esté corriendo en `http://localhost:11434` (o ajusta `OLLAMA_HOST` en `.env`).
- Descargar los modelos necesarios en Ollama si no están presentes:

```bash
ollama pull llama3
ollama pull nomic-embed-text
```

- Verifica endpoints de Ollama:

```bash
# Lista de modelos / estado
curl http://localhost:11434/api/tags

# Embeddings (prueba rápida)
curl -X POST http://localhost:11434/api/embeddings -H "Content-Type: application/json" -d '{"model":"nomic-embed-text","prompt":"texto de prueba"}'

# Generación (prueba rápida)
curl -X POST http://localhost:11434/api/generate -H "Content-Type: application/json" -d '{"model":"llama3","prompt":"Hola"}'
```

## Notas sobre LangChain

- El `RAGPipeline` ahora intenta utilizar LangChain (`langchain`, `langchain-ollama`) para:
  - Usar `Chroma` como vectorstore con `OllamaEmbeddings` (wrapper que llama al endpoint de embeddings de Ollama).
  - Usar `RetrievalQA` con `Ollama` como LLM.
- Si `langchain` no está instalado o falla la inicialización, el pipeline cae a un `fallback` que usa llamadas HTTP directas a Ollama + `chromadb`.
- Recomendación: instala `langchain` y `langchain-ollama` para obtener mejor orquestación, manejo de prompts y facilidad para experimentar con distintos chain types.

## Checklist rápido (qué hacer ahora)

- [ ] Implementar `scrapers/web_scraper.py` (puedo implementarlo si quieres)
- [ ] Implementar `scrapers/data_cleaner.py`
- [ ] Completar `embeddings/indexer.py` y `embeddings/embed_generator.py`
- [ ] Ejecutar scraper en modo prueba (10-50 páginas) y verificar resultados
- [ ] Generar embeddings y poblar ChromaDB
- [ ] Ejecutar end-to-end y validar respuestas del chatbot

---

Si quieres, implemento ahora el `scrapers/web_scraper.py` y el `data_cleaner.py` (opción recomendada). También puedo refactorizar el pipeline para usar aún más features de LangChain si prefieres (ej. ChainOfThought, prompts templates, etc.).
