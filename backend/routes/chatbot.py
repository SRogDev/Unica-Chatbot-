from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.orm import LogConsulta
from backend.models.schemas import ChatRequest, ChatResponse, FeedbackRequest
from backend.rag.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/api/chat", tags=["chat"])


@lru_cache(maxsize=1)
def get_rag_pipeline() -> RAGPipeline:
    """Singleton para RAG pipeline."""
    return RAGPipeline()


@router.post("/", response_model=ChatResponse, summary="Realizar consulta al chatbot")
async def chat(
    request: ChatRequest, db: Session = Depends(get_db), rag: RAGPipeline = Depends(get_rag_pipeline)
) -> ChatResponse:
    """
    Procesa una pregunta usando RAG pipeline y retorna respuesta con fuentes.
    """
    pregunta = (request.pregunta or "").strip()
    if not pregunta:
        raise HTTPException(status_code=400, detail="Debes escribir una pregunta para continuar.")

    # Generar respuesta via RAG
    rag_response = rag.query(pregunta)
    respuesta = rag_response.get("respuesta", "No pude generar una respuesta.")
    fuentes = rag_response.get("fuentes", [])

    # Guardar en log sin bloquear la respuesta si la BD falla
    log_consult = LogConsulta(pregunta_usuario=pregunta, respuesta_bot=respuesta, fuentes_usadas=",".join(fuentes))
    try:
        db.add(log_consult)
        db.commit()
        db.refresh(log_consult)
        id_consulta = log_consult.id_consulta or 0
    except SQLAlchemyError:
        db.rollback()
        id_consulta = 0

    return ChatResponse(respuesta=respuesta, fuentes=fuentes, id_consulta=id_consulta)


@router.get("/{id_consulta}", response_model=dict, summary="Obtener detalles de una consulta")
async def get_chat(id_consulta: int, db: Session = Depends(get_db)) -> dict:
    """
    Retorna los detalles completos de una consulta anterior.
    """
    log_consult = db.query(LogConsulta).filter(LogConsulta.id_consulta == id_consulta).first()
    if not log_consult:
        raise HTTPException(status_code=404, detail="Consulta no encontrada.")

    fuentes = log_consult.fuentes_usadas.split(",") if log_consult.fuentes_usadas else []
    return {
        "id_consulta": log_consult.id_consulta,
        "pregunta": log_consult.pregunta_usuario,
        "respuesta": log_consult.respuesta_bot,
        "fuentes": fuentes,
        "fecha_hora": log_consult.fecha_hora.isoformat(),
        "feedback": log_consult.feedback,
    }


@router.post("/feedback", summary="Guardar feedback de usuario")
async def submit_feedback(request: FeedbackRequest, db: Session = Depends(get_db)) -> dict:
    """
    Registra feedback positivo, negativo o neutral sobre una respuesta.
    """
    log_consult = db.query(LogConsulta).filter(LogConsulta.id_consulta == request.id_consulta).first()
    if not log_consult:
        raise HTTPException(status_code=404, detail="Consulta no encontrada.")

    if request.feedback not in ["positivo", "negativo", "neutral"]:
        raise HTTPException(status_code=400, detail="Feedback inválido. Usa: positivo, negativo o neutral.")

    try:
        log_consult.feedback = request.feedback
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail="No pude guardar el feedback ahora mismo. Inténtalo de nuevo.") from exc

    return {"message": "Feedback registrado correctamente.", "id_consulta": request.id_consulta}
