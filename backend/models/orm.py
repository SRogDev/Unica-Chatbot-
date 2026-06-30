from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.database import Base


class FuenteWeb(Base):
    __tablename__ = "FUENTES_WEB"

    id_fuente = Column(Integer, primary_key=True, index=True)
    url = Column(String(500), nullable=False, unique=True, index=True)
    fecha_scraping = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    estado = Column(String(50), nullable=False, default="pendiente")
    checksum = Column(String(64), nullable=True, index=True)

    documentos = relationship("DocumentoIndexado", back_populates="fuente", cascade="all, delete-orphan")


class DocumentoIndexado(Base):
    __tablename__ = "DOCUMENTOS_INDEXADOS"

    id_documento = Column(Integer, primary_key=True, index=True)
    id_fuente = Column(Integer, ForeignKey("FUENTES_WEB.id_fuente"), nullable=False, index=True)
    titulo = Column(String(300), nullable=True)
    contenido_texto = Column(Text, nullable=False)
    chunk_id = Column(String(120), nullable=True, index=True)
    fecha_indexacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    embedding_id = Column(String(120), nullable=True, index=True)

    fuente = relationship("FuenteWeb", back_populates="documentos")


class LogConsulta(Base):
    __tablename__ = "LOG_CONSULTAS"

    id_consulta = Column(Integer, primary_key=True, index=True)
    pregunta_usuario = Column(Text, nullable=False)
    respuesta_bot = Column(Text, nullable=False)
    fuentes_usadas = Column(Text, nullable=True)
    fecha_hora = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    feedback = Column(String(100), nullable=True)
