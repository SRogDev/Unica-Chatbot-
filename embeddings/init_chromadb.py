"""Script para inicializar la estructura de ChromaDB.

Este script crea la colección inicial de ChromaDB que será poblada
durante el proceso de indexación de embeddings.
"""

import os

from backend.config import get_settings


def init_chromadb():
    """Inicializa ChromaDB con la colección 'unica_documents'."""
    try:
        import chromadb

        settings = get_settings()

        # Crear directorio de persistencia si no existe
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)

        # Conectar a ChromaDB en modo persistente
        client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

        # Crear colección con configuración cosine para similitud semántica
        collection = client.get_or_create_collection(
            name="unica_documents",
            metadata={"hnsw:space": "cosine"},
            get_or_create=True,
        )

        print(f"✓ ChromaDB inicializado en: {settings.chroma_persist_dir}")
        print(f"✓ Colección 'unica_documents' creada/verificada")
        print(f"  Espacio de métrica: cosine (similitud semántica)")
        print(f"  Documentos actualmente: {collection.count()}")

        return collection

    except Exception as e:
        print(f"✗ Error inicializando ChromaDB: {e}")
        raise


if __name__ == "__main__":
    init_chromadb()
    print("\n✓ Estructura de ChromaDB lista para indexación.")
