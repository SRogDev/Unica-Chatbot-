from fastapi import APIRouter

from backend.config import get_settings
from backend.database import SessionLocal

router = APIRouter(tags=["health"])


def check_ollama_health() -> bool:
    """Verifica si Ollama está disponible."""
    try:
        import requests

        settings = get_settings()
        response = requests.get(f"{settings.ollama_host}/api/tags", timeout=2)
        return response.status_code == 200
    except Exception:
        return False


def check_postgres_health() -> bool:
    """Verifica si PostgreSQL está disponible."""
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return True
    except Exception:
        return False


@router.get("/", summary="Raíz de la API")
def root() -> dict:
    settings = get_settings()
    return {"service": settings.app_name, "status": "running"}


@router.get("/health", summary="Estado completo de la API")
def health() -> dict:
    ollama_ok = check_ollama_health()
    postgres_ok = check_postgres_health()

    return {
        "status": "ok" if (ollama_ok and postgres_ok) else "degraded",
        "service": "Chatbot UNICA",
        "ollama": ollama_ok,
        "postgres": postgres_ok,
    }
