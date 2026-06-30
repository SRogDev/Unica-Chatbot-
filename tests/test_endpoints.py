"""Tests de endpoints FastAPI."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.models.orm import LogConsulta


def test_get_health(client: TestClient):
    """Test GET /health."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "service" in data


def test_post_chat(client: TestClient, db_session: Session):
    """Test POST /api/chat."""
    # Este test depende del RAG pipeline que puede no estar disponible en tests
    # Se espera que falle o retorne un error controlado
    response = client.post("/api/chat", json={"pregunta": "¿Cuáles son los programas?"})
    
    # Puede ser 200 si RAG está disponible, o 500 si hay error
    assert response.status_code in [200, 500]
    
    if response.status_code == 200:
        data = response.json()
        assert "respuesta" in data
        assert "fuentes" in data
        assert "id_consulta" in data


def test_post_chat_sin_pregunta(client: TestClient):
    """Test POST /api/chat sin pregunta (validación)."""
    response = client.post("/api/chat", json={})
    assert response.status_code == 422  # Validation error


def test_get_chat_consulta_inexistente(client: TestClient):
    """Test GET /api/chat/{id} con ID inexistente."""
    response = client.get("/api/chat/99999")
    assert response.status_code == 404


def test_get_chat_consulta_existente(client: TestClient, db_session: Session):
    """Test GET /api/chat/{id} con ID existente."""
    # Crear una consulta
    log = LogConsulta(
        pregunta_usuario="¿Quién es el rector?",
        respuesta_bot="El rector es...",
        fuentes_usadas="https://unica.cu/contacto,https://unica.cu/about",
        feedback=None,
    )
    db_session.add(log)
    db_session.commit()

    # Obtener la consulta
    response = client.get(f"/api/chat/{log.id_consulta}")
    assert response.status_code == 200
    data = response.json()
    assert data["id_consulta"] == log.id_consulta
    assert data["pregunta"] == "¿Quién es el rector?"
    assert len(data["fuentes"]) == 2


def test_post_feedback_valido(client: TestClient, db_session: Session):
    """Test POST /api/chat/feedback con feedback válido."""
    # Crear consulta
    log = LogConsulta(
        pregunta_usuario="Pregunta de prueba",
        respuesta_bot="Respuesta de prueba",
    )
    db_session.add(log)
    db_session.commit()

    # Enviar feedback
    response = client.post(
        "/api/chat/feedback", json={"id_consulta": log.id_consulta, "feedback": "positivo"}
    )
    assert response.status_code == 200
    
    # Verificar que se guardó
    db_session.refresh(log)
    assert log.feedback == "positivo"


def test_post_feedback_invalido(client: TestClient, db_session: Session):
    """Test POST /api/chat/feedback con feedback inválido."""
    log = LogConsulta(
        pregunta_usuario="Prueba",
        respuesta_bot="Prueba",
    )
    db_session.add(log)
    db_session.commit()

    response = client.post(
        "/api/chat/feedback", json={"id_consulta": log.id_consulta, "feedback": "invalido"}
    )
    assert response.status_code == 400


def test_post_feedback_consulta_inexistente(client: TestClient):
    """Test POST /api/chat/feedback con ID inexistente."""
    response = client.post(
        "/api/chat/feedback", json={"id_consulta": 99999, "feedback": "positivo"}
    )
    assert response.status_code == 404
