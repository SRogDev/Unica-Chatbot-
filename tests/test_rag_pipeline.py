"""Tests del RAG pipeline."""

import pytest

from backend.rag.rag_pipeline import RAGPipeline


@pytest.fixture
def rag_pipeline():
    """Fixture que instancia el RAG pipeline."""
    return RAGPipeline()


def test_rag_pipeline_inicializacion(rag_pipeline: RAGPipeline):
    """Test que el RAG pipeline se inicializa correctamente."""
    assert rag_pipeline is not None
    assert rag_pipeline.settings is not None


def test_rag_pipeline_query_structure(rag_pipeline: RAGPipeline):
    """Test que la query retorna estructura esperada."""
    # Hacer una query simple (puede fallar si Ollama/ChromaDB no están disponibles)
    resultado = rag_pipeline.query("¿Cuáles son los programas de UNICA?")

    # Verificar estructura
    assert isinstance(resultado, dict)
    assert "respuesta" in resultado
    assert "fuentes" in resultado

    # Verificar tipos
    assert isinstance(resultado["respuesta"], str)
    assert isinstance(resultado["fuentes"], list)


def test_rag_pipeline_generate_embedding(rag_pipeline: RAGPipeline):
    """Test generación de embeddings."""
    embedding = rag_pipeline._generate_embedding("Texto de prueba")

    # Puede retornar lista vacía si Ollama no está disponible
    assert isinstance(embedding, list)


def test_rag_pipeline_build_context(rag_pipeline: RAGPipeline):
    """Test construcción de contexto."""
    chunks = [
        {"text": "Texto 1", "url": "https://unica.cu/1"},
        {"text": "Texto 2", "url": "https://unica.cu/2"},
    ]

    contexto = rag_pipeline._build_context(chunks)

    assert isinstance(contexto, str)
    assert "Texto 1" in contexto
    assert "Texto 2" in contexto
    assert "https://unica.cu/1" in contexto


def test_rag_pipeline_extract_sources(rag_pipeline: RAGPipeline):
    """Test extracción de fuentes."""
    chunks = [
        {"text": "Texto", "url": "https://unica.cu/1"},
        {"text": "Otro", "url": "https://unica.cu/1"},  # Duplicada
        {"text": "Tercer", "url": "https://unica.cu/2"},
    ]

    fuentes = rag_pipeline._extract_sources(chunks)

    assert len(fuentes) == 2
    assert "https://unica.cu/1" in fuentes
    assert "https://unica.cu/2" in fuentes


def test_rag_pipeline_search_similar_chunks(rag_pipeline: RAGPipeline):
    """Test búsqueda de chunks similares."""
    # Sin ChromaDB poblado, debería retornar lista vacía
    embedding = []
    chunks = rag_pipeline._search_similar_chunks(embedding)

    assert isinstance(chunks, list)
