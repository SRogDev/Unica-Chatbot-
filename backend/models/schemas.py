from typing import List

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    service: str


class ChatRequest(BaseModel):
    pregunta: str


class ChatResponse(BaseModel):
    respuesta: str
    fuentes: List[str]
    id_consulta: int


class FeedbackRequest(BaseModel):
    id_consulta: int
    feedback: str  # 'positivo', 'negativo', 'neutral'
