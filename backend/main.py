from fastapi import FastAPI

from backend.config import get_settings
from backend.routes.chatbot import router as chatbot_router
from backend.routes.health import router as health_router

app = FastAPI(
    title="Chatbot UNICA",
    description="API base para el chatbot RAG de la UNICA.",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(chatbot_router)
