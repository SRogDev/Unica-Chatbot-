# ChromaDB: Guía completa para el proyecto Chatbot UNICA

ChromaDB es una base de datos vectorial (vector database) de código abierto, enfocada en hacer embeddings y búsqueda semántica simple y local. Si vienes de Pinecone o Supabase, este documento te explica qué es, cómo funciona y cómo lo usaremos en este proyecto.

---

## ¿Qué es ChromaDB?

ChromaDB es un motor de base de datos diseñado específicamente para almacenar y buscar **vectores de embedding** (números que representan el significado semántico de un texto). No es una base de datos tradicional como PostgreSQL — es una herramienta especializada en **búsqueda semántica**.

### Diferencias con lo que ya conoces:

| Aspecto | Pinecone | Supabase | ChromaDB |
|--------|----------|----------|----------|
| **Tipo** | Vector DB (SaaS) | PostgreSQL + Extensiones | Vector DB (Local) |
| **Hosting** | Cloud | Cloud | Local / En-proceso |
| **Costo** | Pagado, pay-as-you-go | Gratuito si es pequeño | Gratuito (open-source) |
| **Escalabilidad** | Muy alta | Alta | Moderada (local) |
| **Modelo de datos** | Índices + Metadatos | Tablas SQL + Vectores | Colecciones + Documentos |
| **Ideal para** | Producción, millones de embeddings | Apps web SQL + search | Prototipos, apps pequeñas locales |

---

## Conceptos clave de ChromaDB

### 1. **Colección (Collection)**

Es el equivalente a una "tabla" pero para embeddings. En nuestro caso, tenemos una colección llamada `unica_documents` que almacena todos los chunks (fragmentos de texto) de la web de UNICA.

```python
collection = client.get_or_create_collection(
    name="unica_documents",
    metadata={"hnsw:space": "cosine"}
)
```

- **name**: Nombre único de la colección.
- **metadata**: Configuración — `hnsw:space: cosine` significa que usaremos distancia cosine para buscar similitud semántica (qué tan parecidos son dos textos en base a su significado).

### 2. **Documento (Document)**

Un "documento" en ChromaDB es un registro con:
- **ID**: Identificador único (ej: `doc_001`)
- **Embedding**: Vector numérico (lista de ~384 números para `nomic-embed-text`)
- **Metadata**: Datos adicionales en JSON (ej: `{"url": "https://unica.cu/...", "title": "..."}`)
- **Text**: El texto original (opcional, pero útil para debugging)

```python
collection.add(
    ids=["chunk_001"],
    embeddings=[[0.1, 0.2, ..., 0.5]],  # Vector de embedding
    metadatas=[{"url": "https://unica.cu/page", "source": "titulo"}],
    documents=["Aquí va el texto original del chunk"]
)
```

### 3. **Embedding (Vector)**

Es una representación numérica de un texto. El modelo `nomic-embed-text` (que usamos) convierte texto en un vector de **384 números**.

**Ejemplo conceptual:**
```
Texto: "Los programas de UNICA incluyen Ingeniería"
Embedding: [0.12, -0.45, 0.78, ..., 0.33]  (384 números)

Texto: "Qué programas ofrece la Universidad?"
Embedding: [0.11, -0.46, 0.79, ..., 0.32]  (384 números)

→ Estos embeddings son muy similares (cercanos en el espacio vectorial)
  → Búsqueda semántica los encontrará como resultados relevantes
```

### 4. **Similarity Search (Búsqueda de similitud)**

ChromaDB compara el embedding de tu pregunta con los embeddings almacenados y retorna los más cercanos.

```python
# Usuario pregunta: "¿Cuáles son los programas?"
# 1. Generar embedding de la pregunta
query_embedding = [0.12, -0.45, 0.78, ..., 0.33]

# 2. Buscar los 5 más similares
results = collection.query(query_embeddings=[query_embedding], n_results=5)
# ChromaDB retorna los 5 chunks con embeddings más cercanos
```

---

## Cómo funciona ChromaDB en nuestro proyecto

### Flujo completo:

```
1. SCRAPING (Fase 2)
   ↓
   Descargamos texto de unica.cu
   ↓
   Guardamos en PostgreSQL (FUENTES_WEB + DOCUMENTOS_INDEXADOS)

2. CHUNKING (Fase 3a - embeddings/indexer.py)
   ↓
   Dividimos documentos en chunks de 512 caracteres
   ↓
   Cada chunk obtiene un ID único (chunk_001, chunk_002, etc.)

3. EMBEDDINGS (Fase 3b - embeddings/embed_generator.py)
   ↓
   Para cada chunk, llamamos a Ollama con nomic-embed-text
   ↓
   Ollama genera un vector de 384 números
   ↓
   Guardamos: ID + Vector + Metadata (URL) en ChromaDB
   ↓
   ChromaDB lo almacena en la colección "unica_documents"

4. CONSULTA (Cuando usuario pregunta algo)
   ↓
   Generamos embedding de la pregunta con Ollama
   ↓
   Buscamos en ChromaDB: "Dame los 5 chunks más similares"
   ↓
   ChromaDB retorna los chunks más cercanos semánticamente
   ↓
   Concatenamos esos chunks como "contexto"
   ↓
   Enviamos a LLaMA 3: "Pregunta: ... Contexto: ... Responde:"
   ↓
   LLaMA 3 genera la respuesta
```

---

## Configuración técnica de ChromaDB en nuestro proyecto

### Dónde se almacena

ChromaDB guarda todo en una carpeta local (por defecto: `./chroma_db/`):

```
./chroma_db/
├── chroma-collections.parquet
├── chroma-embeddings.parquet
└── index/
    └── [índices internos de búsqueda]
```

Puedes cambiar la ruta en `.env`:
```
CHROMA_PERSIST_DIR=./chroma_db
```

### Métrica de distancia: Cosine

En ChromaDB, configuramos `hnsw:space: cosine`, que significa:

- **Cosine Similarity**: Mide el ángulo entre dos vectores (0 = idénticos, 1 = completamente opuestos)
- **Para embeddings semánticos**: Textos similares tienen ángulos cercanos
- **Alternativas**: Euclidean, IP (Inner Product) — pero cosine es estándar para embeddings de texto

### Tamaño de embeddings

`nomic-embed-text` genera vectores de **384 dimensiones**:
- Cada chunk → 384 números
- Cada pregunta → 384 números
- ChromaDB calcula similitud de los 384 números

---

## API de ChromaDB que usamos en el proyecto

### Conexión e inicialización

```python
import chromadb

# Conexión con persistencia local
client = chromadb.PersistentClient(path="./chroma_db")

# Obtener o crear colección
collection = client.get_or_create_collection(
    name="unica_documents",
    metadata={"hnsw:space": "cosine"}
)
```

### Añadir documentos

```python
collection.add(
    ids=["chunk_001", "chunk_002"],
    embeddings=[[...384 números...], [...384 números...]],
    metadatas=[
        {"url": "https://unica.cu/page1", "title": "Carrera de Ingeniería"},
        {"url": "https://unica.cu/page2", "title": "Requisitos"}
    ],
    documents=[
        "Texto completo del chunk 1",
        "Texto completo del chunk 2"
    ]
)
```

### Buscar similares

```python
results = collection.query(
    query_embeddings=[[...384 números...]],  # Embedding de la pregunta
    n_results=5  # Retorna los 5 más cercanos
)

# Resultado:
# {
#   'ids': [['chunk_001', 'chunk_002', ...]],
#   'distances': [[0.1, 0.15, ...]],  # Qué tan cercanos (0 = muy cercano)
#   'metadatas': [[{...}, {...}, ...]],
#   'documents': [['Texto chunk 1', 'Texto chunk 2', ...]]
# }
```

### Contar documentos

```python
count = collection.count()
print(f"Total de chunks indexados: {count}")
```

### Eliminar colección

```python
client.delete_collection(name="unica_documents")
```

---

## Comparación con Pinecone y Supabase

### Pinecone

```python
# Pinecone (SaaS)
index = pinecone.Index("my-index")
index.upsert(vectors=[
    ("chunk_001", [0.1, 0.2, ...], {"url": "..."})
])
results = index.query([0.1, 0.2, ...], top_k=5)
```

**Ventajas Pinecone:**
- Escala a billones de vectores
- Managed, sin preocupaciones de infraestructura
- Nanomètrica en búsquedas muy grandes

**Desventajas Pinecone:**
- Requiere internet + API key
- Costo por uso
- No ideal para dev local rápido

### Supabase (PostgreSQL + pgvector)

```python
# Supabase + pgvector
from supabase import create_client
client = create_client(url, key)
result = client.table("documents").insert({
    "id": "chunk_001",
    "embedding": [0.1, 0.2, ...],
    "content": "texto",
    "url": "..."
}).execute()

# Búsqueda con pgvector
result = client.rpc("match_documents", {
    "query_embedding": [0.1, 0.2, ...],
    "match_count": 5
})
```

**Ventajas Supabase:**
- Integración con PostgreSQL familiar
- SaaS + managed
- Bueno si ya usas SQL

**Desventajas Supabase:**
- Más overhead (es SQL después de todo)
- Menos optimizado que vector DBs especializadas
- Requiere cloud

### ChromaDB (Local)

```python
# ChromaDB
collection = client.get_or_create_collection("unica_documents")
collection.add(ids=["chunk_001"], embeddings=[[...]], ...)
results = collection.query(query_embeddings=[[...]], n_results=5)
```

**Ventajas ChromaDB:**
- ✅ Totalmente local — funciona offline
- ✅ Cero costo
- ✅ Desarrollo rápido sin configuración cloud
- ✅ Persistencia en disco
- ✅ Integración fácil con LangChain

**Desventajas ChromaDB:**
- ❌ Escalabilidad limitada (millones, no billones)
- ❌ No es managed — tú gestionar backups/mantenimiento
- ❌ Menos optimizado para búsquedas masivas

**→ Para nuestro proyecto (Chatbot UNICA local): ChromaDB es ideal.**

---

## Flujo de datos en nuestro RAG Pipeline

### En backend/rag/rag_pipeline.py:

```python
class RAGPipeline:
    def __init__(self):
        # Conectar a ChromaDB
        self.chroma = Chroma(
            persist_directory="./chroma_db",
            embedding_function=OllamaEmbeddings(...)  # Usa Ollama para generar embeddings
        )
        self.retriever = self.chroma.as_retriever(search_kwargs={"k": 5})
    
    def query(self, pregunta):
        # 1. ChromaDB genera embedding de la pregunta (via OllamaEmbeddings)
        # 2. ChromaDB busca los 5 más similares
        docs = self.retriever.get_relevant_documents(pregunta)
        
        # 3. Extraer URLs de metadatos
        fuentes = [d.metadata.get("url") for d in docs]
        
        # 4. Enviar a LLaMA 3 con contexto
        answer = self.qa.run(pregunta)
        
        return {"respuesta": answer, "fuentes": fuentes}
```

---

## Mantenimiento y debugging de ChromaDB

### Ver qué hay en ChromaDB

```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("unica_documents")

# Contar documentos
print(f"Total chunks: {collection.count()}")

# Obtener todos (cuidado si hay muchos)
all_docs = collection.get()
print(f"Downloads: {all_docs}")
```

### Limpiar ChromaDB

```python
# Eliminar toda la colección
collection.delete_collection(name="unica_documents")

# O eliminar documentos específicos
collection.delete(ids=["chunk_001", "chunk_002"])
```

### Verificar que los embeddings se generaron correctamente

```python
# Buscar con una pregunta de prueba
results = collection.query(
    query_embeddings=[[0.1, -0.2, ..., 0.5]],  # Embedding manual de prueba
    n_results=3
)

print(f"Encontrados: {len(results['ids'][0])} chunks")
for i, doc in enumerate(results['documents'][0]):
    print(f"  {i+1}. URL: {results['metadatas'][0][i]['url']}")
    print(f"     Similitud: {1 - results['distances'][0][i]:.2%}")
```

---

## Resumen: ChromaDB en nuestro Chatbot UNICA

| Paso | Componente | ChromaDB Role |
|------|-----------|---------------|
| Scraping | `scrapers/web_scraper.py` | Datos → PostgreSQL |
| Limpieza | `scrapers/data_cleaner.py` | Datos limpiados → PostgreSQL |
| Chunking | `embeddings/indexer.py` | Dividir textos → IDs |
| Embeddings | `embeddings/embed_generator.py` | **Ollama genera embeddings → ChromaDB guarda** |
| Consulta | `backend/rag/rag_pipeline.py` | **ChromaDB busca 5 similares → contexto → LLaMA 3** |
| UI | `ui/app.py` | Usuario pregunta → respuesta + fuentes |

---

## Próximos pasos

1. ✅ ChromaDB en local (`./chroma_db/`)
2. ⏳ Fase 2: Scraping pobla PostgreSQL
3. ⏳ Fase 3: `embeddings/embed_generator.py` llena ChromaDB
4. ✅ Fase 4-8: RAG + UI usan ChromaDB para búsqueda

**ChromaDB estará listo para recibir embeddings una vez ejecutes `embeddings/embed_generator.py`.**

---

Si tienes preguntas o quieres profundizar en algún aspecto, dime cuál.
