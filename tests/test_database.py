"""Tests de la capa de base de datos."""

import pytest
from sqlalchemy.orm import Session

from backend.models.orm import DocumentoIndexado, FuenteWeb, LogConsulta


def test_crear_fuente_web(db_session: Session):
    """Test crear FUENTES_WEB."""
    fuente = FuenteWeb(
        url="https://unica.cu/test",
        estado="procesada",
        checksum="abc123def456",
    )
    db_session.add(fuente)
    db_session.commit()
    db_session.refresh(fuente)

    assert fuente.id_fuente is not None
    assert fuente.url == "https://unica.cu/test"
    assert fuente.estado == "procesada"
    assert fuente.checksum == "abc123def456"


def test_crear_documento_indexado(db_session: Session):
    """Test crear DOCUMENTOS_INDEXADOS."""
    # Crear fuente primero
    fuente = FuenteWeb(
        url="https://unica.cu/docs",
        estado="procesada",
        checksum="xyz789",
    )
    db_session.add(fuente)
    db_session.commit()
    db_session.refresh(fuente)

    # Crear documento
    doc = DocumentoIndexado(
        id_fuente=fuente.id_fuente,
        titulo="Documento de Prueba",
        contenido_texto="Este es un contenido de prueba con suficiente longitud para pasar validaciones.",
        chunk_id="chunk_001",
        embedding_id="emb_001",
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    assert doc.id_documento is not None
    assert doc.id_fuente == fuente.id_fuente
    assert doc.titulo == "Documento de Prueba"
    assert doc.chunk_id == "chunk_001"


def test_crear_log_consulta(db_session: Session):
    """Test crear LOG_CONSULTAS."""
    log = LogConsulta(
        pregunta_usuario="¿Cuáles son los programas?",
        respuesta_bot="Aquí están los programas...",
        fuentes_usadas="https://unica.cu/programas",
        feedback="positivo",
    )
    db_session.add(log)
    db_session.commit()
    db_session.refresh(log)

    assert log.id_consulta is not None
    assert log.pregunta_usuario == "¿Cuáles son los programas?"
    assert log.feedback == "positivo"


def test_relacion_fuente_documentos(db_session: Session):
    """Test relación entre FUENTES_WEB y DOCUMENTOS_INDEXADOS."""
    fuente = FuenteWeb(
        url="https://unica.cu/carreras",
        estado="procesada",
        checksum="rel123",
    )
    db_session.add(fuente)
    db_session.commit()

    doc1 = DocumentoIndexado(
        id_fuente=fuente.id_fuente,
        titulo="Carrera 1",
        contenido_texto="Contenido de la carrera 1 con texto suficiente para el test.",
        chunk_id="chunk_001",
    )
    doc2 = DocumentoIndexado(
        id_fuente=fuente.id_fuente,
        titulo="Carrera 2",
        contenido_texto="Contenido de la carrera 2 con texto suficiente para el test.",
        chunk_id="chunk_002",
    )
    db_session.add(doc1)
    db_session.add(doc2)
    db_session.commit()

    assert len(fuente.documentos) == 2
    assert doc1.fuente == fuente
    assert doc2.fuente == fuente
